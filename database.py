import hashlib
import secrets
import sqlite3
from datetime import datetime, timezone
from config import DB_PATH, DATA_DIR

def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

def get_conn():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 120_000)
    return f"pbkdf2_sha256$120000${salt}${digest.hex()}"

def verify_password(password, stored):
    try:
        algo, rounds, salt, expected = stored.split("$")
        digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), int(rounds))
        return secrets.compare_digest(digest.hex(), expected)
    except Exception:
        return False

def init_db():
    conn = get_conn()
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL CHECK(role IN ('admin','voter')),
        full_name TEXT DEFAULT '',
        active INTEGER DEFAULT 1,
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS elections (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        description TEXT DEFAULT '',
        status TEXT NOT NULL DEFAULT 'DRAFT'
            CHECK(status IN ('DRAFT','ACTIVE','ENDED','TALLIED')),
        start_at TEXT DEFAULT '',
        end_at TEXT DEFAULT '',
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS candidates (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        election_id INTEGER NOT NULL,
        name TEXT NOT NULL,
        description TEXT DEFAULT '',
        FOREIGN KEY(election_id) REFERENCES elections(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS encrypted_votes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        election_id INTEGER NOT NULL,
        voter_id INTEGER NOT NULL,
        encrypted_ballot TEXT NOT NULL,
        created_at TEXT NOT NULL,
        UNIQUE(election_id, voter_id),
        FOREIGN KEY(election_id) REFERENCES elections(id) ON DELETE CASCADE,
        FOREIGN KEY(voter_id) REFERENCES users(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS results (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        election_id INTEGER NOT NULL,
        candidate_id INTEGER NOT NULL,
        vote_count INTEGER NOT NULL,
        calculated_at TEXT NOT NULL,
        UNIQUE(election_id, candidate_id),
        FOREIGN KEY(election_id) REFERENCES elections(id) ON DELETE CASCADE,
        FOREIGN KEY(candidate_id) REFERENCES candidates(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        actor TEXT NOT NULL,
        action TEXT NOT NULL,
        detail TEXT DEFAULT '',
        created_at TEXT NOT NULL
    );
    """)
    conn.commit()
    conn.close()

def seed_demo_data():
    conn = get_conn()
    cur = conn.cursor()
    if cur.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        cur.executemany(
            """INSERT INTO users(username,password_hash,role,full_name,active,created_at)
               VALUES(?,?,?,?,?,?)""",
            [
                ("admin", hash_password("admin123"), "admin", "System Administrator", 1, now()),
                ("voter1", hash_password("123456"), "voter", "Nguyễn Văn An", 1, now()),
                ("voter2", hash_password("123456"), "voter", "Trần Thị Bình", 1, now()),
                ("voter3", hash_password("123456"), "voter", "Lê Văn Cường", 1, now()),
            ],
        )
    if cur.execute("SELECT COUNT(*) FROM elections").fetchone()[0] == 0:
        cur.execute(
            """INSERT INTO elections(name,description,status,start_at,end_at,created_at)
               VALUES(?,?,?,?,?,?)""",
            (
                "Bầu chọn lớp trưởng 2026",
                "Demo E-Voting sử dụng Paillier Homomorphic Encryption.",
                "ACTIVE",
                now(),
                "",
                now(),
            ),
        )
        eid = cur.lastrowid
        cur.executemany(
            "INSERT INTO candidates(election_id,name,description) VALUES(?,?,?)",
            [
                (eid, "Nguyễn Văn A", "Ứng viên A"),
                (eid, "Trần Văn B", "Ứng viên B"),
                (eid, "Lê Văn C", "Ứng viên C"),
            ],
        )
    conn.commit()
    conn.close()

def authenticate(username, password, role):
    conn = get_conn()
    row = conn.execute(
        """SELECT * FROM users WHERE username=? AND role=? AND active=1""",
        (username, role),
    ).fetchone()
    conn.close()
    if row and verify_password(password, row["password_hash"]):
        return dict(row)
    return None

def count(table, where="", params=()):
    conn = get_conn()
    sql = f"SELECT COUNT(*) FROM {table}" + (f" WHERE {where}" if where else "")
    value = conn.execute(sql, params).fetchone()[0]
    conn.close()
    return value

def get_users(role=None):
    conn = get_conn()
    if role:
        rows = conn.execute(
            "SELECT id,username,role,full_name,active,created_at FROM users WHERE role=? ORDER BY id DESC",
            (role,),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT id,username,role,full_name,active,created_at FROM users ORDER BY id DESC"
        ).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_elections():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM elections ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_election(election_id):
    conn = get_conn()
    row = conn.execute("SELECT * FROM elections WHERE id=?", (election_id,)).fetchone()
    conn.close()
    return dict(row) if row else None

def get_candidates(election_id):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM candidates WHERE election_id=? ORDER BY id", (election_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def create_election(name, description, candidates):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO elections(name,description,status,start_at,end_at,created_at) VALUES(?,?,?,?,?,?)",
        (name, description, "DRAFT", "", "", now()),
    )
    eid = cur.lastrowid
    cur.executemany(
        "INSERT INTO candidates(election_id,name,description) VALUES(?,?,?)",
        [(eid, name.strip(), "") for name in candidates],
    )
    conn.commit()
    conn.close()
    audit("admin", "CREATE_ELECTION", f"Election #{eid}: {name}")
    return eid

def add_candidate(election_id, name, description=""):
    conn = get_conn()
    conn.execute(
        "INSERT INTO candidates(election_id,name,description) VALUES(?,?,?)",
        (election_id, name.strip(), description.strip()),
    )
    conn.commit()
    conn.close()

def update_election_status(election_id, status):
    allowed = {"DRAFT": {"ACTIVE"}, "ACTIVE": {"ENDED"}, "ENDED": {"TALLIED"}, "TALLIED": set()}
    conn = get_conn()
    current = conn.execute("SELECT status FROM elections WHERE id=?", (election_id,)).fetchone()
    if not current:
        conn.close()
        raise ValueError("Election không tồn tại.")
    old_status = current["status"]
    if status not in allowed or status not in allowed.get(old_status, set()):
        conn.close()
        raise ValueError(f"Không thể chuyển trạng thái {old_status} → {status}.")
    conn.execute(
        "UPDATE elections SET status=?, start_at=CASE WHEN ?='ACTIVE' THEN ? ELSE start_at END, end_at=CASE WHEN ?='ENDED' THEN ? ELSE end_at END WHERE id=?",
        (status, status, now(), status, now(), election_id),
    )
    conn.commit()
    conn.close()
    audit("admin", f"STATUS_{status}", f"Election #{election_id}")

def delete_election(election_id):
    conn = get_conn()
    conn.execute("DELETE FROM elections WHERE id=?", (election_id,))
    conn.commit()
    conn.close()
    audit("admin", "DELETE_ELECTION", f"Election #{election_id}")

def has_voted(voter_id, election_id):
    conn = get_conn()
    value = conn.execute(
        "SELECT 1 FROM encrypted_votes WHERE voter_id=? AND election_id=?",
        (voter_id, election_id),
    ).fetchone()
    conn.close()
    return value is not None

def save_encrypted_vote(election_id, voter_id, encrypted_ballot):
    if not encrypted_ballot:
        raise ValueError("Ballot rỗng.")
    conn = get_conn()
    election = conn.execute("SELECT status FROM elections WHERE id=?", (election_id,)).fetchone()
    voter = conn.execute("SELECT role,active FROM users WHERE id=?", (voter_id,)).fetchone()
    if not election or election["status"] != "ACTIVE":
        conn.close()
        raise ValueError("Election không ở trạng thái ACTIVE.")
    if not voter or voter["role"] != "voter" or not voter["active"]:
        conn.close()
        raise ValueError("Tài khoản voter không hợp lệ.")
    if conn.execute("SELECT 1 FROM encrypted_votes WHERE election_id=? AND voter_id=?", (election_id, voter_id)).fetchone():
        conn.close()
        raise ValueError("Voter đã bỏ phiếu cho election này.")
    conn.execute(
        "INSERT INTO encrypted_votes(election_id,voter_id,encrypted_ballot,created_at) VALUES(?,?,?,?)",
        (election_id, voter_id, "|".join(encrypted_ballot), now()),
    )
    conn.commit()
    conn.close()
    audit(f"voter:{voter_id}", "CAST_ENCRYPTED_VOTE", f"Election #{election_id}")

def get_encrypted_votes(election_id):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM encrypted_votes WHERE election_id=? ORDER BY id",
        (election_id,),
    ).fetchall()
    conn.close()
    return [
        {**dict(r), "encrypted_ballot": r["encrypted_ballot"].split("|")}
        for r in rows
    ]

def save_results(election_id, candidate_ids, counts):
    conn = get_conn()
    conn.execute("DELETE FROM results WHERE election_id=?", (election_id,))
    conn.executemany(
        "INSERT INTO results(election_id,candidate_id,vote_count,calculated_at) VALUES(?,?,?,?)",
        [(election_id, cid, int(n), now()) for cid, n in zip(candidate_ids, counts)],
    )
    conn.execute("UPDATE elections SET status='TALLIED' WHERE id=?", (election_id,))
    conn.commit()
    conn.close()
    audit("admin", "HOMOMORPHIC_TALLY", f"Election #{election_id}")

def get_results(election_id):
    conn = get_conn()
    rows = conn.execute(
        """SELECT c.id,c.name,r.vote_count,r.calculated_at
           FROM results r JOIN candidates c ON c.id=r.candidate_id
           WHERE r.election_id=? ORDER BY r.vote_count DESC,c.id""",
        (election_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_all_votes():
    conn = get_conn()
    rows = conn.execute(
        """SELECT ev.id,ev.election_id,e.name election_name,ev.voter_id,
                  ev.encrypted_ballot,ev.created_at
           FROM encrypted_votes ev JOIN elections e ON e.id=ev.election_id
           ORDER BY ev.id DESC"""
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def audit(actor, action, detail=""):
    conn = get_conn()
    conn.execute(
        "INSERT INTO audit_logs(actor,action,detail,created_at) VALUES(?,?,?,?)",
        (actor, action, detail, now()),
    )
    conn.commit()
    conn.close()

def get_audit_logs(limit=100):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM audit_logs ORDER BY id DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]

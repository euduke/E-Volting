import csv
import io
import streamlit as st
from database import (
    get_elections, get_candidates, create_election, add_candidate,
    update_election_status, delete_election, get_all_votes, get_results,
    get_encrypted_votes, save_results, get_audit_logs, get_users, count,
)
from crypto import aggregate_ciphertexts, decrypt_vector, public_key_fingerprint
from ui import page_header, metric, status_badge

def dashboard():
    page_header("Admin Dashboard", "Trung tâm điều hành toàn bộ hệ thống bầu cử.", "🛡️")
    elections = get_elections()
    total_votes = count("encrypted_votes")
    active = sum(e["status"] == "ACTIVE" for e in elections)
    tallied = sum(e["status"] == "TALLIED" for e in elections)

    cols = st.columns(4)
    for col, args in zip(cols, [
        ("Elections", len(elections), "🗳️"),
        ("Active", active, "🟢"),
        ("Encrypted votes", total_votes, "🔐"),
        ("Tallied", tallied, "📊"),
    ]):
        with col: metric(*args)

    st.write("")
    st.subheader("⚡ Quick actions")
    a,b,c,d = st.columns(4)
    with a:
        if st.button("➕ Tạo election", use_container_width=True):
            st.session_state.menu = "Elections"; st.rerun()
    with b:
        if st.button("🧮 Tally", use_container_width=True):
            st.session_state.menu = "Tally"; st.rerun()
    with c:
        if st.button("🔍 Verify", use_container_width=True):
            st.session_state.menu = "Verify"; st.rerun()
    with d:
        if st.button("📈 Results", use_container_width=True):
            st.session_state.menu = "Results"; st.rerun()

    st.subheader("📋 Election overview")
    for e in elections[:5]:
        with st.container(border=True):
            c1,c2,c3 = st.columns([4,1,1])
            c1.markdown(f"**{e['name']}**  \n{e['description']}")
            with c2: status_badge(e["status"])
            with c3: st.write(f"#{e['id']}")

def elections():
    page_header("Election Manager", "Tạo, khởi động, kết thúc và quản lý ứng viên.", "🗳️")
    with st.expander("➕ Tạo cuộc bầu cử", expanded=False):
        with st.form("new_election"):
            name = st.text_input("Tên election *")
            desc = st.text_area("Mô tả")
            raw = st.text_area("Ứng viên — mỗi dòng một người *")
            if st.form_submit_button("Tạo election", type="primary"):
                candidates = [x.strip() for x in raw.splitlines() if x.strip()]
                if not name.strip() or len(candidates) < 2:
                    st.error("Cần tên election và ít nhất 2 ứng viên.")
                else:
                    create_election(name, desc, candidates)
                    st.success("Đã tạo election.")
                    st.rerun()

    for e in get_elections():
        with st.container(border=True):
            c1,c2 = st.columns([4,1])
            with c1:
                st.subheader(e["name"])
                st.caption(e["description"] or "Không có mô tả")
            with c2:
                status_badge(e["status"])
            candidates = get_candidates(e["id"])
            st.write("**Ứng viên:** " + " • ".join(c["name"] for c in candidates))

            a,b,c,d = st.columns(4)
            if e["status"] == "DRAFT" and a.button("▶ Bắt đầu", key=f"start{e['id']}", use_container_width=True):
                if len(candidates) >= 2:
                    update_election_status(e["id"], "ACTIVE"); st.rerun()
                else: st.error("Cần ít nhất 2 ứng viên.")
            if e["status"] == "ACTIVE" and b.button("⏹ Kết thúc", key=f"end{e['id']}", use_container_width=True):
                update_election_status(e["id"], "ENDED"); st.rerun()
            if e["status"] in ("ENDED","TALLIED") and c.button("📋 Xem kết quả", key=f"res{e['id']}", use_container_width=True):
                st.session_state.menu = "Results"; st.rerun()
            if e["status"] == "DRAFT" and d.button("🗑 Xóa", key=f"del{e['id']}", use_container_width=True):
                delete_election(e["id"]); st.rerun()

            if e["status"] == "DRAFT":
                with st.expander("➕ Thêm ứng viên"):
                    with st.form(f"candidate{e['id']}"):
                        n = st.text_input("Tên ứng viên")
                        if st.form_submit_button("Thêm"):
                            if n.strip():
                                add_candidate(e["id"], n); st.success("Đã thêm."); st.rerun()

def database_page():
    page_header("Encrypted Database", "Kiểm tra bằng chứng rằng lựa chọn không được lưu dưới dạng plaintext.", "🔐")
    votes = get_all_votes()
    st.info(f"Database đang có **{len(votes)}** encrypted ballots. Chỉ ciphertext được lưu.")
    for row in votes:
        with st.container(border=True):
            st.write(f"Vote #{row['id']} • {row['election_name']} • Voter ID {row['voter_id']}")
            st.code(row["encrypted_ballot"][:1000])
    st.subheader("👥 Users")
    st.dataframe(get_users(), use_container_width=True, hide_index=True)

def tally():
    page_header("Homomorphic Tally", "Cộng ciphertext trước, chỉ giải mã ciphertext tổng sau cùng.", "🧮")
    elections_list = get_elections()
    if not elections_list:
        st.warning("Chưa có election."); return
    choices = {f"#{e['id']} — {e['name']}": e for e in elections_list}
    label = st.selectbox("Chọn election", list(choices))
    e = choices[label]
    candidates = get_candidates(e["id"])
    votes = get_encrypted_votes(e["id"])
    st.write(f"**{len(votes)}** encrypted ballots • **{len(candidates)}** candidates")
    if e["status"] not in ("ENDED","TALLIED"):
        st.warning("Nên kết thúc election trước khi tally.")
    if st.button("🧮 Execute Homomorphic Tally", type="primary", use_container_width=True):
        if e["status"] not in ("ENDED", "TALLIED"):
            st.error("Chỉ được tally election đã ENDED hoặc đã TALLIED.")
            return
        if not candidates or len(candidates) < 2:
            st.error("Election phải có ít nhất 2 ứng viên.")
            return
        if not votes:
            st.error("Chưa có phiếu.")
            return
        total_cipher = aggregate_ciphertexts([v["encrypted_ballot"] for v in votes])
        counts = decrypt_vector(total_cipher)
        save_results(e["id"], [c["id"] for c in candidates], counts)
        st.success("Tally thành công — giải mã ciphertext tổng.")
        st.dataframe(
            [{"Candidate": c["name"], "Votes": n} for c,n in zip(candidates, counts)],
            use_container_width=True, hide_index=True
        )

def results():
    page_header("Results Dashboard", "Kết quả sau khi Homomorphic Tally hoàn tất.", "📈")
    found = False
    for e in get_elections():
        data = get_results(e["id"])
        if not data: continue
        found = True
        with st.container(border=True):
            st.subheader(e["name"])
            total = sum(x["vote_count"] for x in data)
            chart = {x["name"]: x["vote_count"] for x in data}
            st.bar_chart(chart)
            for x in data:
                pct = (x["vote_count"]/total*100) if total else 0
                st.write(f"**{x['name']}** — {x['vote_count']} phiếu • {pct:.1f}%")
            out = io.StringIO()
            writer = csv.writer(out); writer.writerow(["Candidate","Votes","Percentage"])
            for x in data:
                pct = (x["vote_count"]/total*100) if total else 0
                writer.writerow([x["name"],x["vote_count"],f"{pct:.2f}%"])
            st.download_button("⬇ Export CSV", out.getvalue(), f"results_{e['id']}.csv", "text/csv")
    if not found:
        st.info("Chưa có kết quả. Hãy chạy Homomorphic Tally.")

def verify():
    page_header("Verify Election", "Kiểm tra tính toàn vẹn cơ bản của election, ballot và tally.", "🔎")
    elections_list = get_elections()
    for e in elections_list:
        candidates = get_candidates(e["id"])
        votes = get_encrypted_votes(e["id"])
        results_data = get_results(e["id"])
        ok_candidates = len(candidates) >= 2
        ok_votes = all(v["encrypted_ballot"] for v in votes)
        result_total = sum(x["vote_count"] for x in results_data)
        ok_result = not results_data or result_total == len(votes)
        ok = ok_candidates and ok_votes and ok_result
        with st.container(border=True):
            c1,c2,c3 = st.columns([4,1,1])
            c1.write(f"**{e['name']}** — {len(candidates)} candidates • {len(votes)} ballots")
            c2.success("VALID" if ok else "CHECK")
            c3.write(f"Results: {result_total}")
    st.info(f"🔑 Public Key fingerprint: `{public_key_fingerprint()}`")

def audit():
    page_header("Audit Log", "Lịch sử thao tác quan trọng của hệ thống.", "🧾")
    st.dataframe(get_audit_logs(200), use_container_width=True, hide_index=True)

def users():
    page_header("User Management", "Theo dõi tài khoản Admin/Voter trong database.", "👥")
    st.dataframe(get_users(), use_container_width=True, hide_index=True)

def render(menu):
    pages = {
        "Dashboard": dashboard, "Elections": elections, "Database": database_page,
        "Tally": tally, "Results": results, "Verify": verify, "Audit Log": audit, "Users": users
    }
    pages.get(menu, dashboard)()

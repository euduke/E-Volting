# 🔐 E-Voting System — Paillier Homomorphic Encryption

Hệ thống **bầu cử điện tử (E-Voting)** được xây dựng cho mục đích học tập, mô phỏng quy trình bỏ phiếu trực tuyến với **Paillier Homomorphic Encryption**.

Mục tiêu của project là cho phép người dùng bỏ phiếu mà lựa chọn của voter không được lưu trực tiếp dưới dạng plaintext. Phiếu được mã hóa trước khi lưu vào database, và hệ thống có thể thực hiện **Homomorphic Tally** trên các ciphertext.

---

## 📌 1. Giới thiệu

Hệ thống gồm hai khu vực sử dụng riêng biệt:

### 🛡️ Admin Portal

Admin chịu trách nhiệm quản lý toàn bộ hệ thống:

- Quản lý cuộc bầu cử
- Tạo election
- Thêm ứng viên
- Bắt đầu / kết thúc election
- Theo dõi encrypted ballots
- Thực hiện Homomorphic Tally
- Xem kết quả
- Export kết quả CSV
- Kiểm tra election
- Xem Audit Log
- Quản lý users

### 🗳️ Voter Portal

Voter sử dụng hệ thống để:

- Xem các election đang diễn ra
- Chọn ứng viên
- Review lựa chọn
- Xác nhận bỏ phiếu
- Mã hóa phiếu bằng Paillier
- Kiểm tra trạng thái đã bỏ phiếu
- Xem thông tin bảo mật của ballot

---

## 🏗️ 2. Công nghệ sử dụng

| Công nghệ | Mục đích |
|---|---|
| Python | Ngôn ngữ lập trình |
| Streamlit | Xây dựng giao diện Web |
| SQLite | Database |
| Paillier | Homomorphic Encryption |
| `phe` | Thư viện Paillier |
| PBKDF2-SHA256 | Hash mật khẩu |
| CSV | Export kết quả |

---

## 🔐 3. Paillier Homomorphic Encryption

Project sử dụng Paillier để mã hóa lựa chọn của voter.

Ví dụ election có 3 ứng viên:

```
Nguyễn Văn A
Trần Văn B
Lê Văn C
```

Nếu voter chọn **Nguyễn Văn A**, lựa chọn được biểu diễn thành vector:

```
[1, 0, 0]
```

Sau đó vector được mã hóa:

```
[Enc(1), Enc(0), Enc(0)]
```

Database chỉ lưu ciphertext.

Khi tally, hệ thống thực hiện:

```
Enc(Vote 1) + Enc(Vote 2) + Enc(Vote 3) + ...
        ↓
   Enc(Total)
        ↓
    Decrypt
        ↓
  [15, 8, 4]
```

Như vậy hệ thống có thể cộng các phiếu đã mã hóa trước khi giải mã kết quả tổng.

---

## 🔄 4. Election Lifecycle

Mỗi election có 4 trạng thái:

```
DRAFT ──Start──► ACTIVE ──End──► ENDED ──Homomorphic Tally──► TALLIED
```

**DRAFT** — Admin có thể:
- Thêm candidate
- Chỉnh sửa cấu hình election
- Xóa election

**ACTIVE** — Voter có thể:
- Xem election
- Chọn candidate
- Review ballot
- Confirm vote

**ENDED**
- Election đã đóng
- Voter không thể bỏ phiếu thêm
- Admin có thể thực hiện tally

**TALLIED** — Kết quả đã được tính toán. Admin có thể:
- Xem kết quả
- Export CSV
- Verify election

---

## 👥 5. Phân quyền

### 🛡️ Admin Portal có các menu:
- 📊 Dashboard
- 🗳️ Elections
- 🔐 Database
- 🧮 Tally
- 📈 Results
- 🔎 Verify
- 🧾 Audit Log
- 👥 Users

### 🗳️ Voter Portal có:
- 📊 Dashboard
- 🗳️ Bỏ phiếu
- 🔐 Ballot Privacy
- 📋 Trạng thái

Admin và Voter sử dụng hai portal riêng biệt.

---

## 🎨 6. Giao diện

Project hỗ trợ:

- 🌙 Dark Mode / ☀️ Light Mode
- Sidebar navigation
- Dashboard & metric cards
- Status badges
- Login Portal riêng
- Responsive layout
- Quick actions
- Results Dashboard

Dark Mode có thể bật/tắt trực tiếp từ sidebar.

---

## 🗳️ 7. Quy trình bỏ phiếu

```
Login → Voter Dashboard → Bỏ phiếu → Chọn candidate → Review
      → Confirm → Paillier Encryption → Save Ciphertext → Vote Completed
```

Sau khi xác nhận:

- Phiếu không thể thay đổi.
- Mỗi voter chỉ được bỏ một phiếu cho mỗi election.

---

## 🧮 8. Homomorphic Tally

```
Admin Login → Elections → End Election → Tally
            → Homomorphic Aggregation → Decrypt Aggregate → Results
```

Hệ thống lấy ciphertext của các ballot và thực hiện phép cộng đồng cấu.
Kết quả cuối cùng được lưu vào bảng `results`.

---

## 🗄️ 9. Database

Project sử dụng SQLite. Database được tự động tạo tại:

```
data/evoting.db
```

Các bảng chính:

**`users`** — lưu username, password hash, role, full name, active status

**`elections`** — lưu election name, description, status, start time, end time

**`candidates`** — lưu candidate name, description, election ID

**`encrypted_votes`** — lưu election ID, voter ID, encrypted ballot, created time
> Lựa chọn candidate không được lưu trực tiếp dưới dạng plaintext.

**`results`** — lưu candidate, vote count, calculated time

**`audit_logs`** — lưu các thao tác quan trọng: `CREATE_ELECTION`, `STATUS_ACTIVE`, `STATUS_ENDED`, `CAST_ENCRYPTED_VOTE`, `HOMOMORPHIC_TALLY`, ...

---

## 🔑 10. Key Management

Lần đầu chạy project, hệ thống tự tạo Paillier key pair tại:

```
data/paillier_keys.json
```

File gồm **Public Key** và **Private Key**.

- Public key được sử dụng để encrypt.
- Private key được sử dụng để decrypt kết quả tally.

> ⚠️ Đây là cách triển khai cho prototype/đồ án học tập. Với hệ thống production, private key không nên được lưu đơn giản trong file JSON local.

---

## 📁 11. Cấu trúc project

```
E-Voting/
│
├── app.py
├── auth.py
├── database.py
├── crypto.py
├── config.py
├── ui.py
│
├── admin_view.py
├── voter_view.py
│
├── requirements.txt
├── README.md
├── .gitignore
│
├── .streamlit/
│   └── config.toml
│
└── data/
    ├── evoting.db
    └── paillier_keys.json
```

---

## ⚙️ 12. Cài đặt

### Bước 1 — Kiểm tra Python

```bash
python --version
```

Khuyến nghị: **Python 3.10+**

### Bước 2 — Tạo Virtual Environment

Trong thư mục project:

```bash
python -m venv .venv
```

### Bước 3 — Cài thư viện

Trên Windows có thể sử dụng trực tiếp Python trong `.venv` (không cần activate):

```bash
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

---

## ▶️ 13. Chạy project

```bash
.venv\Scripts\python.exe -m streamlit run app.py
```

Sau khi chạy thành công, Streamlit sẽ hiển thị địa chỉ:

```
Local URL: http://localhost:8501
```

Mở trình duyệt tại: http://localhost:8501

---

## 🪟 14. Nếu PowerShell báo lỗi Activate.ps1

Nếu chạy:

```bash
.venv\Scripts\activate
```

và xuất hiện lỗi:

```
running scripts is disabled on this system
```

Không cần activate. Chỉ cần chạy trực tiếp:

```bash
.venv\Scripts\python.exe -m streamlit run app.py
```

và khi cài package:

```bash
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

---

## 🔑 15. Tài khoản Demo

| Portal | Username | Password |
|---|---|---|
| 🛡️ Admin | `admin` | `admin123` |
| 🗳️ Voter 1 | `voter1` | `123456` |
| 🗳️ Voter 2 | `voter2` | `123456` |
| 🗳️ Voter 3 | `voter3` | `123456` |

---

## 🧪 16. Demo toàn bộ hệ thống

**Bước 1 — Admin Login**
Chọn 🛡️ Admin Portal, đăng nhập `admin` / `admin123`.

**Bước 2 — Tạo election**
Vào 🗳️ Elections, tạo election tên **"Bầu chọn lớp trưởng 2026"**, thêm candidate: Nguyễn Văn A, Trần Văn B, Lê Văn C.

**Bước 3 — Start Election**
Admin chọn ▶ Bắt đầu. Election chuyển `DRAFT → ACTIVE`.

**Bước 4 — Voter Login**
Logout Admin, chọn 🗳️ Voter Portal, đăng nhập `voter1` / `123456`.

**Bước 5 — Vote**
Vào 🗳️ Bỏ phiếu, chọn candidate, nhấn 🔍 Review phiếu, kiểm tra lựa chọn, nhấn 🔐 Xác nhận & bỏ phiếu.

**Bước 6 — Kiểm tra Encryption**
Đăng xuất Voter, đăng nhập Admin, vào 🔐 Database. Có thể thấy encrypted ballot — database không hiển thị trực tiếp "Nguyễn Văn A" mà lưu ciphertext.

**Bước 7 — End Election**
Admin vào 🗳️ Elections, nhấn ⏹ Kết thúc. Election chuyển `ACTIVE → ENDED`.

**Bước 8 — Homomorphic Tally**
Vào 🧮 Tally, chọn election, nhấn **Execute Homomorphic Tally**. Hệ thống thực hiện:

```
Encrypted Ballots → Homomorphic Addition → Encrypted Total → Decrypt → Vote Counts
```

---

## 📈 17. Results

Sau khi tally, vào 📈 Results. Ví dụ:

| Candidate | Votes |
|---|---|
| Nguyễn Văn A | 15 |
| Trần Văn B | 8 |
| Lê Văn C | 4 |

Có thể ⬇ Export CSV để tải kết quả.

---

## 🔎 18. Verify Election

Admin vào 🔎 Verify. Hệ thống kiểm tra cơ bản:

- Election có candidate hợp lệ
- Ballot có ciphertext
- Số vote trong results khớp số encrypted ballots
- Public key fingerprint

---

## 🧾 19. Audit Log

Admin vào 🧾 Audit Log để kiểm tra các thao tác quan trọng của hệ thống, ví dụ:

```
CREATE_ELECTION
STATUS_ACTIVE
CAST_ENCRYPTED_VOTE
STATUS_ENDED
HOMOMORPHIC_TALLY
```

---

## 🔒 20. Các cơ chế bảo mật

Project hiện triển khai:

**Password Hashing**
Password không lưu plaintext, sử dụng `PBKDF2-HMAC-SHA256`.

**Role Separation**
Admin ≠ Voter. Tài khoản Admin không thể đăng nhập Voter Portal và ngược lại.

**One Vote Per Election**
Database sử dụng constraint `UNIQUE(election_id, voter_id)` để ngăn một voter bỏ phiếu nhiều lần.

**Encrypted Ballot**

```
Vote → Vector → Paillier Encryption → Ciphertext → SQLite
```

---

## ⚠️ 21. Giới hạn của Project

Đây là prototype/academic project, chưa phải hệ thống bầu cử thực tế.

Một hệ thống production cần bổ sung nhiều cơ chế như:

- Secure key management / HSM
- TLS/HTTPS
- Strong identity verification
- Secure session management
- Rate limiting
- CSRF protection
- Threat modeling
- Independent security audit
- Secure deployment
- Backup & disaster recovery
- End-to-end verifiability
- Public election audit
- Secure private-key storage
- Multi-party authorization cho tally

Đặc biệt, private key hiện được lưu local trong `data/paillier_keys.json` để phục vụ demo Homomorphic Tally.

---

## 🎓 22. Mục tiêu học tập

Project minh họa các kiến thức:

- Web application development
- Authentication & authorization
- Database design
- Password hashing
- Homomorphic Encryption
- Paillier Cryptosystem
- Secure electronic voting
- Encrypted data storage
- Homomorphic aggregation
- Audit logging
- UI/UX design
- Streamlit application development

---

## 👨‍💻 23. Project Flow tổng quát

```
                    ┌─────────────────┐
                    │   E-VOTING      │
                    └────────┬────────┘
                             │
                 ┌───────────┴───────────┐
                 │                       │
                 ▼                       ▼
          🛡️ ADMIN PORTAL          🗳️ VOTER PORTAL
                 │                       │
                 ▼                       ▼
          Create Election             View Election
                 │                       │
                 ▼                       ▼
             Candidates                 Vote
                 │                       │
                 ▼                       ▼
          Start Election               Review
                 │                       │
                 │                       ▼
                 │                 Paillier Encrypt
                 │                       │
                 │                       ▼
                 │                 Ciphertext DB
                 │                       │
                 ▼                       │
            End Election                 │
                 │                       │
                 ▼                       │
          Homomorphic Tally ◄────────────┘
                 │
                 ▼
          Decrypt Aggregate
                 │
                 ▼
             Results
                 │
          ┌──────┴──────┐
          ▼             ▼
       Verify       Export CSV
```

---

## 📌 24. License / Usage

Project được xây dựng cho mục đích:

- Học tập
- Nghiên cứu
- Demo môn học
- Minh họa Homomorphic Encryption

> Không sử dụng project hiện tại cho một cuộc bầu cử thực tế hoặc hệ thống yêu cầu mức độ bảo mật cao.

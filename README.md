# E-Voting System

Hệ thống bầu chọn điện tử được xây dựng cho mục đích học tập, mô phỏng quy trình bỏ phiếu trực tuyến và áp dụng **Paillier Homomorphic Encryption** để bảo vệ thông tin lựa chọn của người bỏ phiếu.

Phiếu bầu được mã hóa trước khi lưu vào cơ sở dữ liệu. Các phiếu đã mã hóa có thể được cộng đồng cấu để tính tổng phiếu mà không cần giải mã từng phiếu riêng lẻ.

## 1. Chức năng chính

### Admin

- Đăng nhập và quản lý hệ thống.
- Tạo và quản lý các cuộc bầu chọn.
- Thêm, sửa và quản lý ứng viên.
- Bắt đầu hoặc kết thúc cuộc bầu chọn.
- Thực hiện Homomorphic Tally.
- Xem kết quả và xuất kết quả ra CSV.
- Kiểm tra trạng thái và tính hợp lệ của election.
- Xem Audit Log.
- Quản lý tài khoản người dùng.

### Voter

- Đăng nhập vào Voter Portal.
- Xem các cuộc bầu chọn đang diễn ra.
- Chọn ứng viên.
- Xem lại lựa chọn trước khi xác nhận.
- Gửi phiếu bầu.
- Kiểm tra trạng thái đã bỏ phiếu.

## 2. Công nghệ

| Công nghệ | Vai trò |
|---|---|
| Python | Ngôn ngữ lập trình |
| Streamlit | Xây dựng giao diện web |
| SQLite | Lưu trữ dữ liệu |
| Paillier | Mã hóa đồng cấu |
| `phe` | Thư viện Paillier |
| PBKDF2-SHA256 | Băm mật khẩu |
| CSV | Xuất kết quả |

## 3. Paillier Homomorphic Encryption

Mỗi lựa chọn của voter được biểu diễn dưới dạng vector. Ví dụ, với 3 ứng viên:

```text
[1, 0, 0]
```

Sau đó các giá trị được mã hóa:

```text
[Enc(1), Enc(0), Enc(0)]
```

Database chỉ lưu ciphertext thay vì lựa chọn trực tiếp của voter.

Khi kết thúc election, hệ thống thực hiện phép cộng trên các ciphertext:

```text
Encrypted ballots
        ↓
Homomorphic addition
        ↓
Encrypted total
        ↓
Decrypt
        ↓
Vote counts
```

Nhờ tính chất đồng cấu của Paillier, hệ thống có thể tính tổng phiếu trên dữ liệu đã mã hóa.

## 4. Trạng thái Election

Một cuộc bầu chọn đi qua các trạng thái:

```text
DRAFT → ACTIVE → ENDED → TALLIED
```

- **DRAFT:** chuẩn bị election và ứng viên.
- **ACTIVE:** voter có thể bỏ phiếu.
- **ENDED:** election đã đóng, không nhận thêm phiếu.
- **TALLIED:** kết quả đã được tính.

## 5. Quy trình bỏ phiếu

```text
Login
  ↓
Voter Dashboard
  ↓
Chọn Election
  ↓
Chọn Candidate
  ↓
Review
  ↓
Confirm
  ↓
Paillier Encryption
  ↓
Lưu Ciphertext
  ↓
Hoàn tất
```

Mỗi voter chỉ được bỏ một phiếu trong một election. Sau khi xác nhận, phiếu không thể thay đổi.

## 6. Quy trình tính kết quả

```text
Admin
  ↓
End Election
  ↓
Homomorphic Tally
  ↓
Cộng các ciphertext
  ↓
Giải mã tổng
  ↓
Results
```

Kết quả có thể được xem trong Results và xuất ra file CSV.

## 7. Database

Database SQLite được lưu tại:

```text
data/evoting.db
```

Các bảng chính:

- `users`: thông tin tài khoản và quyền.
- `elections`: thông tin cuộc bầu chọn.
- `candidates`: danh sách ứng viên.
- `encrypted_votes`: các phiếu đã mã hóa.
- `results`: kết quả sau khi tally.
- `audit_logs`: lịch sử các thao tác quan trọng.

## 8. Key

Paillier key pair được tạo và lưu tại:

```text
data/paillier_keys.json
```

Public key được dùng để mã hóa phiếu. Private key được dùng để giải mã kết quả tally.

Cách lưu key này phù hợp với môi trường demo và đồ án học tập, không nên dùng trực tiếp cho hệ thống bầu cử thực tế.

## 9. Cấu trúc project

```text
E-Voting/
├── app.py
├── auth.py
├── database.py
├── crypto.py
├── config.py
├── ui.py
├── admin_view.py
├── voter_view.py
├── requirements.txt
├── README.md
├── .gitignore
├── .streamlit/
│   └── config.toml
└── data/
    ├── evoting.db
    └── paillier_keys.json
```

## 10. Cài đặt

Yêu cầu Python 3.10 trở lên.

Tạo môi trường ảo:

```bash
python -m venv .venv
```

Cài đặt thư viện:

```bash
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 11. Chạy chương trình

```bash
.venv\Scripts\python.exe -m streamlit run app.py
```

Sau khi chạy, mở:

```text
http://localhost:8501
```

Nếu PowerShell không cho phép chạy `activate.ps1`, không cần activate môi trường ảo. Có thể sử dụng trực tiếp Python trong `.venv` như các lệnh ở trên.

## 12. Tài khoản demo

| Vai trò | Username | Password |
|---|---|---|
| Admin | `admin` | `admin123` |
| Voter | `voter1` | `123456` |
| Voter | `voter2` | `123456` |
| Voter | `voter3` | `123456` |

## 13. Demo nhanh

1. Đăng nhập bằng tài khoản Admin.
2. Tạo một election và thêm các ứng viên.
3. Chuyển election sang `ACTIVE`.
4. Đăng nhập bằng tài khoản Voter.
5. Chọn ứng viên và xác nhận phiếu.
6. Đăng nhập lại bằng Admin để kiểm tra encrypted vote.
7. Kết thúc election.
8. Chạy Homomorphic Tally.
9. Xem kết quả trong Results và xuất CSV nếu cần.

## 14. Bảo mật được sử dụng

- Mật khẩu được lưu dưới dạng hash bằng PBKDF2-HMAC-SHA256.
- Phân tách quyền Admin và Voter.
- Mỗi voter chỉ được bỏ một phiếu cho mỗi election.
- Phiếu được mã hóa trước khi lưu database.
- Có Audit Log để theo dõi các thao tác quan trọng.

## 15. Giới hạn

Đây là project phục vụ học tập và mô phỏng. Hệ thống chưa được thiết kế để sử dụng cho một cuộc bầu cử thực tế.

Một hệ thống thực tế cần có thêm các cơ chế như quản lý khóa an toàn, HTTPS, xác thực danh tính, bảo vệ phiên đăng nhập, kiểm thử bảo mật và cơ chế kiểm chứng kết quả độc lập.

## 16. License

Project được xây dựng cho mục đích học tập và nghiên cứu.

Bạn có thể sử dụng, chỉnh sửa và tham khảo source code cho mục đích cá nhân hoặc học tập. Không sử dụng project cho các hệ thống bầu cử thực tế hoặc các môi trường yêu cầu mức độ bảo mật cao.

© 2026 E-Voting Project.

# Cài web đánh giá chuẩn đầu ra từ bộ NopBai

Giải nén gói NopBai. Mở thư mục `MaNguon`, giải nén `HeThong_ffd7c568e.zip` vào một thư mục riêng. Mở PowerShell tại thư mục vừa giải nén, nơi chứa `backend`, `frontend`, `database` và `deploy`.

## 1. Chuẩn bị MySQL và công cụ

Cài Python 3.11, Node.js 22 trở lên và MySQL 8. Ca cài mới được kiểm tra với Python 3.11.18, Node.js 24 và MySQL 8.4.3 trên Windows. Kết nối Internet để tải phụ thuộc Python và npm.

Dùng một MySQL dành riêng cho bản cài thử, chỉ nghe trên `127.0.0.1`. Ví dụ dùng cổng 3307 nếu cổng đó còn trống. Đăng nhập bằng tài khoản quản lý của chính MySQL thử và chạy các lệnh sau sau khi thay mật khẩu mẫu. Nếu tên CSDL hoặc tài khoản đã tồn tại, hãy chọn tên mới và sửa chuỗi kết nối ở bước 3 cho tương ứng.

```sql
CREATE DATABASE assessment_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'assessment_local'@'localhost' IDENTIFIED BY 'THAY_MAT_KHAU_MYSQL';
GRANT ALL PRIVILEGES ON assessment_db.* TO 'assessment_local'@'localhost';
```

Chỉ dùng schema trống cho bước `init-db`. Lệnh này dựng lại schema đích. Các tệp SQL tham chiếu đã nằm trong `database` của mã nguồn và được ứng dụng nạp theo thứ tự.

## 2. Cài phụ thuộc và build giao diện

Chạy từ thư mục gốc của mã nguồn đã giải nén.

```powershell
python -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r .\backend\requirements.txt
& .\.venv\Scripts\python.exe -m pip check
Set-Location .\frontend
npm.cmd ci
npm.cmd run build
Set-Location ..
```

Sau khi build, giao diện nằm ở `frontend/dist` và được FastAPI phục vụ.

## 3. Tạo dữ liệu tham chiếu, quản trị viên và chạy web

Thay cổng và mật khẩu MySQL trong `DATABASE_URL` bằng giá trị đã dùng ở bước 1. Mã hóa URL cho các ký tự đặc biệt nếu mật khẩu MySQL có chứa chúng. Chọn mật khẩu quản trị riêng ít nhất 12 ký tự. Các lệnh dùng cùng một cửa sổ PowerShell để giữ biến cấu hình trong phiên.

```powershell
$env:DATABASE_URL = 'mysql+pymysql://assessment_local:THAY_MAT_KHAU_MYSQL@127.0.0.1:3307/assessment_db?charset=utf8mb4'
$env:JWT_SECRET = (& .\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))")
$env:ADMIN_PASSWORD = Read-Host 'Nhập mật khẩu quản trị mới, ít nhất 12 ký tự'
$env:DEMO_DATA = '0'
$env:DEMO_MODE = 'false'
$env:APP_ENV = 'production'
Set-Location .\backend
& ..\.venv\Scripts\python.exe -m app.cli init-db
& ..\.venv\Scripts\python.exe -m app.cli bootstrap
& ..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

`bootstrap` tạo tài khoản `admin` từ `ADMIN_PASSWORD`. Nếu chưa có Moodle, thông báo cài cầu nối sau là bình thường. Lần khởi động Uvicorn đầu tiên chạy migration, bổ sung CLO và các liên kết CLO–PI. Khi mở lại web trên DB đã cài, chạy `bootstrap` rồi chạy Uvicorn để giữ dữ liệu đã có.

## 4. Kiểm tra bản cài

Mở [web cục bộ](http://127.0.0.1:8000), đăng nhập bằng `admin` và mật khẩu đã nhập, rồi mở **Chương trình đào tạo**. Bản cài trống hiển thị bốn CTĐT khóa 2026 và chưa có bài kiểm tra demo.

Mở [API health](http://127.0.0.1:8000/api/health) để kiểm tra `{"status":"ok"}`. Đối chiếu 41 liên kết mục tiêu theo từng CTĐT, học phần, PI và CLO với `KiemThu/DOI_CHIEU_41_CLO_PI.csv` ở gói ngoài. Trong CSDL ứng dụng, bảng `data_migrations` có hai dấu sau khi hoàn tất.

```sql
SELECT name
FROM data_migrations
WHERE name IN ('clo-pi-approved-2026-v2', 'clo-pi-approved-2026-v2-reconciled');
```

Nếu cổng 8000 đang bận, đổi tham số `--port` ở lệnh Uvicorn và dùng cổng mới trong trình duyệt. Nếu gặp lỗi kết nối CSDL, kiểm tra cổng, tên schema, tài khoản, mật khẩu và quyền MySQL ở bước 1. Nếu web chưa hiện trang đăng nhập, kiểm tra `frontend/dist/index.html`.

## Moodle và Docker

Các bước trên dùng để cài web và dữ liệu tham chiếu. Tạo Quiz, lấy bài làm, SSO và đồng bộ học liệu cần Moodle đã được cấu hình. Gói có plugin tại `moodle/local/clo`, theme tại `moodle/theme/ute` và hướng dẫn triển khai trong [deploy/HUONG_DAN_DEPLOY.md](deploy/HUONG_DAN_DEPLOY.md). Lượt cài mới từ ZIP kiểm thử web cục bộ và dữ liệu CLO–PI theo các bước trên.

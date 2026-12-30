# Hướng dẫn triển khai lên VPS (Ubuntu 22.04 + Docker + Nginx)

Kiến trúc: **Nginx** (web server, cổng 80/443, HTTPS Let's Encrypt) → *hệ thống phân tích CĐR* (FastAPI, cổng 8000 nội bộ) và *Moodle 4.5* (Apache/PHP nội bộ) → *MySQL 8*. Tất cả chạy bằng `docker compose`.
Địa chỉ dùng dịch vụ sslip.io nên **không cần mua tên miền**: `https://app.<IP>.sslip.io` (hệ thống) và `https://lms.<IP>.sslip.io` (Moodle).

> Đã chạy thử trên máy ảo Google Cloud (gói miễn phí/dùng thử). Máy ảo dùng thử sẽ ngừng khi hết tín dụng: xóa VM sau khi demo để tránh phát sinh phí.

## 1. Yêu cầu máy chủ
VPS Ubuntu 22.04, tối thiểu **2 vCPU, 4 GB RAM, 40 GB SSD**, có IP công khai và **mở cổng 80, 443, 22**.

## 2. Cài Docker (SSH vào máy: `ssh root@<IP>`)
```
curl -fsSL https://get.docker.com | sh
apt-get install -y unzip
fallocate -l 4G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile
echo '/swapfile none swap sw 0 0' >> /etc/fstab
```

## 3. Đưa mã nguồn lên
Giải nén bộ NopBai trên máy gửi. Từ thư mục ngoài đã giải nén, chuyển tệp trong `MaNguon` lên VPS thử do mình quản lý. Thay `<IP>` bằng địa chỉ máy chủ.

```powershell
scp ".\MaNguon\HeThong_ffd7c568e.zip" root@<IP>:~/
```

Trên VPS, giải nén vào một thư mục mới. ZIP nguồn đặt các thư mục dự án trực tiếp ở gốc archive.

```bash
mkdir ~/tlcn-ffd7c568e
unzip -q ~/HeThong_ffd7c568e.zip -d ~/tlcn-ffd7c568e
cd ~/tlcn-ffd7c568e/deploy
cp .env.example .env
nano .env
```

Điền IP công khai, mật khẩu MySQL, mật khẩu Moodle, khóa JWT và `ADMIN_PASSWORD` ít nhất 12 ký tự. Hướng dẫn cài web cục bộ và kiểm tra dữ liệu từ ZIP nằm ở [HUONG_DAN_CAI_DAT.md](../HUONG_DAN_CAI_DAT.md).

## 4. Chạy (HTTP rồi tự bật HTTPS)
```
bash trien_khai.sh email_cua_ban@gmail.com
```
Script dựng 4 dịch vụ (db, moodle, app, nginx), đợi Moodle cài lần đầu, lấy chứng chỉ Let's Encrypt cho hai địa chỉ rồi chuyển Nginx sang HTTPS. Nếu bước lấy chứng chỉ lỗi (Moodle chưa cài xong), chờ vài phút rồi chạy lại `bash bat_https.sh email_cua_ban@gmail.com`.

## 5. Cài plugin, giao diện UTE, tiếng Việt và nối hai hệ thống (một lần)
```
sudo bash sau_cai_dat.sh
```
Script gộp các bước đã chạy thật từng phần trên Google Cloud (bản gộp một lệnh chưa được chạy nguyên khối) và tự: dựng Moodle + app, nâng cấp plugin `local_clo` từ thư mục mã nguồn và theme `ute`, lấy token Web Service + khóa SSO ghi vào `docker-compose.override.yml`, bật giao diện UTE, cài gói tiếng Việt, xóa cache. Chạy lại an toàn sau mỗi lần cập nhật mã nguồn.
Lưu ý khi tự làm tay: Moodle chạy trong Docker cần biến `APACHE_DOCUMENT_ROOT=/var/www/html` (đã có trong compose); gói tiếng Việt phải tải về `moodledata/lang/vi`; app chỉ gọi được Moodle khi có `MOODLE_WS_TOKEN` và `MOODLE_SSO_SECRET`.
Đăng nhập Moodle (`admin` / mật khẩu `MOODLE_ADMIN_PASS` trong `.env`; quên mật khẩu: `php admin/cli/reset_password.php --username=admin --password=...` trong container moodle).

### Tạo lớp học phần ⇄ khóa học Moodle
Khi quản trị viên tạo lớp (hoặc đổi giảng viên) trong hệ thống, hệ thống tự gọi plugin để **tạo khóa học Moodle mang mã lớp, tạo tài khoản và ghi danh giảng viên + sinh viên**. Sinh viên thêm vào lớp sau đó: bấm **Đồng bộ GV/SV lên Moodle** ở trang lớp. Tài khoản Moodle mới có mật khẩu ban đầu `MOODLE_NEW_USER_PASSWORD` (mặc định `Sv@123456` – đổi khi triển khai thật).

## 6. Nạp dữ liệu demo
- Compose production khởi tạo dữ liệu tham chiếu và tạo tài khoản `admin` từ `ADMIN_PASSWORD`. Biến `DEMO_DATA` trong `.env` không được truyền vào dịch vụ app của Compose production.
- Moodle (khóa DBMS330284_01, 40 sinh viên, Quiz có bài làm; bài thi giấy 2 mã đề được hệ thống chấm bằng 39 ảnh phiếu quét):
```
docker compose -f docker-compose.prod.yml -f docker-compose.override.yml --env-file .env --profile demo run --rm --build demo
```
Chạy lại lệnh trên (hoặc `bash dat_lai_du_lieu_demo.sh`, có sao lưu CSDL trước) sẽ đặt lại toàn bộ dữ liệu demo về bộ minh họa ban đầu; mọi dữ liệu thử đã thêm vào khóa học DBMS330284_01 và hệ thống sẽ mất.
Tài khoản dữ liệu minh họa sau khi chạy dịch vụ demo: gv.son / Gv@123456 · admin / Admin@123 (hệ thống) · sinh viên 22130001… / Sv@123456 (Moodle). Không dùng trên máy chủ thật.

## 7. Vận hành
- Xem lỗi: `docker compose -f docker-compose.prod.yml logs --tail=100 app` (hoặc `moodle`, `nginx`, `db`).
- Khởi động lại: `docker compose -f docker-compose.prod.yml restart app`. Dịch vụ tự bật lại khi máy khởi động (`restart: unless-stopped`).
- Gia hạn chứng chỉ (3 tháng/lần): `bash bat_https.sh email`.
- Sao lưu: `docker compose -f docker-compose.prod.yml exec db mysqldump -uroot -p<DB_ROOT_PASS> --all-databases > sao_luu.sql`.
- Gỡ: `docker compose -f docker-compose.prod.yml down` (thêm `-v` để xóa cả dữ liệu).

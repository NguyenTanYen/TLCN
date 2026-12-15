# Hệ thống hỗ trợ Giảng viên triển khai kiểm tra, đánh giá và phân tích mức độ đạt CĐR

Tiểu luận chuyên ngành – Nhóm 01 · Nguyễn Trần Quốc Thi (23110331) · Nguyễn Tấn Yên (23110369) · GVHD: ThS. Trần Trọng Bình

Hệ thống giúp giảng viên **biên soạn câu hỏi trắc nghiệm gắn CLO**, **tổ chức kiểm tra trực tuyến (Moodle Quiz) và trên giấy (hệ thống tự sinh nhiều mã đề, in đề và phiếu, chấm phiếu quét ngay trên hệ thống, lưu ảnh phiếu cho giảng viên soát và sinh viên xem lại; có thể dùng Moodle Offline Quiz thay thế)**,
**kéo bài làm đã chấm từ Moodle về**, **phân tích chất lượng câu hỏi (p, DI)** và **đo lường mức độ đạt CĐR** theo đúng các biểu mẫu của HCMUTE:
BM6a–6d (CĐR môn học, cả BM6c riêng từng bài kiểm tra) và BM2a–2b (Excel + Word), BM3b–3c, bảng phân công đánh giá PIs (CĐR chương trình đào tạo, PI), kèm **lộ trình ôn tập cá nhân hóa** cho sinh viên.

Hệ thống dành cho **giảng viên / bộ môn**; sinh viên làm bài và xem kết quả phân tích trên **Moodle**. Hai hệ thống nối với nhau qua plugin Moodle `local_clo` (nút *Phân tích CĐR* đăng nhập một lần, Web Service tạo Quiz / Offline Quiz và nhận kết quả) và cầu nối CSDL chỉ đọc để kéo bài làm – xem `HUONG_DAN_CAI_DAT.md`.

> **Cài trên Windows + XAMPP:** xem `HUONG_DAN_CAI_DAT.md` (các tệp trong `scripts\`). Sau khi cập nhật bản 15/10 cần chạy lại **scripts\cai_dat.bat**
> (thư viện reportlab, opencv-python-headless) và chép lại plugin `moodle/local/clo` phiên bản 1.15.0, sau đó vào Moodle → Quản trị trang để nâng cấp. Plugin hỗ trợ đồng bộ câu hỏi, Quiz một câu mỗi trang để đo thời gian trả lời và giới hạn Quiz phụ đạo cho sinh viên được giao.
> Bài trực tuyến đã đồng bộ trước bản thời gian làm bài: bấm **Đồng bộ lại** để lấy thời điểm trả lời từng câu.

### Bổ sung theo góp ý 15/10

| Góp ý | Đã làm |
|---|---|
| Quản lý theo CTĐT, đề cương chi tiết | Nạp sẵn 3 CTĐT **CNTT 2026**, **KTDL 2026** và **ATTT 2026** từ file PDF của khoa (`tools/ctdt_2026/doc_ctdt.py` → `database/04_ctdt_2026.sql`): 7 PLO, 17 PI (trình độ năng lực), 79/57 học phần (tín chỉ LT/TH, cấu trúc, tiên quyết, khối kiến thức, học kỳ, mô tả), ma trận học phần – PI. Trang *Chương trình đào tạo* và **Đề cương chi tiết** từng học phần (in được). |
| GV không sửa học phần, CLO | Học phần, chương, CLO, ma trận PI do **Bộ môn** quản lý; GV chỉ xem (API trả 403). |
| Giao diện | Thanh điều hướng trên cùng, tên GV góc phải; luồng **Môn học → các lớp GV dạy → bài KT**; bấm môn xem đề cương, lớp, kết quả CĐR của môn. |
| Lớp ⇄ Moodle | Tự gắn lớp với khóa học Moodle **trùng mã lớp** (một nút cho cả môn, kèm cập nhật SV); liên kết mở khóa học Moodle từ lớp; nút *Phân tích CĐR* trên Moodle mở đúng lớp. **Dùng một đề cho nhiều lớp** cùng môn và tạo Quiz cho từng lớp. |
| Câu hỏi 2 chiều với Moodle | Web Service `local_clo_sync_questions` + đọc ngân hàng câu hỏi Moodle: đẩy câu mới/sửa (Moodle tạo phiên bản mới), lấy câu sửa trên Moodle về, nhập câu GV soạn trên Moodle và gắn mã QB-n. |
| Nhập điểm thủ công / Excel | Bài KT **nhập điểm** (câu/ý chấm tay gắn CLO): lưới nhập điểm, bảng điểm mẫu Excel, hoặc tạo bài từ **file Excel bất kỳ** (bài làm ngoài hệ thống). Độ khó/độ phân biệt nhiều mức điểm, Cronbach's alpha. |
| Gộp 2–3 bài để đánh giá CĐR | Chọn bài làm minh chứng BM6; **Phân tích gộp** (cộng điểm theo SV hoặc cộng dồn lượt) → CLO và đóng góp PLO/PI từng CTĐT, xuất Excel. |
| Phụ đạo | Mỗi SV sai bao nhiêu câu, bấm SV xem danh sách câu sai (đã chọn – đáp án đúng – CLO – chương), **tạo bài phụ đạo** (câu đã sai + câu tương tự cùng CLO). |
| Đề & phiếu giấy, chấm phiếu | **Hệ thống tự sinh mã đề**, xem trước đề (1 cột hoặc **chia 2 cột**) và **phiếu trả lời** ngay trên màn hình, sửa câu tại chỗ, xuất PDF/Word/đáp án; mỗi câu 2–6 phương án, phiếu in đúng số ô. **Chấm phiếu bằng ảnh quét hoặc ảnh chụp điện thoại** (OpenCV: 4 ô định vị, nắn phối cảnh), soát/sửa rồi lưu. Ảnh phiếu được lưu để giảng viên soát/sửa; giảng viên xem ngay trong hệ thống (màn hình chấm và hồ sơ sinh viên) ảnh phiếu, từng câu đúng/sai, đáp án đúng theo đúng mã đề và tài liệu cần ôn; khi công bố, sinh viên xem lại đúng nội dung đó trên Moodle. Vẫn giữ lựa chọn Moodle Offline Quiz. |
| Tạo bài KT ở môn học, chọn lớp khi xuất | Nút **+ Tạo bài KT** ngay trên thẻ môn; đề lưu ở môn (*đề của môn*), khi xuất bấm **Giao cho lớp HP / Xuất** chọn các lớp – mỗi lớp nhận bài riêng (kèm Quiz Moodle). Hộp chọn hình thức dạng thẻ, hộp thoại chuẩn hóa cỡ, không tràn ngang trên màn hình hẹp. |
| Kết quả cho sinh viên trên Moodle | Khi giảng viên **công bố**, trang *Kết quả phân tích CĐR* trên Moodle hiện: điểm và điểm trung bình lớp, số câu đúng/sai/bỏ trống, **radar theo CLO và theo chương**, bảng CLO và bảng theo chương, chẩn đoán và lộ trình ôn tập, **các câu làm sai kèm đáp án đúng và trang học liệu nên đọc lại**, bảng chi tiết từng câu có bộ lọc và liên kết xem lại bài làm. Giảng viên chọn riêng cho từng bài, ngay lúc đưa bài lên Moodle hoặc đổi sau, sinh viên được xem lại gì sau khi làm xong: **Đầy đủ** (điểm, đúng/sai, đáp án đúng, lời giải), **Điểm và đúng/sai** (chưa cho xem đáp án đúng) hoặc **Chỉ điểm** (ví dụ bài còn dùng lại). Với bài trực tuyến, mức chọn áp dụng luôn vào mục xem lại của Quiz trên Moodle; với bài giấy áp dụng vào trang kết quả. Trong hệ thống giảng viên vẫn xem đủ. Sinh viên còn **tra cứu trong tài liệu của môn** (trang `search.php`, hệ thống tìm theo nghĩa và từ khóa, vé xác thực có chữ ký hết hạn sau 60 giây). |
| Thời gian trả lời từng câu, cảnh báo GV | Lấy thời điểm SV chọn đáp án từng câu từ Moodle (`question_attempt_steps`, chỉ đọc) → thời gian từng câu, thẻ **Thời gian làm bài**: cảnh báo SV **chọn đại rồi nộp** (vd. 50 câu/5 phút), **chọn xong không nộp chờ hết giờ**, bỏ dở; ngưỡng chỉnh được, diễn biến từng SV, xuất Excel; số cảnh báo hiện ở danh sách bài KT. Nên đặt Quiz 1 câu/trang. |

## Cấu trúc thư mục

| Thư mục | Nội dung |
|---|---|
| `moodle/local/clo` | Plugin Moodle: nút SSO, Web Service tạo Quiz / Offline Quiz, nhận kết quả, trang kết quả cho SV |
| `moodle/mod/offlinequiz_v4.5.4.zip` | Plugin Offline Quiz (GPL v3, mã gốc): in đề + phiếu, nhận diện phiếu quét, chấm bài thi giấy |
| `moodle/theme/ute` | Giao diện UTE LMS cho Moodle |
| `database/01_schema.sql` | CSDL `assessment_db` – 58 bảng, 10 view (MySQL 8) |
| `database/02_moodle_bridge.sql` | Cầu nối **chỉ đọc** tới CSDL Moodle 4.x: view + thủ tục `sp_sync_exam` (Reverse Shuffle) |
| `database/03_seed_reference.sql` | Dữ liệu tham chiếu dùng chung: mức Bloom, học kỳ, giảng viên và phân công đánh giá HKI 2023-2024 (sinh bởi `gen_seed_reference.py`); không còn CTĐT KTDL cũ, chỉ dùng 3 CTĐT 2026 |
| `database/04_ctdt_2026.sql` | CTĐT CNTT 2026, KTDL 2026 đọc từ PDF (sinh bởi `tools/ctdt_2026/doc_ctdt.py`) |
| `database/05_ctdt_attt_2026.sql` | CTĐT An toàn thông tin 2026 (7 PLO, 17 PI, 57 học phần, 274 ô ma trận) lấy từ PDF của khoa |
| `database/06_attt_dieu_chinh_theo_bm3.sql` | Điều chỉnh ánh xạ học phần – PI của ATTT 2026 theo bảng BM3 thầy gửi (6 học phần) và kế hoạch đo PLO lần 1 năm học 2024-2025 (chỉ tiêu 75%) cho ba CTĐT 2026 |
| `database/00_moodle_subset_for_test.sql` | 22 bảng Moodle 4.4 (từ install.xml) – chỉ dùng cho kiểm thử tự động |
| `backend/` | FastAPI + SQLAlchemy 2 + Pandas (Analysis Engine), xuất Excel/Word |
| `frontend/` | React 19 + Vite + Chart.js |
| `scripts/` | Tệp `.bat` chạy trên Windows: `cai_dat`, `chay`, `tao_du_lieu_demo`, `kiem_thu` |
| `tools/moodle_e2e/` | Kiểm thử đầu-cuối với **Moodle 4.5 thật** |
| `docker-compose.yml`, `docker/` | MySQL 8.0 + Moodle 4.5 + hệ thống |
| `moodle/theme/ute/` | Giao diện Moodle "UTE – Khảo thí & CĐR" (kế thừa Boost) |
| `database/heidisql/` | Tệp SQL chạy trực tiếp trong HeidiSQL (MariaDB 10.4+) |
| `.gitignore`, `.gitattributes`, `backend/cau_hinh.env.example`, `scripts/cau_hinh_may.example.bat` | Không đưa `.venv`, `__pycache__`, cấu hình có mật khẩu/token lên Git; máy mới tự tạo `cau_hinh.env` từ tệp mẫu; đường dẫn Moodle/PHP riêng từng máy khai báo trong `scripts/cau_hinh_may.bat` (nếu cần) |

## Chạy bằng Docker

```bash
docker compose up -d --build
```

- Hệ thống: http://localhost:8000 — `gv.son / Gv@123456` (giảng viên), `admin / Admin@123` (bộ môn); sinh viên `22130001 / Sv@123456` đăng nhập **Moodle**
- Moodle: http://localhost:8080 — `admin / Moodle@123456` (lần đầu tự cài bằng CLI, mất vài phút)
- Nếu hệ thống khởi động trước khi Moodle cài xong: vào **Kết nối Moodle → Cài đặt cầu nối** (hoặc `docker compose restart app`).
- Tài khoản MySQL `tlcn` của hệ thống chỉ có quyền **SELECT** trên schema `moodle`.

> Ghi chú trung thực: môi trường phát triển của nhóm không kéo được image từ Docker Hub nên `docker compose` chưa được chạy thử
> trọn vẹn; từng thành phần đã được kiểm chứng riêng (xem mục Kiểm thử), gồm cả quá trình khởi động với đúng bộ quyền MySQL trong `docker/mysql/init.sql`.

## Chạy thủ công (không Docker)

```bash
# 1) CSDL (MySQL 8.0+) – tạo user có quyền trên assessment_db và SELECT trên moodle
cd backend && pip install -r requirements.txt
echo 'DATABASE_URL=mysql+pymysql://USER:PASS@127.0.0.1:3306/assessment_db?charset=utf8mb4' > .env
python -m app.cli init-db          # 58 bảng + dữ liệu tham chiếu
python -m app.cli seed-demo        # tài khoản, môn DBMS330284, 4 CLO, 30 câu hỏi, lớp HP 40 SV, 2 bài KT
python -m app.cli seed-kho-du-lieu  # (tùy chọn) môn Kho dữ liệu DAWH430784 của GV Trần Trọng Bình: 13 CĐR, đề cương, 200 câu hỏi, lớp 40 SV có điểm quá trình, project và 4 bài trắc nghiệm, rubric
python -m app.cli install-bridge   # khi đã có CSDL Moodle trên cùng server

# 2) Giao diện
cd ../frontend && npm install && npm run build     # backend tự phục vụ frontend/dist
cd ../backend && uvicorn app.main:app --port 8000  # tài liệu API: http://localhost:8000/docs
```

Phát triển giao diện: `npm run dev` (cổng 5173, tự chuyển `/api` sang cổng 8000).

## Quy trình demo

1. **GV** `gv.son` → *Ngân hàng câu hỏi*: xem/sửa câu hỏi, gắn CLO có trọng số; câu đã có kết quả thi bị khóa, chỉ được *Hủy*.
2. *Môn học của tôi → DBMS330284 → + Tạo bài KT*: chọn hình thức, chọn câu theo CLO/chương (hoặc sinh đề theo ma trận), xem độ phủ điểm theo CLO → *Lưu đề của môn* → **Giao cho lớp HP / Xuất** chọn lớp (mỗi lớp một bài, tạo luôn Quiz Moodle).
3. Bài **online**: *Tải Moodle XML* → nhập vào Moodle, tạo Quiz → *Liên kết* ID quiz → *Đồng bộ & phân tích*.
   Bài **giấy**: *Tạo đề thi giấy trên Moodle* (số mã đề, xáo câu/phương án) → tải đề, phiếu trả lời, đáp án từng mã đề (PDF/Word, .zip) để in
   → SV làm bài, ghi MSSV trên phiếu → quét phiếu, tải ảnh lên Moodle → **Moodle nhận diện & chấm** → *Đồng bộ & phân tích*.
4. Xem *Phân tích câu hỏi* (p, DI Kelley 27%, phân bố phương án), *Kết quả sinh viên* theo CLO.
5. *Kết quả CĐR (BM6)*: BM6a kế hoạch, BM6b tổng hợp, minh chứng BM6c/6d từng CLO, nhập nhận xét → **Xuất bộ BM6 của lớp (.xlsx)** hoặc **Xuất theo từng bài KT** (tệp BM6c riêng cho một bài kiểm tra, kèm MSSV – họ tên; cũng có nút ở trang bài KT).
6. *Công bố kết quả lên Moodle* → đăng nhập Moodle bằng SV `22130001` → khóa học → *Kết quả phân tích CĐR*: radar CLO và lộ trình ôn tập.
0. Khóa học mới tạo trên Moodle (GV là Teacher) hiện ở trang *Lớp học phần* → **Đưa vào hệ thống**.
7. **Bộ môn** `admin`: *Chương trình đào tạo*, *Học phần & đề cương* (thêm học phần, lớp HP + GV phụ trách; khai báo chương, CLO–PLO – xem HUONG_DAN_CAI_DAT.md), *Kế hoạch đo PI (BM3b)*, *Tổng hợp PLO (BM2/BM3c)* → **Xuất BM2/BM3 (.xlsx)** (BM2a kế hoạch, BM2b tổng kết, BM3b/BM3c từng CĐR) hoặc **Xuất BM2 (.docx)** đúng mẫu văn bản Word; trang Kế hoạch đo PI có nút **Xuất bảng phân công** đánh giá PIs theo học kỳ.

## Kiểm thử

```bash
python tools/kiem_thu/chay_kiem_thu_toan_bo.py --omr   # kiểm thử TOÀN BỘ: 312 ca + độ phủ 148/148 API + bảng kết quả docs/kiem_thu/KET_QUA_KIEM_THU.xlsx
cd backend && python -m pytest tests -q        # 411 ca: Analysis Engine, BM6c/6d, xuất biểu mẫu BM2/BM3/BM6 (Excel + Word) và phân công, API, phân quyền môn học & khóa học Moodle, sinh đề theo ma trận, SSO, nhập câu hỏi/gán CLO từ file, bài giấy từ Offline Quiz, CTĐT 2026 & đề cương, phân quyền GV chỉ xem CLO, nhập điểm/Excel, gộp bài, phụ đạo, đề giấy + chấm phiếu ảnh (OMR, cả phiếu gạch chéo và nét bút đè ô định vị), thời gian làm bài & cảnh báo, nhập môn học / lớp / phân công từ Excel, nâng cấp CSDL
python ../tools/omr/kiem_tra_omr.py          # độ bền bộ chấm phiếu: 6 điều kiện ảnh × 30 phiếu, 7 kiểu tô
python tests/ui_screens.py                     # Playwright: chụp 47 màn hình, bắt lỗi console
python ../tools/moodle_e2e/run_real_moodle_e2e.py /duong/dan/moodle   # E2E với Moodle 4.5 thật
python ../tools/moodle_e2e/kiem_tra_dong_bo_cau_hoi.py http://localhost:8000 gv.son Gv@123456 <id môn> <id khóa học Moodle>   # đồng bộ câu hỏi 2 chiều
```

Kiểm thử tự động dùng CSDL Moodle **mô phỏng** riêng (`moodle_sim`) và từ chối xóa một CSDL Moodle thật.
Kịch bản E2E dùng chính API của Moodle 4.5.14 để nhập tệp XML do hệ thống xuất, tạo Quiz xáo trộn phương án và cho 38 SV làm bài;
kết quả đồng bộ khớp 100% với điểm Moodle tự chấm (760/760 câu trả lời, 38/38 tổng điểm) ở cả 3 cách tính điểm của quiz
(điểm cao nhất, lượt đầu, lượt cuối).

## Cách tính CLO, PI, PLO

Cả ba mức dùng cùng một quy tắc đếm lượt sinh viên đạt (`analysis.aggregate`, `services/results.py`):

1. **Điểm CLO của một bài làm** = tổng (điểm đạt × trọng số câu–CLO) / tổng (điểm tối đa × trọng số) × 100. Bài làm **đạt CLO** khi điểm này không thấp hơn ngưỡng của CLO (mặc định 60%, chỉnh trong kế hoạch CLO).
2. **CLO của lớp học phần (BM6b, BM6d)** = số bài làm đạt / số bài làm được đánh giá, cộng dồn qua các bài kiểm tra được chọn làm minh chứng (có thể lọc theo loại bài). Đạt khi tỷ lệ không thấp hơn chỉ tiêu (mặc định 70%).
3. **PI (BM3c, BM6c)** = mỗi sinh viên được đếm **một lần** cho mỗi kế hoạch đo PI. Hệ thống cộng điểm đạt và điểm tối đa từ các CLO minh chứng của kế hoạch qua các bài phù hợp. Sinh viên đạt khi tổng điểm đạt không thấp hơn tổng (điểm tối đa × ngưỡng của từng CLO). Tỷ lệ PI = số sinh viên đạt / số sinh viên được đánh giá. Khi kế hoạch chưa chọn CLO, dùng các CLO của học phần gắn trực tiếp với PI đó. Kế hoạch thiếu CLO hoặc bài làm có minh chứng sẽ chưa có kết quả. Khi đổi CTĐT của sinh viên, hệ thống tính lại PI và PLO ở các học phần và học kỳ có minh chứng của sinh viên đó.
4. **PLO (BM2, BM3c dòng tổng)** = cộng dồn kết quả các PI thuộc PLO trong một năm học; đạt khi không thấp hơn chỉ tiêu của PLO (kế hoạch đo năm học, nếu không có thì chỉ tiêu mặc định của PLO).

CLO cộng dồn theo lượt bài làm, PI tính theo sinh viên, PLO cộng dồn kết quả các PI; không lấy trung bình các tỷ lệ và không có trọng số riêng giữa các PI. Nếu trường quy định cách khác (trọng số, trung bình có trọng số), chỉ cần đổi `analysis.aggregate` và `recompute_pi_plans` / `recompute_plo`.

## Dữ liệu minh họa

PLO và PI lấy từ quyết định CTĐT 2026 của CNTT, CNTT Việt–Nhật, KTDL và ATTT. Học phần do khoa khác phụ trách được đánh dấu theo đơn vị quản lý, vẫn có thể đối chiếu CLO theo đề cương nguồn. Luồng lập kế hoạch đo PI tại khoa giới hạn ở học phần thuộc khoa quản lý. Lớp `DBMS330284_02` có bài tự luận nhập điểm để minh họa gộp bài và nhập điểm.

Bộ dữ liệu 2026 có 41 liên kết CLO–PI đã chốt. Migration bổ sung liên kết khi có đủ học phần, CLO và PI tương ứng, đồng thời ưu tiên mức đã lưu. Các dòng còn thiếu dữ liệu tham chiếu được thử lại ở lần nâng cấp tiếp theo. Danh sách và căn cứ nằm trong [dữ liệu CLO–PI](backend/app/data/clo_pi_approved_2026.json).
Nội dung CLO, câu hỏi, danh sách sinh viên và bài làm của môn DBMS330284 là **dữ liệu giả lập** để minh họa
(năng lực SV sinh theo mô hình IRT 1 tham số; câu 24 được cố ý làm "câu bẫy" để thấy DI âm).

## Bản gộp nhánh QuocThi + đơn giản hóa giao diện
- CLO được đánh giá **theo lớp** (BM6b). Với từng sinh viên, hệ thống chỉ cho biết **yếu ở chương nào, câu nào** để ôn tập.
- Mục **Ôn tập** gom nhóm SV yếu theo chương → tạo bài kiểm tra lại cho đúng nhóm đó (không tính vào CLO).
- Trang **Hướng dẫn sử dụng** (menu) và khung "Hướng dẫn cho trang này" (thu gọn sẵn) dành cho người mới dùng.
- Nút/màu thống nhất: một nút chính màu xanh cho mỗi khu vực; biểu đồ chi tiết nằm trong mục "Xem thêm".
- Nút **In đề cương (xem trước)** (hoặc Ctrl+P) ở trang đề cương mở hộp xem trước PDF A4 theo mẫu đề cương chi tiết của Trường ĐH Công nghệ Kỹ thuật TP.HCM (mục đánh số, bảng CLO, nội dung theo chương, đánh giá, ô ký); từ đó chọn **In** hoặc **Tải PDF**.

## Bản hoàn thiện nhánh Tanyen (sau khi gộp main)
- **Tổng quan** là trang đầu: việc cần làm, số liệu nhanh, lối tắt tới từng chức năng; menu chia nhóm (Bắt đầu, Giảng dạy, Tra cứu, Trợ giúp), mỗi mục có mô tả ngắn.
- Bấm cả dòng lớp để vào lớp; câu chữ giao diện dùng tên thông thường thay cho mã biểu mẫu.
- **Rubric chấm điểm**: tạo bảng tiêu chí theo môn (mỗi tiêu chí đo một CLO), chấm theo mức, điểm và mức đạt CLO tính tự động.
- **Biểu đồ theo chuẩn**: tỷ lệ đạt CLO có khoảng tin cậy 95% (Wilson) và vạch chỉ tiêu; phổ điểm dạng cột liền; biểu đồ độ khó – độ phân biệt có vùng lý tưởng.
- **Vòng cải tiến**: hành động cải tiến cho CLO chưa đạt, xu hướng CLO qua các học kỳ, cảnh báo cỡ mẫu nhỏ.
- **Nhập từ Excel** (quản trị, menu Đào tạo → *Nhập từ Excel*): một file gồm năm sheet *Giảng viên*, *Môn học*, *Lớp học phần*, *Phân công*, *Sinh viên* (MSSV, họ tên, lớp sinh hoạt, mã lớp HP để ghi danh) (`services/catalog_import.py`). Tải file mẫu đã điền sẵn dữ liệu hiện có; ở sheet lớp và phân công, gõ mã môn / mã giảng viên thì tên tự hiện (công thức tra), hoặc chỉ gõ tên giảng viên thì hệ thống tra mã. Hệ thống kiểm tra trước (không ghi), báo lỗi theo từng sheet và dòng; chỉ khi không có lỗi và người dùng xác nhận mới ghi, toàn bộ trong một giao dịch. Nhập lại cùng file là an toàn (tạo / cập nhật / giữ nguyên). Học kỳ chưa có được tạo kèm ngày mặc định. Giảng viên tạo từ Excel chưa có tài khoản Moodle cho tới khi đăng nhập lần đầu nên lớp của họ chỉ nối Moodle được sau đó. Các ô chọn giảng viên và môn học trong giao diện đều gõ được mã hoặc tên. Trang từng lớp cũng nhận danh sách sinh viên dạng Excel (.xlsx, có file mẫu) lẫn CSV.
- **Nhập chương trình đào tạo từ Excel** (mục *6. Chương trình đào tạo* trong *Nhập từ Excel*): bảy sheet *CTĐT*, *PLO*, *PI*, *Học phần CTĐT*, *Đóng góp PI*, *CLO*, *CLO-PI*; file mẫu điền sẵn dữ liệu hiện có (tải xuống, sửa, nhập lại không đổi gì nếu không sửa). Xem trước từng dòng tạo/cập nhật, có lỗi thì không lưu gì; không xóa dữ liệu nào chỉ vì thiếu dòng trong file; CLO có trong sheet CLO-PI thì danh sách PI của CLO được thay bằng đúng các dòng trong file và kết quả PI/PLO của môn được tính lại. Hệ thống không tự đọc file PDF/Word của quyết định.
- **Học liệu theo lớp** (làm lại bởi nhánh QuocThi): lấy PDF từ khóa học Moodle của lớp, gợi ý trang cần đọc cho câu sinh viên làm sai.

### Tải học liệu từ hệ thống (nhánh Tanyen)
Tab **Học liệu** của lớp có nút **Tải học liệu lên** (chọn PDF + các lớp cùng môn, hệ thống tự đăng lên khóa Moodle của từng lớp
bằng `local_clo_add_resource` rồi đồng bộ và nạp), **Dùng cho lớp khác** ở từng học liệu và **Sao chép từ lớp khác** (lấy toàn bộ
học liệu của lớp cũ sang lớp mới). Moodle phải nhận được tệp lớn: `docker/moodle/Dockerfile` nâng `post_max_size`/`upload_max_filesize`
lên 256 MB (cần dựng lại ảnh Moodle). Từ điển thuật ngữ Việt–Anh theo môn: `backend/app/services/rag/synonyms/<mã môn>.txt`.

### Kiểm tra học liệu có đúng môn
Mỗi tệp được so với CLO và ngân hàng câu hỏi của môn (`services/rag/relevance.py`): một trang tính là liên quan khi có từ 4 thuật ngữ
đặc trưng của môn; từ 50% số trang liên quan là "ok", 30–50% chỉ cảnh báo, dưới 30% là **không thuộc môn**. Khi tải lên, tệp có cảnh báo chưa được đăng ngay: hệ thống hiện cảnh báo và chỉ đăng lên Moodle sau khi giảng viên xác nhận (quyền quyết định thuộc về giảng viên); tệp lạc môn, dù tải lên hay đồng bộ từ Moodle, chuyển sang trạng thái *Không đúng môn* (giảng viên bấm **Vẫn dùng** nếu đánh giá nhầm) và không
dùng để gợi ý trang; lựa chọn **Vẫn dùng** được ghi nhớ (cột `relevance_ok`) nên tệp đó được dùng để gợi ý bình thường. Lệnh `python -m app.cli do-lien-quan-hoc-lieu` in số liệu từng tệp để chỉnh ngưỡng. Môn có dưới 15 câu hỏi/CLO thì không kiểm tra. Các từ tiếng Anh phổ thông (where, while, system, allow...) không được tính là thuật ngữ đặc trưng, vì ngân hàng câu hỏi nhỏ dễ chứa chúng và làm tài liệu lạc môn bị cho là đúng môn.

### Đo chất lượng chuỗi RAG

`scripts\do_chat_luong_rag.bat` đo từng giai đoạn trên bài giảng mẫu (dựng bởi `tools/moodle_e2e/hoc_lieu_mau.py`) trộn với các PDF trong thư mục `nguon_tham_khao`: đổi định dạng, đọc PDF, chia đoạn, kiểm tra đúng môn, BM25 và cổng từ khóa; khi máy có `sentence-transformers` thì đo thêm vectơ MiniLM và kiểm định thống kê trên `backend/eval/rag_gold_mau.json`. Đặt biến `RAG_PDF_DIR` để đo tiếp bộ `eval/rag_gold.json` của môn Kho dữ liệu lớn. Kết quả ghi ở `docs/kiem_thu/rag`.

### Lọc trùng học liệu

Ba lớp kiểm tra; tệp trùng từng byte bị bỏ qua, nội dung trùng thì cảnh báo và chờ giảng viên xác nhận mới đăng:

1. **Trùng từng byte** – mã SHA-1 của tệp; lớp đã có thì báo "Lớp đã có học liệu này" và không đăng lên Moodle.
2. **Trùng nội dung khi đăng** (`services/rag/duplicate.py`) – tệp PDF có lớp chữ được rút thành tập băm các cụm 5 từ liền nhau
   và so với từng học liệu đã nạp của lớp; phần chung ≥ 90% tập nhỏ hơn thì cảnh báo "Nội dung trùng …" và hỏi lại giảng viên trước khi đăng (bắt được PDF xuất lại
   hoặc nén lại, và tệp nằm trọn trong tệp khác). Giáo trình quét chưa có chữ trước khi OCR nên bỏ qua bước này.
3. **Trùng nội dung sau khi nạp** – bản nạp sau bị đánh dấu "Trùng … nội dung" trên danh sách học liệu và không dùng để gợi ý trang
   (không hiện hai lần cùng một trang). Gỡ bản thừa bằng nút bỏ chọn. Dưới 60 cụm từ thì không kết luận.

### Học liệu PowerPoint / Word (đổi sang PDF)
Giảng viên có thể tải lên `.pptx .ppt .pptm .ppsx .odp .docx .doc .docm .odt .rtf` (không chỉ PDF). `services/rag/convert.py` đổi tệp sang PDF bằng
LibreOffice chạy ngầm (`soffice --headless`, gói `libreoffice-core/writer/impress` trong `backend/Dockerfile`), rồi bản PDF đi qua đúng các bước của PDF
thường: kiểm tra lạc môn và trùng nội dung (trên chữ của bản PDF), đăng lên Moodle, lập chỉ mục. Mỗi slide là một trang, nên gợi ý "trang 12" mở đúng slide 12.

- **Đăng cả hai tệp**: bản PDF (tên "… (bản PDF)", dùng để mở đúng trang) và tệp gốc (để SV tải). Tệp gốc không được nạp làm học liệu tìm kiếm.
- **Chống đăng lại cùng một tệp**: bản PDF đổi ra khác nhau mỗi lần nên SHA-1 của PDF không đủ; cột `origin_hash` giữ SHA-1 của tệp gốc, `origin_name` giữ tên tệp gốc.
- **An toàn / vận hành**: mỗi lần đổi chạy trong tiến trình con với hồ sơ LibreOffice riêng, không mạng, timeout 150 giây, giết cả nhóm tiến trình khi quá hạn,
  chạy lần lượt (khóa tệp dùng chung giữa các worker); từ chối trước khi đổi nếu sai chữ ký tệp, có mật khẩu hoặc giải nén quá 600 MB.
- **Phông chữ**: Carlito/Caladea (thay cho Calibri/Cambria) thiếu nhiều chữ Việt có dấu (ị ấ ỗ ủ ả…) và làm lớp chữ của PDF bị vỡ thành dòng một ký tự, nên bảng thay
  phông của LibreOffice được ghi vào hồ sơ tạm để dùng Liberation; nếu vẫn thấy chữ vỡ (phông lạ của tệp) hệ thống thêm cảnh báo vào kết quả đăng.
- **Chưa làm**: tệp Office giảng viên tự đăng thẳng lên Moodle vẫn bị bỏ qua khi đồng bộ (danh sách ghi rõ cách xử lý); hình trong slide chỉ được tìm qua chữ đi kèm.
- Bản `python:3.12-slim` cần cài lại image sau khi cập nhật (thêm khoảng vài trăm MB).

### Tài liệu quét (OCR)
PDF chỉ gồm ảnh (không có lớp chữ) được nhận dạng chữ tiếng Việt bằng Tesseract (`services/rag/ocr.py`, gói `tesseract-ocr` + `tesseract-ocr-vie`
đã cài trong `backend/Dockerfile`) rồi cắt chunk như tài liệu thường; tiêu đề mục được nhận từ đánh số (`1.2.`, `Chương 3`) vì ảnh quét không có
thông tin phông chữ. Chữ nhận dạng có thể sai dấu, nên tìm theo nghĩa quan trọng hơn khớp từ khóa với loại tài liệu này. Giáo trình 280 trang mất khoảng 4 phút
trên 2 nhân CPU; đặt `RAG_OCR=0` để tắt, khi đó trang ảnh vẫn được mô tả bằng mô hình thị giác như trước.

Tìm vectơ mặc định bằng NumPy; đặt `RAG_INDEX=faiss` (cài `faiss-cpu` trong `requirements-semantic.txt`) để dùng FAISS `IndexFlatIP`, kết quả trùng với NumPy.

### Kiểm chứng truy xuất học liệu
Trang bài kiểm tra → **Kiểm chứng truy xuất** (`/exams/<id>/rag-check`, chỉ đọc) có 3 tab: *Kết quả từng câu* (trang ứng viên kèm điểm BM25, cosine, quyết định của cổng,
thanh kéo K/τ/δ để xem ngưỡng ảnh hưởng thế nào), *Chunk của tài liệu* (nội dung từng chunk, độ dài, số trang quét) và *Đo kết quả*: tải phiếu gán nhãn
(`/api/exams/<id>/rag/label-sheet`, không kèm điểm hệ thống, thứ tự trang xáo trộn), hai người điền `nhan_1`/`nhan_2` độc lập rồi tải lên để tính κ, Hit@K,
độ chính xác, tỉ lệ gợi ý sai trên câu không có đáp án và khoảng tin cậy Wilson 95%. Nhãn chỉ xử lý trên trình duyệt, không lưu vào hệ thống.

### Tìm theo nghĩa và gợi ý ôn từ học liệu
- `semantic.dense_top`: tìm đoạn GẦN NGHĨA bằng vector MiniLM đa ngôn ngữ (đã nạp sẵn trong ảnh Docker, `SEMANTIC=1`), trộn với BM25 bằng RRF
  ở ô "Thử tìm trong học liệu" và ở gợi ý cho sinh viên – câu tiếng Việt vẫn tìm được trong giáo trình tiếng Anh. Không có thư viện
  hoặc đoạn chưa có vector thì chỉ dùng BM25 như cũ. Model có sẵn, KHÔNG phải huấn luyện.
- Trang bài kiểm tra → Kết quả → **Gợi ý ôn từ học liệu**: giảng viên xem trước từng câu sinh viên sai sẽ được gợi ý đọc trang nào.

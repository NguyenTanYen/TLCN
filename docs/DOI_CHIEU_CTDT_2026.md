# Đối chiếu dữ liệu CTĐT 2026 với quyết định ban hành

Nguồn: bốn quyết định ban hành CTĐT 2026 của trường (CNTT, KTDL, ATTT, CNTT hệ Việt – Nhật). Phụ lục II của mỗi quyết định là ma trận học phần – PI; phần 7.3 là danh sách PLO, PI và trình độ năng lực; phần 9 là danh sách học phần.

## Kết quả đối chiếu

| CTĐT | PLO / PI | Ma trận học phần – PI | Ghi chú |
|---|---|---|---|
| CNTT 2026 | 7 PLO, 17 PI khớp quyết định | 162 ô, khớp 100% | Mã `ENCO240126` trong quyết định, `ENCO240226` trong dữ liệu: quyết định ghi hai mã khác nhau ở hai chỗ |
| KTDL 2026 | 7 PLO, 17 PI khớp quyết định | 246 ô đọc được, khớp 100% | |
| ATTT 2026 | 7 PLO, 17 PI | Điều chỉnh có chủ đích theo bảng BM3 của khoa (`06_attt_dieu_chinh_theo_bm3.sql`) | Mã một số học phần trong quyết định khác bản BM3 |
| CNTT (hệ Việt – Nhật) 2026 | 7 PLO, 17 PI (nạp mới) | 147 ô trên 47 học phần | Xem phần dưới |

## CNTT hệ Việt – Nhật: các điểm không nhất quán trong quyết định

1. Phần 7.3 đánh số PLO khác Phụ lục II và III (PLO2 là học tập suốt đời, PLO7 là đạo đức). Phụ lục II và III dùng cùng cách đánh số với CTĐT CNTT, nên dữ liệu dùng cách đánh số của Phụ lục II và đối chiếu từng PI theo nội dung (đạo đức = PLO2, học tập = PLO3, làm việc nhóm = PLO4, giao tiếp = PLO5, thiết kế = PLO6, công nghệ = PLO7). Nội dung 17 PI và trình độ năng lực khớp với phần 7.3.
2. PI7.2 của hệ Việt – Nhật là "Áp dụng công nghệ dữ liệu lớn để tạo ra giải pháp CNTT", khác PI7.2 của CNTT hệ chuẩn ("công nghệ mạng máy tính").
3. Một số mã học phần ghi hai cách trong cùng quyết định: `INPR140285`/`INPR130285`, `DBSY240184`/`DBSY230184`, `DIGR240485`/`DIGR230485`, `MATH132401`/`MATH132101`, `MATH132501`/`MATH133601`, và các mã tiếng Nhật `VJEC…`. Dữ liệu dùng mã ở phần 9 (danh sách học phần).
4. Phụ lục II còn liệt kê học phần của chuyên ngành Mạng và An ninh mạng (`NPRO430980`, `ADNT330580`, `ETHA332080`, `CNDE430780`, `NSEC430880`) và `ENCS330537`, trong khi phần 9 chỉ có ba chuyên ngành CNPM, HTTT, TTNT. Các dòng này không được nạp vì học phần không thuộc danh sách học phần của CTĐT.
5. Dòng `DLEA432085` ghi số lượng 3 nhưng có 4 ô; dữ liệu theo 4 ô (giống CTĐT CNTT).
6. Giáo dục thể chất, giáo dục quốc phòng và tiếng Anh không đưa vào danh sách học phần đo CĐR (giống cách xử lý của các CTĐT khác).

## Cách tính khi sinh viên của CTĐT khác học chung môn

- Kết quả CLO của lớp tính trên toàn bộ sinh viên của lớp.
- PI và PLO của một CTĐT chỉ tính trên sinh viên thuộc CTĐT đó; học phần phải có trong ma trận học phần – PI của CTĐT đó.

## Sinh viên chưa có CTĐT

- Học phần chỉ thuộc một CTĐT: sinh viên chưa gán CTĐT được tính vào CTĐT đó.
- Học phần dùng chung nhiều CTĐT: sinh viên chưa gán CTĐT không được tính vào PI/PLO của CTĐT nào (tránh đếm trùng); kết quả CLO của lớp vẫn tính đủ. Cần gán CTĐT ở trang chi tiết lớp học phần.
- Cơ sở: biểu mẫu BM3b/c lập theo từng CTĐT với "Tổng số SV đánh giá" của CTĐT đó; bài báo mô tả quy trình đo lường CĐR của Trường (JTE số 75B, 02/2023) nêu việc lọc SV theo khóa/ngành khi môn học chung và việc đo CĐR môn học (mọi CLO) làm đầu vào cho các PI của từng CTĐT. Bản quy trình gốc chưa có trong kho mã nên chưa dẫn điều khoản cụ thể.

## CLO lấy từ đề cương chi tiết

- Đề cương hiện có dùng chuẩn ELO đời cũ (phê duyệt 2018), không có mã PI của CTĐT 2026; vì vậy ánh xạ CLO–PI được suy ra: CLO nhóm 3 theo từ khóa làm việc nhóm, trình bày/báo cáo, tiếng Anh; các CLO còn lại chọn PI có mô tả gần nhất trong số PI của học phần ở ma trận CTĐT, mức I/R/M lấy từ ma trận.
- Ánh xạ này là gợi ý, giảng viên chỉnh lại ở trang CLO của học phần.
- Chưa nạp: học phần có đề cương nhưng không đọc được bảng CLO (LLCT, MATH, PHED, INMA, LEBU) hoặc mã không có trong CTĐT hiện có.


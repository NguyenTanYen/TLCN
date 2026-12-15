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

- Dữ liệu nguồn nằm trong [clo_sources_2026.json](../backend/app/data/clo_sources_2026.json). Mỗi dòng giữ nguyên mã CLO, nội dung, trang PDF và mã tham chiếu trong đề cương. Trình đọc [doc_clo.py](../tools/ctdt_2026/doc_clo.py) trích theo ô bảng, ghép hàng qua trang và nhận diện mẫu CLO lẫn mẫu G1.1. Bản PDF trùng byte trong các thư mục ngành chỉ được đọc một lần.
- Migration bổ sung các CLO còn thiếu theo đúng mã học phần khi học phần chưa có CLO hoặc mọi CLO hiện tại đều khớp nguồn hoặc bản seed cũ. Với mô tả bị cắt, chỉ nối phần còn thiếu khi mô tả hiện tại khớp dữ liệu seed cũ và là tiền tố của mô tả gốc. Các mô tả khác và ánh xạ đã lưu được giữ nguyên. Trường trình độ năng lực trong đề cương không được chép tự động sang Bloom hay mức I/R/M.
- Phụ lục II là nguồn xác định học phần được giao PI nào. Hệ thống gợi ý đối chiếu theo mã tham chiếu trong đề cương hoặc theo mô tả liên quan. Mã PI trùng giữa hai phiên bản cần kiểm tra lại nội dung và chương trình. Gợi ý chưa tham gia tính PI/PLO. Quản lý mở mục 5 của đề cương, chọn CLO và xác nhận mức I/R/M trước khi lưu ánh xạ.
- Học phần Trí tuệ nhân tạo `ARIN330585` có bốn PI ở Phụ lục II của CNTT và CNTT Việt – Nhật (trang PDF 41 của mỗi quyết định), hai PI ở KTDL (trang PDF 35). Trang PDF 25 của quyết định KTDL xác nhận chủ đề tìm kiếm và học củng cố. [Đề cương công khai 2014](https://fit.hcmute.edu.vn/Resources/Docs/SubDomain/fit/DecuongCT_THCS/6-DeCuong_TTNT_2014.pdf#page=2) đúng mã, có sáu CLO theo CDIO, dùng cấu trúc 3/0/6. Quyết định CTĐT 2026 dùng 2/1/6. Cần đề cương tương ứng hoặc ma trận CLO–PI được phê duyệt để lưu ánh xạ cho 2026. Với `LEBU202979`, bảng CLO tại trang PDF 2 để trống mô tả.

## Rà soát và nhập hàng loạt theo CTĐT

- Mở **Chương trình đào tạo → CTĐT cần xử lý → Ma trận học phần – PI**. Khối **Rà soát CLO, PI và câu hỏi** liệt kê toàn bộ học phần của CTĐT, kể cả môn chưa được giao PI và môn do đơn vị khác quản lý.
- **Tải bảng rà soát Excel** để xem học phần, CLO nguồn, CLO đã lưu và từng dòng PI. Cột câu hỏi đã gắn đếm câu còn sử dụng và có cả liên kết CLO lẫn mức Bloom.
- Cập nhật tab **CLO** hoặc **CLO_PI** theo đề cương hoặc ma trận được duyệt. Ghi số văn bản hoặc tên tài liệu và trang trong cột **Minh chứng đã duyệt**. Ở tab **CLO_PI**, cột **Mức CLO** nhận I, R hoặc M của liên kết này. Mức 1–6 hoặc I/R/M ghi trong Phụ lục II là dữ liệu cấp học phần và nằm ở tab đối chiếu.
- **Nhập CLO và ánh xạ PI** hiển thị kết quả theo dòng trước khi lưu. Nếu có một dòng lỗi, sửa tệp trước khi áp dụng. Cùng mã với mô tả hoặc mức đã lưu khác cần được xử lý tại học phần. Ghi lại nguồn để tra cứu ở đề cương và lần tải bảng rà soát tiếp theo.

## Kết quả đối chiếu từng dòng

- Có 205 dòng PI còn thiếu ánh xạ và có đề cương để kiểm tra. [Dữ liệu đối chiếu](../backend/app/data/clo_pi_review_2026.json) ghi 31 dòng có CLO phù hợp về nội dung, kèm đúng CTĐT, trích mục và trang PDF. Chẳng hạn, NSEC430880 G4.1 nêu cập nhật kỹ thuật mới và lựa chọn giải pháp an ninh mạng cho hệ thống thực, phù hợp nội dung PI3.1 của ATTT. Giao diện kiểm tra lại nội dung PI và đoạn CLO khi hiển thị kết quả đối chiếu.
- Kiểm tra cả mô tả và cách đánh giá dự kiến. LLCT120205 có PI1.1 ở bảng CLO, còn PI1.1 của CTĐT ATTT nói về xác định vấn đề tính toán. Hai mã trùng nhưng khác nội dung. Các đề cương dùng ELO hoặc CDIO cần bảng chuyển đổi đã duyệt nếu muốn sử dụng các mã đó để xác nhận ánh xạ. Mức I/R/M hoặc trình độ 1–6 trong Phụ lục II mô tả đóng góp của học phần. Ánh xạ đã đối chiếu nội dung vẫn chờ xác nhận mức đóng góp của từng CLO trước khi vào số liệu PI.
- 399 dòng còn lại thuộc 45 mã. Đã kiểm tra lối tra cứu theo mã trên thư viện. Cả 45 đường dẫn trực tiếp trả HTTP 404 trong lượt kiểm tra. Website Khoa có bản đúng mã của [ARIN330585](https://fit.hcmute.edu.vn/Resources/Docs/SubDomain/fit/DecuongCT_THCS/6-DeCuong_TTNT_2014.pdf#page=2), [DIPR430685](https://fit.hcmute.edu.vn/Resources/Docs/SubDomain/fit/DecuongCT_THCS/5-%20DCCT_XuLyAnh.pdf#page=1) và [NPRO430980](https://fit.hcmute.edu.vn/Resources/Docs/SubDomain/fit/11-Lap%20trinh%20mang.pdf#page=1). Trang học phần hiển thị chúng dưới dạng đề cương tham khảo, với ghi chú về phiên bản.


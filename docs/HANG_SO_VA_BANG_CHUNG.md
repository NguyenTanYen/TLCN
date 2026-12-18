# Hằng số, ngưỡng, công thức: nguồn gốc, nơi dùng, bằng chứng

Cách chạy lại: `PDF_DIR=<thư mục PDF> python tools/kiem_thu/do_hang_so/e1_tao_kho_du_lieu.py` rồi `e1_*.py`, `e2_*.py` … `e7_*.py`. Kết quả ghi vào `docs/kiem_thu/hang_so/*.json`. Test ghim: `pytest backend/tests/test_hang_so.py --noconftest` (không cần DB). Demo từng bước: `python tools/kiem_thu/demo_rag_tung_buoc.py <thư mục PDF>` (chạy từ thư mục `backend`).

Nhãn: **[Chuẩn]** lấy từ công thức/tài liệu đã công bố; **[Chọn]** nhóm tự chọn, có đo; **[Chọn – chưa đo]** nhóm chọn, chưa có dữ liệu để đo. Với [Chuẩn], cột "kiểm chứng" ghi rõ đã đối chiếu độc lập trong test hay mới chỉ dẫn nguồn (nguồn chưa được tra lại bản gốc trong môi trường làm việc).


## 1. Công thức chuẩn (phân tích kết quả)

| Mục | Giá trị | Nguồn | Dùng ở | Kiểm chứng |
|---|---|---|---|---|
| Độ khó p | số đúng / số làm | Lý thuyết trắc nghiệm cổ điển | `analysis.item_statistics` | Test so với tính độc lập (`test_p_va_di_khop…`) |
| Độ phân biệt DI | p(nhóm trên) − p(nhóm dưới) | Kelley (1939) | `analysis.item_statistics` | Test so với tính độc lập |
| Nhóm trên/dưới = 27% | `ceil(0,27·n)` | Kelley (1939) | `analysis.item_statistics` | Tối ưu số học cho phân phối chuẩn: cực đại hoá φ(z)/√f cho f≈0,27 (`test_kelley_27…`) |
| KR-20 | k/(k−1)·(1−Σpq/σ²) | Kuder–Richardson (1937) | `analysis.kr20` | Test khớp công thức tính tay; bằng Cronbach α với dữ liệu 0/1 |
| Cronbach α | k/(k−1)·(1−Σσᵢ²/σₜ²) | Cronbach (1951) | `analysis.cronbach_alpha` (đề tự luận/thủ công) | Cùng test |
| Phân loại câu: DI<0 loại; DI<0,2 xem lại; p>0,85 quá dễ; p<0,25 quá khó; DI≥0,3 tốt | các mức | Dải DI của Ebel (≥0,40 rất tốt, 0,30–0,39 tốt, 0,20–0,29 chấp nhận, <0,20 kém); p khuyến nghị 0,25–0,85 là quy ước phổ biến | `routers/analytics.classify` | Test biên từng ngưỡng. Dải DI, p: dẫn nguồn, chưa tra lại bản gốc |
| CLO đạt | điểm% ≥ ngưỡng CLO (mặc định 60), sai số 1e-9 | Theo đề cương môn (ngưỡng do giảng viên đặt) | `analysis.attempt_clo_scores`, `aggregate` | Test biên 60,0 / 60,1 |
| Cảnh báo mẫu nhỏ | <30 SV | Quy ước phổ biến cho thống kê phân nhóm | `routers/analytics.overview` | [Chọn – chưa đo] |

## 2. Truy hồi (RAG)

| Hằng số | Giá trị | Loại | Lý do / bằng chứng đo |
|---|---|---|---|
| BM25 K1, B | 1,2 / 0,75 | [Chuẩn] mặc định phổ biến; Stanford IR book nêu k1 trong khoảng 1,2–2 và b = 0,75 khi chưa tối ưu | Quét K1 0,6–2,0, B 0,3–1,0 trên 115 truy vấn tổng hợp (`e5_bm25_chunk.py`): Hit@3 đều 0,983, top-1 từ 0,913 đến 0,965. Mặc định (top-1 0,93) nằm trên cao nguyên phẳng; không khẳng định tối ưu |
| TITLE_WEIGHT | 2 | [Chọn] | TITLE_WEIGHT 1–4: Hit@3 0,95–0,98, không phân biệt được |
| SYN_WEIGHT | 0,8 | [Chọn – chưa đo] | Cần bộ truy vấn có từ đồng nghĩa |
| RRF_K | 60 | [Chuẩn] Cormack, Clarke, Büttcher (2009) | Giá trị trong bài gốc; chưa đo lại |
| Chunk TARGET/MAX/MIN | 400/800/80 | [Chọn] | Quét TARGET 200–800 và không chia: Hit@3 đều 0,983, top-1 0,904–0,93; chia nhỏ hơn thì số đoạn tăng (295 không chia → 333 → 352 → 407 mặc định → 473 → 647). Chênh nằm trong sai số, mức chọn nằm giữa, không phải cực đại |
| OCR DPI | 200 | [Chọn] | Trang có text layer, đối chiếu OCR với text layer (`e3_ocr.py`): recall 0,52 (100) / 0,80 (150) / 0,88 (200) / 0,91 (300); thời gian 1,23 / 1,67 / 1,99 / 2,75 giây/trang (đo trên Tesseract 5.4.0, mô hình `vie` bản fast, 10 trang; phụ thuộc máy; bản 5.3.4 cho số gần như trùng). 200 đạt 97% recall của 300 (0,884 / 0,914) với 72% thời gian |
| OCR MIN_CONF | 30 | [Chọn] | Tại 200 DPI: conf 0 → precision 0,934, recall 0,884; conf 30 → 0,952 / 0,877; conf 50 → 0,959 / 0,866; conf 70 → 0,971 / 0,847. 30 mất 0,7 điểm recall, tăng 1,8 điểm precision. Chỉ vài trang thử |
| Trùng lặp N=5, DUP_SHARE=0,9 | 5 / 0,9 | [Chọn] | Hai tài liệu khác nhau: chồng tối đa 5,4% (N=3), 1,5% (N=4), 0,4% (N=5), 0% (N=7). Bản sao sửa 2% từ vẫn chồng 92% (N=5), sửa 10% còn 60%. N=5 là giá trị nhỏ nhất có sai nhận ≤1%. Đồng nghĩa: chỉ bắt bản sao gần như nguyên văn |
| MIN_SHINGLES | 60 | [Chọn] | Mỗi slide thật có median 228 shingle, nhỏ nhất 176, không slide nào <60 |
| Hạn chế đã đo | – | – | Slide Hadoop tiếng Việt (`Slide_BigData`) chỉ đạt 0% vì dấu vân tay gồm thuật ngữ tiếng Anh ASCII; tài liệu tiếng Việt thuần ít thuật ngữ sẽ bị xếp "ngoài môn" (có nút "chấp nhận" cho giảng viên) |
| Ngưỡng cosine gợi ý 0,55 (`rag_min_similarity`) / lề 0,15 (`rag_page_margin`) / ngưỡng tìm kiếm 0,40 (`rag_search_similarity`) | – | [Chọn, đã đo bằng MiniLM] | Đo bằng `python -m app.services.rag.evaluate … --semantic 0.5,0.55,0.59 --validate` (log `4_rag.txt`). Bộ A: 30 câu / 72 cặp (câu, phương án sai); bộ B (môn Kho dữ liệu): 26 câu / 57 cặp. **Ngưỡng cosine** (cổng theo câu): bộ A 0,5 → Hit@1 0,79, gợi ý sai 33%; 0,55 → 0,67, 17%; 0,59 → 0,58, 17%. Bộ B: 0,5 → Hit@3 0,58, gợi ý sai 100%; 0,55 → 0,58, 71%; 0,59 → 0,53, 71%. Tăng ngưỡng giảm gợi ý sai nhưng mất kết quả đúng; 0,55 là điểm đầu tiên giảm gợi ý sai mà bộ B chưa mất Hit@3. Kiểm định chéo 5 phần (lưới 0,40–0,70, bước 0,01; mục tiêu = Hit@3 − tỷ lệ gợi ý sai; hoà thì chọn gần 0,55): ngưỡng tối ưu từng phần là [0,55; 0,63; 0,48; 0,63; 0,48] ở bộ A và [0,66; 0,68; 0,66; 0,68; 0,68] ở bộ B, **không ổn định và 0,55 nằm trong khoảng 0,48–0,68**. Khoảng tin cậy 95% của Hit@3 rộng (bộ A 0,46–0,83; bộ B 0,37–0,79) vì chỉ 26–30 câu. **Lề 0,15** (bỏ trang kém hơn trang tốt nhất quá 0,15): P@3 từ 0,40 lên 0,58 (bộ A) và 0,32 lên 0,45 (bộ B), Hit@3 bộ A giữ 0,67, bộ B 0,58 → 0,53. **Ngưỡng tìm kiếm 0,40** (dùng cho ô tìm học liệu, tách riêng với cổng gợi ý): **chưa có phép đo riêng**. Các dòng "bỏ trang cos < 0,4 / 0,45 / 0,5" trong log là biến thể lọc trang của gợi ý (bộ A Hit@3 0,67 / 0,62 / 0,62; bộ B 0,58 ở cả ba), không phải ngưỡng tìm kiếm nên không dùng làm bằng chứng cho 0,40. Kết luận: 0,55 và 0,15 là thoả hiệp hợp lý, **không phải điểm tối ưu được chứng minh**; 0,40 là quyết định thiết kế chưa đo; bộ B cho thấy ngưỡng tối ưu cao hơn (0,66–0,68) |
| ECHO_RATIO | 0,85 | [Chọn – chưa đo] | Ngưỡng lọc phần giải thích lặp lại đề |

## 3. Chấm phiếu (OMR)

| Hằng số | Giá trị | Bằng chứng |
|---|---|---|
| FILL_MIN, FILL_GAP | 0,30 / 0,18 | [Chọn, đã đo trên phiếu giả lập] Phiếu do hệ thống tự sinh, 40 câu, tô giả lập nhiều độ đậm; quét FILL_MIN 0,15–0,50 × FILL_GAP 0,08–0,25 (`e6_omr.py`), 0 ô sai trên phiếu trắng ở mọi tổ hợp. Tô đậm, bút chì vừa, bút chì nhạt và tô nửa ô: 100% ở mọi tổ hợp có FILL_MIN ≤ 0,30 và FILL_GAP ≤ 0,18. **Tại giá trị đang dùng (0,30 / 0,18), nét rất nhạt (xám 200) chỉ nhận đúng 12,5%.** Nét rất nhạt nhận đúng 97,5–100% khi FILL_GAP ≤ 0,12 và FILL_MIN ≤ 0,25. FILL_GAP là tham số nhạy hơn: 0,25 làm hỏng cả bút chì nhạt (50%) và tô nửa ô (20%). FILL_MIN ≥ 0,40 bỏ sót bút chì nhạt (0%). Chưa đổi vì chưa có ảnh chụp thật có vết bẩn, tẩy, ánh sáng để đo mặt ngược lại (hạ ngưỡng có thể nhận nhầm vết bẩn); giá trị hiện tại nghiêng về phía chặt, đổi lại bỏ sót nét rất nhạt |
| solidity>0,9, rect_fill>0,86, SOLID=0,45 | – | [Chọn – chưa đo] chỉ có kiểm thử chức năng (`test_paper.py`) |

## 4. Đề thi, thời gian, bảo mật

| Hằng số | Giá trị | Bằng chứng |
|---|---|---|
| Điểm chất lượng blueprint: DI<0 −3; DI<0,2 −1; DI≥0,3 +0,5; p>0,9 hoặc <0,2 −0,5; −0,3 mỗi lần đã dùng | – | [Chọn] bám các ngưỡng DI/p ở mục 1. Mô phỏng 300 đề trên ngân hàng thật với DI/p giả lập: đề 20/30/40 câu chứa 0 câu DI<0,2 so với 7,2/9,1/12,0 khi chọn ngẫu nhiên cùng ô ma trận; số câu đã dùng lại giảm 13,4→4,0 / 21,4→9,9 / 28,7→19,1. Các hệ số cụ thể (3, 1, 0,5, 0,3) chưa quét riêng |
| Gain phủ CLO 3 / 0,5 và nhiễu 0,4 | – | [Chọn – chưa quét]. Với đề 40 câu thuật toán phủ đủ CLO ở mọi lần chạy (ngẫu nhiên: thiếu TB 1,04 CLO). Với 20–30 câu thiếu CLO do ma trận/ngân hàng (ngân hàng chỉ 4 câu G1.3); hệ thống đã cảnh báo trong kết quả |
| timing: 6 giây/câu, 3 giây, 25%, 10 phút, 30% | – | [Chọn – chưa đo] chưa có dữ liệu thời gian làm bài thật; giảng viên chỉnh được qua tham số `th` của báo cáo |
| PBKDF2-SHA256 240.000 vòng | – | [Chuẩn] OWASP Password Storage Cheat Sheet (2023) khuyến nghị **600.000** vòng cho PBKDF2-HMAC-SHA256: giá trị hiện tại thấp hơn. Số vòng lưu trong chuỗi băm nên tăng `ITER` không làm hỏng mật khẩu cũ. Chưa đổi (giữ nguyên theo yêu cầu); ghi nhận là việc nên làm |
| JWT 8 giờ, ticket SSO 120 giây | – | [Chọn] thiết kế phiên làm việc một buổi / vé dùng một lần; không đo |
| seed = exam.id × 7919 | – | Chỉ cần xác định và khác nhau theo đề; 7919 là số nguyên tố |

## 5. Những điều chưa chứng minh được (nói thẳng với hội đồng)

- Ngưỡng cosine MiniLM 0,55 và lề 0,15 đã đo nhưng chỉ trên 26–30 câu, khoảng tin cậy rộng, ngưỡng tối ưu theo kiểm định chéo không ổn định (0,48–0,68): chỉ nói được là thoả hiệp hợp lý; ngưỡng tìm kiếm 0,40 chưa có phép đo riêng
- Ngưỡng OMR trên ảnh chụp thật (vết bẩn, nghiêng, ánh sáng): chỉ mới đo trên phiếu giả lập.
- Ngưỡng thời gian, ECHO_RATIO, các hệ số blueprint: chưa có dữ liệu thật để quét.
- Truy vấn tổng hợp BM25/chunk chỉ 115 câu, tạo từ chính tài liệu nên dễ hơn thực tế; chỉ dùng để chứng minh "không nhạy", không dùng để khoe độ chính xác.

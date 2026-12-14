# Vì sao có các ngưỡng này và vì sao chọn giá trị đó

Tài liệu này dùng để trả lời hội đồng. Mọi con số lấy từ các tệp kết quả trong `docs/kiem_thu/` (chạy lại bằng `scripts\CHAY_CHUNG_MINH.bat`) và được tổng hợp trong `HANG_SO_VA_BANG_CHUNG.md`.

## 1. Nguyên tắc chung

Hệ thống có ba loại hằng số, và mỗi loại được giải thích khác nhau:

1. **Có nguồn công bố.** BM25 k1 = 1,2 và b = 0,75 (Stanford IR book; k1 trong khoảng 1,2–2 khi chưa tối ưu), RRF k = 60 (Cormack, Clarke, Büttcher, SIGIR 2009: chọn trong thử nghiệm sơ bộ, gần tối ưu, không nhạy), shingle N = 5 (Henzinger 2006 ghi Fetterly et al. dùng 5, Broder et al. dùng 10). Chỉ trích những gì đã đọc; Spärck Jones et al. (2000) chưa mở trực tiếp.
2. **Chọn bằng thực nghiệm trên tài liệu của nhóm.** Tài liệu không nêu con số cho các ngưỡng lọc tài liệu theo từ khoá (MAX_DF, PAGE_HITS, OK_SHARE, OFF_SHARE, MIN_DOCS), cổng cosine và cổng từ khoá. Với nhóm này, cách làm là: (a) nêu ý nghĩa của ngưỡng; (b) quét một dải giá trị tròn quanh giá trị đang dùng; (c) so với một tiêu chí viết rõ; (d) kiểm lại bằng lấy mẫu con và bỏ lần lượt từng tài liệu hoặc kiểm định chéo; (e) ghi vùng chấp nhận được và hạn chế.
3. **Quyết định thiết kế, không đo.** Ghi rõ là do nhóm chọn (ví dụ DUP_SHARE = 0,9, thời hạn JWT).

Lý do các ngưỡng loại 2 ít rủi ro: các cổng chỉ **cảnh báo hoặc gợi ý**. Giảng viên có nút "Vẫn dùng", chấp nhận tay và duyệt gợi ý. Ngưỡng lệch chỉ làm tăng hoặc giảm số lần xác nhận, không làm sai điểm hay kết quả đo lường.

## 2. Cổng tài liệu đúng môn

Mỗi trang tài liệu được đếm số thuật ngữ đặc thù của môn nó chứa; tài liệu được xếp "ok", "thấp" hoặc "ngoài môn" theo tỷ lệ trang đủ thuật ngữ.

| Ngưỡng | Giá trị | Ý nghĩa | Vì sao giá trị này |
|---|---|---|---|
| MAX_DF | 0,15 | Bỏ thuật ngữ xuất hiện ở hơn 15% văn bản của môn (thuật ngữ chung cho cả môn thì không phân biệt chủ đề; nguyên tắc lọc theo tần suất tài liệu có tiền lệ: Yang & Pedersen 1997, nhưng không có con số) | Là giá trị lớn nhất chưa làm ngoài môn vượt 2,4% ở PAGE_HITS = 4; 10% cho kết quả gần như bằng. **Thừa nhận ảnh hưởng rất nhỏ**: từ 20% đến 100% kết quả y hệt nhau |
| PAGE_HITS | 4 | Một trang tính là "liên quan" khi chứa ít nhất 4 thuật ngữ đặc thù | Tiêu chí viết trước: tài liệu ngoài môn tiếng Việt xếp "ok" không quá 5% trang. 1 → 68,1%; 2 → 27,7%; 3 → 7,3%; **4 → 2,4%**; 4 là giá trị nhỏ nhất đạt tiêu chí. Với ngân hàng đủ G4 (249 câu) thì 3 → 10,6% (không đạt), 4 → 2,4% |
| OK_SHARE / OFF_SHARE | 0,5 / 0,3 | ≥ 50% trang liên quan: "ok"; 30–50%: "thấp"; dưới 30%: "ngoài môn" | Đúng môn từ 52% (ngân hàng 249 câu) đến 80% (213 câu), QĐ ngoài môn 2,1–2,4%: mọi ngưỡng trong khoảng giữa đều tách được; 0,5 / 0,3 nằm giữa. Dữ liệu không chỉ ra giá trị duy nhất |
| min length 5 ký tự | 5 | Thuật ngữ đặc thù phải có từ 5 ký tự | 4 ký tự → ngoài môn tới 63,8% (hỏng) |
| MIN_DOCS | 100 | Ngân hàng dưới 100 mục thì không kiểm tra (không cảnh báo sai) | Lấy mẫu con ngân hàng 249 mục, 60 lần mỗi cỡ, 8 tài liệu đúng môn gồm 2 bộ slide: 15 mục → 42,1% tài liệu đúng môn bị xếp "ngoài môn"; 30 → 27,3%; 60 → 9,6%; 80 → 3,8%; **100 → 0,8%**; 120 → 0,2%; ≥150 → 0. Tài liệu ngoài môn bị xếp "ok": 0% ở mọi cỡ. **100 là cỡ nhỏ nhất có tài liệu đúng môn bị xếp "ngoài môn" không quá 2%.** Đã đổi từ 60 lên 100 vì bộ đo mới có slide bài giảng, loại tài liệu cần ngân hàng lớn hơn giáo trình (với 60 mục, 9,6%). Còn lại 16,7% bị xếp "thấp" ở cỡ 100, chủ yếu là slide Chương 4 OLAP ở sát ngưỡng 50%, nên kết quả "thấp" chỉ là cảnh báo |

Kiểm lại độ ổn định (`e1_chon_nguong.py`): lấy mẫu ngân hàng 60/100/150/249 câu, mỗi cỡ 20 lần: ngoài môn tiếng Việt xấu nhất 7,3% với cấu hình hiện tại (PAGE_HITS = 3: 12,2%). Bỏ lần lượt từng tài liệu rồi chọn lại cấu hình trên phần còn lại, dự đoán đúng 10/10 tài liệu đúng môn và QĐ ngoài môn. Thử thêm điều kiện thuật ngữ phải có trong ít nhất 2–3 văn bản (min_df): kém ổn định khi ngân hàng nhỏ nên không dùng.

**Kiểm chứng trên tài liệu môn Kho dữ liệu (`tai_lieu_kho_du_lieu`, `nguon_tham_khao`, 249 câu gồm G4; bằng chứng `kiem_thu/hang_so_kho_du_lieu/e1_chon_nguong.json`).** Bộ đo gồm 8 tài liệu đúng môn (6 tệp pdf gồm ETL, 2 bộ slide pptx OLAP/MDX) và 8 văn bản tiếng Việt ngoài môn (4 QĐ ban hành CTĐT, 3 bản đối chiếu ngành, 1 bài báo đo lường mức đạt chuẩn đầu ra) và 10 bài báo tiếng Anh. Với cấu hình hiện tại (MAX_DF 0,15; PAGE_HITS 4):
- Phát hiện: bài báo tiếng Việt về đo lường chuẩn đầu ra bị chấm 91,7% (xếp "ok" sai). Nguyên nhân là dòng đầu trang lặp trên mọi trang ("Website … Email …") sinh ra các thuật ngữ `email`, `website`, `index` có trong ngân hàng câu hỏi, nên trang nào cũng đủ 3 thuật ngữ.
- Cách sửa: với tài liệu từ 8 trang trở lên, bỏ các thuật ngữ xuất hiện ở hơn 80% số trang của chính tài liệu đó trước khi đếm (`BOILER_SHARE = 0,8`, `BOILER_MIN_PAGES = 8`). Không đổi MAX_DF, PAGE_HITS, OK_SHARE, OFF_SHARE.
- Kết quả: bài báo trên giảm 91,7% → 41,7% (xếp "thấp", cảnh báo, không còn "ok"); 4 QĐ và 3 bản đối chiếu giữ nguyên 0–4,3%; 8 tài liệu đúng môn giữ nguyên, thấp nhất 52,0% (slide Chương 4 OLAP) và 70,9% (OLAP queries in SQL and MDX). Bài báo tiếng Anh giảm nhẹ (trung bình 74,4% → 70,3%) nhưng vẫn là hạn chế đã nêu.
- Lề hẹp, nói thẳng: đúng môn thấp nhất 52% so với ngưỡng 50%; ngoài môn tiếng Việt cao nhất 41,7% so với ngưỡng 50%. Bài giảng slide cần ngân hàng có câu OLAP/MDX (36 câu G4 đưa slide Chương 4 lên 52%; chỉ với 200 câu cũ thì 25–33%, bị xếp "thấp"/"ngoài môn"). PAGE_HITS = 3 cho đúng môn 67% nhưng ngoài môn tới 50%, nên không chọn.
- Kiểm lại bằng bỏ lần lượt từng tài liệu (cũng trong `e1_chon_nguong.json`): chọn lại cấu hình theo tiêu chí 5% trên phần còn lại cho dự đoán đúng 14/16 tài liệu (không tính bài báo tiếng Anh; chạy trên máy nhóm), thấp hơn 10/10 của bộ đo cũ; hai tài liệu sai là hai bộ slide OLAP (xếp "thấp" vì cấu hình chọn được quá chặt với slide). Cấu hình hiện tại không chọn theo tiêu chí này mà giữ lại vì lý do ở dòng dưới.
- Tiêu chí viết trước "ngoài môn tiếng Việt ≤ 5% trang" không còn đạt được cùng lúc với đúng môn ≥ 50% khi đưa slide và bài báo đo lường vào bộ đo (cấu hình đạt 5% là MAX_DF 0,10, PAGE_HITS 5, min_df 2 nhưng đúng môn thấp nhất chỉ 31%, sẽ cảnh báo sai cho slide). Nhóm chọn giữ cấu hình hiện tại vì cảnh báo sai trên tài liệu đúng môn gây hại hơn một cảnh báo "thấp" trên bài báo gần chủ đề; kết luận chỉ có giá trị trên bộ 16 tài liệu tiếng Việt và 10 bài báo tiếng Anh này; nhóm "cùng lĩnh vực" trong các bảng `adj_max` đang trống nên số 0,0 ở cột đó không có ý nghĩa.

**Hạn chế (nói thẳng):** 10 bài báo tiếng Anh về đo lường và đánh giá bị chấm 81–100% là đúng môn (7/10 bài từ 80%). Nguyên nhân là từ học thuật tiếng Anh phổ thông có tần suất thấp trong ngân hàng nên được tính là thuật ngữ đặc thù, và bài ngắn thì trang nào cũng đủ 4 thuật ngữ. Phương pháp dựa trên từ khoá không phân biệt được tài liệu cùng lĩnh vực; tập kiểm chứng nhỏ (8 tài liệu đúng môn, 2 ngoài môn tiếng Việt). Giảng viên vẫn là bước quyết định cuối.

## 3. Cổng cosine (MiniLM) cho gợi ý trang

Tham số của cổng gợi ý: ngưỡng cosine 0,55 (`rag_min_similarity`) và lề 0,15 (`rag_page_margin`, bỏ trang kém trang tốt nhất quá 0,15). Ô tìm học liệu dùng ngưỡng riêng 0,40 (`rag_search_similarity`). Đo ở `4_rag.txt`: bộ A (30 câu, 72 cặp câu–phương án sai) và bộ B môn Kho dữ liệu (26 câu, 57 cặp).

- **Ngưỡng cosine**, tăng dần 0,5 → 0,55 → 0,59: bộ A Hit@1 0,79 → 0,67 → 0,58, gợi ý sai 33% → 17% → 17%; bộ B Hit@3 0,58 → 0,58 → 0,53, gợi ý sai 100% → 71% → 71%. Tăng ngưỡng giảm gợi ý sai nhưng mất kết quả đúng. 0,55 là điểm đầu tiên giảm gợi ý sai mà bộ B chưa mất Hit@3.
- **Lề 0,15**: P@3 0,40 → 0,58 (bộ A), 0,32 → 0,45 (bộ B). Hit@3 bộ A giữ 0,67, bộ B 0,58 → 0,53.
- **Ngưỡng tìm kiếm 0,40**: chưa có phép đo riêng. Các dòng "bỏ trang cos < 0,4 / 0,45 / 0,5" trong log là biến thể lọc trang của gợi ý, không phải ngưỡng tìm kiếm, nên không dùng làm bằng chứng.
- **Kiểm định chéo 5 phần** (lưới 0,40–0,70; mục tiêu Hit@3 − tỷ lệ gợi ý sai): ngưỡng tối ưu từng phần [0,55; 0,63; 0,48; 0,63; 0,48] (bộ A), [0,66; 0,68; 0,66; 0,68; 0,68] (bộ B).

**Hạn chế (nói thẳng):** chỉ 26–30 câu nên khoảng tin cậy 95% rộng (Hit@3 bộ A 0,46–0,83; bộ B 0,37–0,79). Ngưỡng tối ưu không ổn định (0,48–0,68), bộ B nghiêng về 0,66–0,68. Kết luận đúng là 0,55 và 0,15 là thoả hiệp hợp lý trong vùng này, không phải điểm tối ưu được chứng minh; 0,40 là quyết định thiết kế chưa đo.

## 4. Cổng từ khoá dự phòng (khi không có MiniLM)

Đo ở `e8_goi_y_trang.json` (recall = trang đúng nằm trong gợi ý; gợi ý nhầm = gợi ý trang cho câu hỏi ngoài môn).

| Tham số | Giá trị | Số đo |
|---|---|---|
| MIN_TERMS | 2 | 1 → recall 0,965, gợi ý nhầm 32,4%; **2 → 0,965, 12,9%**; 3 → 0,957, 10,1%; 4 → 0,922, 8,6%. Từ 1 lên 2 gợi ý nhầm giảm 19,5 điểm mà recall không mất; từ 2 lên 3 chỉ giảm thêm 2,8 điểm và mất 0,8 điểm recall: 2 là điểm gập của đường cong |
| LEX_RATIO | 0,6 | 0,3 / 0,6 / 0,9: recall 0,965 / 0,965 / 0,957; số trang trả về 2,16 / 1,52 / 1,07; gợi ý nhầm như nhau. 0,6 bỏ bớt trang nhiễu mà không mất recall |
| PAGES | 3 | 1 / 3 / 5: recall 0,913 / 0,965 / 0,983; gợi ý nhầm 9,1% / 12,9% / 15,0% |
| DEPTH | 30 | 10 / 30 / 50: kết quả y hệt (không ảnh hưởng) |

Cổng này vẫn cho 12,9% gợi ý nhầm; giảng viên duyệt gợi ý là bước cuối.

## 5. Câu trả lời mẫu khi hội đồng hỏi

**"Em lấy cơ sở ở đâu mà chọn các mốc này?"**
Em chia thành ba nhóm. Hằng số của BM25, RRF và shingle lấy theo giá trị đã công bố (có trích dẫn). Các ngưỡng lọc tài liệu và cổng cosine thì tài liệu không nêu con số, nên em nêu ý nghĩa của ngưỡng, quét một dải giá trị, so với tiêu chí viết trước và kiểm lại bằng lấy mẫu con hoặc kiểm định chéo; kết quả ở `HANG_SO_VA_BANG_CHUNG.md`. Số còn lại là quyết định thiết kế, em ghi rõ là không đo.

**"Sao 0,15 mà không phải 0,1 hay 0,2?"**
Em đo cả ba: 0,10 và 0,15 cho cùng kết quả (ngoài môn cao nhất 2,4%), từ 0,20 trở lên là 4,9%. Em chọn 0,15 là giá trị lớn nhất chưa làm kết quả xấu đi, và thừa nhận tham số này ảnh hưởng rất ít.

**"Sao 4 thuật ngữ mỗi trang?"**
Tiêu chí em đặt trước là tài liệu ngoài môn tiếng Việt xếp "ok" không quá 5% số trang. Với 1, 2, 3 thuật ngữ thì lần lượt là 68,1%, 27,7%, 7,3% (không đạt); 4 thuật ngữ là 2,4% (đạt). 4 là giá trị nhỏ nhất đạt tiêu chí.

**"Hệ thống có phân biệt được mọi tài liệu ngoài môn không?"**
Không. Với tài liệu tiếng Việt khác chủ đề thì tách tốt (khoảng 2%). Với bài báo tiếng Anh cùng lĩnh vực giáo dục và đo lường thì không: 7/10 bài bị chấm đúng môn. Đó là giới hạn của phương pháp từ khoá; vì vậy giảng viên là bước quyết định cuối, và hướng mở rộng là so khớp ngữ nghĩa.

**"Ngưỡng cosine 0,55 có tối ưu không?"**
Không chứng minh được là tối ưu. Trên 26–30 câu, ngưỡng tối ưu theo kiểm định chéo dao động 0,48–0,68 và khoảng tin cậy rộng. 0,55 là thoả hiệp: giảm gợi ý sai so với 0,5 mà bộ môn Kho dữ liệu chưa mất Hit@3. Muốn kết luận chắc hơn cần bộ câu hỏi lớn hơn.

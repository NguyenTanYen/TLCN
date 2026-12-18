# Vì sao có các ngưỡng này và vì sao chọn giá trị đó

Tài liệu này dùng để trả lời hội đồng. Mọi con số lấy từ các tệp kết quả trong `docs/kiem_thu/` (chạy lại bằng `scripts\CHAY_CHUNG_MINH.bat`) và được tổng hợp trong `HANG_SO_VA_BANG_CHUNG.md`.

## 1. Nguyên tắc chung

Hệ thống có ba loại hằng số, và mỗi loại được giải thích khác nhau:

1. **Có nguồn công bố.** BM25 k1 = 1,2 và b = 0,75 (Stanford IR book; k1 trong khoảng 1,2–2 khi chưa tối ưu), RRF k = 60 (Cormack, Clarke, Büttcher, SIGIR 2009: chọn trong thử nghiệm sơ bộ, gần tối ưu, không nhạy), shingle N = 5 (Henzinger 2006 ghi Fetterly et al. dùng 5, Broder et al. dùng 10). Chỉ trích những gì đã đọc; Spärck Jones et al. (2000) chưa mở trực tiếp.
3. **Quyết định thiết kế, không đo.** Ghi rõ là do nhóm chọn (ví dụ DUP_SHARE = 0,9, thời hạn JWT).

Lý do các ngưỡng loại 2 ít rủi ro: các cổng chỉ **cảnh báo hoặc gợi ý**. Giảng viên có nút "Vẫn dùng", chấp nhận tay và duyệt gợi ý. Ngưỡng lệch chỉ làm tăng hoặc giảm số lần xác nhận, không làm sai điểm hay kết quả đo lường.

## 2. Kiểm tra tệp học liệu

Hệ thống nhận tệp từ Moodle hoặc đăng tệp lên Moodle. Luồng này kiểm tra quyền trên lớp, định dạng, dung lượng và phát hiện nội dung trùng. Ngưỡng cosine dùng cho trang gợi ý sau khi nạp tệp.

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

**"Ngưỡng cosine 0,55 có tối ưu không?"**
Không chứng minh được là tối ưu. Trên 26–30 câu, ngưỡng tối ưu theo kiểm định chéo dao động 0,48–0,68 và khoảng tin cậy rộng. 0,55 là thoả hiệp: giảm gợi ý sai so với 0,5 mà bộ môn Kho dữ liệu chưa mất Hit@3. Muốn kết luận chắc hơn cần bộ câu hỏi lớn hơn.

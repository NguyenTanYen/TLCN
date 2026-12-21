# Đo lại hằng số và ngưỡng

Chạy từ thư mục gốc repo, cần `pymupdf`, `numpy`, `opencv-python`, `pandas`, `tesseract` (có gói `vie`) và các thư viện của backend.

```
python tools/kiem_thu/do_hang_so/chay_tat_ca.py <thư mục chứa PDF>
cd backend && python -m pytest tests/test_hang_so.py --noconftest
```

Script tìm PDF theo một đoạn tên tệp, nên giữ nguyên các tên sau (tệp thiếu sẽ bị bỏ qua và in cảnh báo):

| Nhóm | Đoạn tên tệp |
|---|---|
| Đúng môn | `C2.pdf`, `Chuong_2_-_DWH`, `Kimball-Dimensional`, `Becker`, `Rainardi`, `Data_Warehousing_Fundamentals`, `Expert_Cube`, `Deciphering` |
| Cùng lĩnh vực | `Carlo_Vercellis`, `Database-System-Concepts`, `Slide_BigData` |
| Ngoài môn | `CTDT_CNTT`, `CTDT_KTDL`, `QDCTDT-CapNhat-KeToan`, `studocu`, `SLIDE_-_TLCN`, `Phieu_tra_loi_Python` |

| Script | Kiểm chứng gì | Kết quả |
|---|---|---|
| `e1_tao_kho_du_lieu.py` | dựng dữ liệu trung gian từ 200 câu hỏi + CLO + các PDF | (tệp tạm) |
| `e1_tham_so_tai_lieu_dung_mon.py` | PAGE_HITS, độ dài thuật ngữ, GENERIC, OK/OFF_SHARE | `e1_tai_lieu_dung_mon.json` |
| `e1_max_df.py` | MAX_DF 2%–100% ở 60/100/213 văn bản | `e1_max_df.json` |
| `e1_min_docs.py` | MIN_DOCS (lấy mẫu con ngân hàng câu hỏi) | `e1_min_docs.json` |
| `e2_trung_lap.py` | N-shingle, DUP_SHARE, MIN_SHINGLES | `e2_trung_lap.json` |
| `e3_ocr.py` | DPI và MIN_CONF của OCR | `e3_ocr.json` |
| `e5_bm25_chunk.py` | K1, B, TITLE_WEIGHT, TARGET/MAX/MIN | `e5_bm25_chunk.json` |
| `e6_omr.py` | FILL_MIN, FILL_GAP (phiếu giả lập) | `e6_omr.json` |
| `e7_blueprint.py` | điểm chất lượng blueprint (DI/p giả lập) | `e7_blueprint.json` |
| `e8_goi_y_trang.py` | MIN_TERMS, LEX_RATIO, DEPTH, PAGES của cổng từ khoá | `e8_goi_y_trang.json` |

Đo ngưỡng cosine MiniLM cần mô hình phù hợp. Đo OMR trên ảnh chụp thật cần bộ ảnh kiểm thử tương ứng. Nhật ký và tệp kết quả sinh ra được lưu ngoài Git.

## Chạy nhanh trên tài liệu môn Kho dữ liệu

Cần ba thư mục cùng cấp với thư mục `HeThong`: `tai_lieu_kho_du_lieu` (pdf và pptx của môn), `nguon_tham_khao` (tài liệu ngoài môn) và `CTĐT` (các QĐ ban hành CTĐT).

```
python tools/kiem_thu/do_hang_so/chay_kho_du_lieu.py
```

Script tự cài `python-pptx` nếu thiếu, đo trên 249 câu hỏi (200 câu gốc và câu G4), in tóm tắt, ghi kết quả vào `docs/kiem_thu/hang_so_kho_du_lieu/e1_chon_nguong.json` rồi chạy `tests/test_rag_relevance.py` và `tests/test_hang_so.py` để kiểm tra bằng chứng. Cột `truoc_sau_loc_tieu_de` trong tệp kết quả cho thấy tỷ lệ trang liên quan của từng tài liệu trước và sau khi bỏ thuật ngữ lặp ở đầu trang.

Đo lại toàn bộ hằng số (cổng tài liệu đúng môn, trùng lặp, OCR, BM25, OMR, blueprint, gợi ý trang) trên cùng bộ tài liệu, kết quả ghi vào `docs/kiem_thu/hang_so_kiem_lai/`, có thể mất 10 đến 30 phút:

```
python tools/kiem_thu/do_hang_so/chay_kho_du_lieu.py --tat-ca
```

Cần thêm `tesseract` (gói `vie`) cho bước OCR; bước nào thiếu thư viện thì bị bỏ qua và báo lỗi, các bước còn lại vẫn chạy.

# Paper — báo cáo tiểu luận và bản thảo bài báo

Thư mục này là **cửa nộp**: nó chỉ rõ đâu là một phiên bản chính thức duy nhất, để tránh tình
trạng "hai phiên bản mâu thuẫn" mà giảng viên đã nêu.

## Phiên bản chính thức (dùng để chấm và để nộp)

| Sản phẩm | Vị trí | Trạng thái |
|---|---|---|
| **PDF báo cáo tiểu luận (nộp chấm)** | [`TieuLuan_ReStep_KHMT01_IT5440.pdf`](TieuLuan_ReStep_KHMT01_IT5440.pdf) | **20/12/2026**, 71 trang; dựng từ `../tieuluan_src/tieuluan.html` bằng Chrome headless (máy dựng không có WeasyPrint). Mục 5.8.8 có kết quả đo KB11. Dựng lại bằng `../tieuluan_src/build_pdf.sh` nếu có WeasyPrint; số trang có thể khác |
| **PDF bài báo (khuôn arXiv cs.SE, tiếng Anh)** | [`BaiBao_ReStep_arXiv.pdf`](BaiBao_ReStep_arXiv.pdf) | **20/12/2026**, 26 trang; nguồn TeX ở `../reports/bai_bao_3_noi_2026-12-09/arxiv/` (dựng bằng `dong_bo.sh arxiv`). Mục "Other models" có kết quả đo KB11 |
| Bài báo / tiểu luận bản cuối (tiếng Việt, markdown) | [`../final/PAPER_ReStep_final.md`](../final/PAPER_ReStep_final.md) | **Chuẩn.** 25/11/2026, đã hợp nhất; mọi số từ script |
| Bản thảo tiếng Anh (LaTeX, cho arXiv/hội nghị) | [`en/`](en/) | Bản thảo đang hoàn thiện |
| Tóm tắt kết quả (mọi bảng từ dữ liệu) | [`../final/SUMMARY.md`](../final/SUMMARY.md) | Sinh bằng `summarize.py` |
| Đăng ký trước | [`../final/PREREGISTRATION.md`](../final/PREREGISTRATION.md) | Chốt 15/11, có sha256 |
| Đối chiếu phương pháp ↔ mã | [`../final/DAC_TA_THEO_CODE.md`](../final/DAC_TA_THEO_CODE.md) | |
| Đọc tay (mẫu + giao thức κ) | [`../final/MANUAL_REVIEW.md`](../final/MANUAL_REVIEW.md) | Đã chấm 2 người; 2 ca bất đồng đã phân xử (14/12) |
| Đọc tay bổ sung 4 ca disagree_ok | [`../final/MANUAL_REVIEW_DISAGREE_OK_BO_SUNG.md`](../final/MANUAL_REVIEW_DISAGREE_OK_BO_SUNG.md) | Đã đọc đủ 14/14; 2 ca javaparser chỉ người 1 chấm |
| Kết quả đọc tay (κ = 0,87) | [`../final/MANUAL_REVIEW_SCORE.md`](../final/MANUAL_REVIEW_SCORE.md) | Sinh bằng `experiments/manual_review_tool.py score` |
| Tính sẵn có của dữ liệu | [`../final/DATA_AVAILABILITY.md`](../final/DATA_AVAILABILITY.md) | |
| Phân công báo cáo | [`PHAN_CONG_BAO_CAO.md`](PHAN_CONG_BAO_CAO.md) | |

**Tiêu đề bản cuối:** *Quyết định hay thực thi? Thí nghiệm hoán đổi có đối chứng và kiểm toán
oracle cho refactoring bằng LLM trên SWE-Refactor.*

## Các tệp đã bị thay thế (đã xóa khỏi repo — KHÔNG nộp)

- `PAPER_ReStep_final.md` (bản gốc ở thư mục gốc), `PAPER_ReStep_v4_draft.md` và
  `TieuLuan_ReStep_IT5440.pdf` (bản 16/11) **đã bị xóa** khỏi thư mục gốc vì lỗi thời so với bản cuối 25/11
  (khác số AS, xếp hạng AS của ReStep, BoN, tỷ lệ P1). Muốn xem lại: `git show 4dcea3b:<tên file>`.
  Chỉ dùng bản trong `final/`. Các slide tiến độ cũ trong `Presentation/` cũng dùng số cũ.
- Nội dung tiểu luận nằm trong `../tieuluan_src/phan/`, mỗi phần một tệp, phân công ở [`PHAN_CONG_REVIEW_TIEU_LUAN.md`](PHAN_CONG_REVIEW_TIEU_LUAN.md).
- Bản tiểu luận PDF chính thức được **dựng lại** từ `../tieuluan_src/tieuluan.html`, tệp ghép từ các phần (WeasyPrint)
  sau khi cập nhật số 25/11 và điền trang bìa; xem phần dưới.

## Việc còn phải làm trước khi nộp

- [x] Bìa: giảng viên, nhóm KHMT01, 7 thành viên + MSHV (09/12).
- [x] Dựng PDF báo cáo và PDF bài báo arXiv (09/12); bản arXiv không còn ô [SẼ VIẾT SAU].
- [x] Phân xử 2 ca đọc tay bất đồng (14/12, theo nhãn Nguyên); đã sửa bài và dựng lại PDF arXiv/ICSME/JSS.
- [ ] Cả nhóm đọc lại Phụ lục C (phân công, đóng góp) trong báo cáo và mục khai báo dùng AI của bài báo.
- [x] Khôi phục các lượt độ vững (extract_v5, fair_noRM_*, fmt_*, pilot_extended), gộp 14/12.
- [x] KB11 đã có kết quả đo trên 200 bài Move với GPT-4o, Llama 3.3 70B và Sonnet 5.5; đưa vào tiểu luận 5.8.8, bài báo 9.12 và các bản tiếng Anh (20/12).
- [x] Dựng lại PDF arXiv, ICSME, JSS và `en/main.pdf` với KB11 đo được (20/12).
- [x] Dựng lại `TieuLuan_ReStep_KHMT01_IT5440.pdf` (20/12).
- [ ] Nhóm trưởng xem lại ngày ký trên lời cam kết (đang ghi 09/12/2026).
- [ ] Tạo DOI Zenodo (sau khi dựng lại PDF).
- [ ] Trước khi nộp ICSME/JSS: link ẩn danh (ICSME), CRediT và tài trợ (JSS) — còn ô [SẼ VIẾT SAU].

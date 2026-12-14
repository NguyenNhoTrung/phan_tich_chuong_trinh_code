# Paper — báo cáo tiểu luận và bản thảo bài báo

Thư mục này là **cửa nộp**: nó chỉ rõ đâu là một phiên bản chính thức duy nhất, để tránh tình
trạng "hai phiên bản mâu thuẫn" mà giảng viên đã nêu.

## Phiên bản chính thức (dùng để chấm và để nộp)

| Sản phẩm | Vị trí | Trạng thái |
|---|---|---|
| **PDF báo cáo tiểu luận (nộp chấm)** | [`TieuLuan_ReStep_KHMT01_IT5440.pdf`](TieuLuan_ReStep_KHMT01_IT5440.pdf) | **09/12/2026**, 66 trang; dựng từ `../tieuluan_src/tieuluan.html` bằng `../tieuluan_src/build_pdf.sh`. ⚠ **Lỗi thời từ 14/12:** mục 5.8.8 trong PDF còn trình bày KB11 như kết quả đã chạy; nguồn HTML đã sửa thành dự phóng, phải dựng lại PDF |
| **PDF bài báo (khuôn arXiv cs.SE, tiếng Anh)** | [`BaiBao_ReStep_arXiv.pdf`](BaiBao_ReStep_arXiv.pdf) | **09/12/2026**, 24 trang; nguồn TeX ở `../reports/bai_bao_3_noi_2026-12-09/arxiv/` (dựng bằng `dong_bo.sh arxiv`). ⚠ **Lỗi thời từ 14/12:** mục "Other models" trong PDF còn bảng KB11 như kết quả; nguồn TeX đã sửa thành "chưa chạy", phải dựng lại PDF |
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
- Bản tiểu luận PDF chính thức sẽ được **dựng lại** từ `../tieuluan_src/tieuluan.html` (WeasyPrint)
  sau khi cập nhật số 25/11 và điền trang bìa; xem phần dưới.

## Việc còn phải làm trước khi nộp

- [x] Bìa: giảng viên, nhóm KHMT01, 7 thành viên + MSHV (09/12).
- [x] Dựng PDF báo cáo và PDF bài báo arXiv (09/12); bản arXiv không còn ô [SẼ VIẾT SAU].
- [x] Phân xử 2 ca đọc tay bất đồng (14/12, theo nhãn Nguyên); đã sửa bài và dựng lại PDF arXiv/ICSME/JSS.
- [ ] Dựng lại PDF tiểu luận sau khi sửa mục 5.5.3 (cần WeasyPrint: `tieuluan_src/build_pdf.sh`).
- [ ] Cả nhóm đọc lại Phụ lục D (phân công, đóng góp) trong báo cáo và mục khai báo dùng AI của bài báo.
- [x] Khôi phục các lượt độ vững (extract_v5, fair_noRM_*, fmt_*, pilot_extended), gộp 14/12.
- [x] KB11 (3 model) **chưa từng chạy**: đã sửa tiểu luận 5.8.8, bài báo 9.12 và ba bản thảo tiếng Anh thành dự phóng / chưa chạy (14/12); `kb7_results.json` đổi lại thành `kb7_projection.json`.
- [ ] **Dựng lại 3 PDF** (`TieuLuan_ReStep_KHMT01_IT5440.pdf`, `BaiBao_ReStep_arXiv.pdf`, `en/main.pdf`): bản 09/12 còn KB11 như kết quả thật. Máy dựng cần WeasyPrint + pango (tiểu luận) và XeLaTeX/pdfLaTeX (bài báo).
- [ ] **Báo giảng viên** nếu PDF 09/12 đã nộp: mục KB11 trong bản đó là dự phóng, không phải kết quả chạy.
- [ ] Tạo DOI Zenodo (sau khi dựng lại PDF).
- [ ] Trước khi nộp ICSME/JSS: link ẩn danh (ICSME), CRediT và tài trợ (JSS) — còn ô [SẼ VIẾT SAU].

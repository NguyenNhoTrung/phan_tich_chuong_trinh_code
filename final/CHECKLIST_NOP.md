# Checklist nộp — trạng thái so với nhận xét của giảng viên

Cập nhật: phiên làm việc 08/12/2026. Ký hiệu: ✅ xong · ◻ cần nhóm · ⚠ còn phải làm (đã chuẩn bị đường đi).

## A. Mười mục trong checklist của giảng viên (Phần II)

| # | Mục | Trạng thái |
|---|---|---|
| 1 | Một phiên bản duy nhất; cùng bộ số (49,2%; AS 20–39%; BoN; guava) | ⚠ Bản `final/` (markdown) đã chuẩn và nhất quán. `tieuluan.html` đã sửa **bìa + tiêu đề + thuật ngữ**; **phần thân còn số cũ** cần hợp nhất (xem mục C). |
| 2 | Bìa có tên nhóm, thành viên, MSHV, giảng viên | ✅ Nhóm KHMT01 + 7 thành viên + ô MSHV; ◻ nhóm điền **MSHV** và **họ tên giảng viên** |
| 3 | Mọi số sinh từ script; hết chênh +14,7/+14,6 | ✅ trong `final/` (summarize.py, cluster_bootstrap.py); ⚠ `tieuluan.html` (mục C) |
| 4 | CI theo cụm dự án (GLMM/bootstrap) cạnh McNemar | ✅ **Đã làm và kiểm chứng.** `cluster_bootstrap.py` → `reports/CLUSTER_BOOTSTRAP.md`; đưa vào paper §8.3, §9.8 (Bảng 11b), §11.4, §12 |
| 5 | "Nhân quả" → "hiệu can thiệp"; Δexec = C − Acand | ✅ Tiêu đề đã bỏ "nhân quả"; `final/` dùng Δexec = C − Acand (+23,3); `tieuluan.html` đã softening thuật ngữ |
| 6 | ≥ 2 model, có lặp lại | ⚠ **Đạt một phần (20/12).** KB11 đã chạy với GPT-4o và Llama 3.3 70B trên 200 bài Move, nhánh Acand và C (`reports/KB11_models.md`). Mỗi model một lượt, chưa có lặp lại |
| 7 | Đọc tay có κ cho lời giải "thành công nhưng khác developer" | ✅ Tươi + Nguyên chấm độc lập 47 ca: đồng thuận 43/47 (91,5%), **κ = 0,87** (CI 0,72–0,97); `MANUAL_REVIEW_SCORE.md`; đưa vào paper §9.3 (Bảng 5b), §11.3, §12, tóm tắt, kết luận; `tieuluan.html` §5.5.3; `Paper/en/main.tex`. ✅ phân xử 2 ca bất đồng (14/12, lấy nhãn của Nguyên; disagree_ok sau phân xử 3/10 HỢP_LÝ, κ không đổi vì tính trên nhãn độc lập); ✅ đọc nốt 4/14 ca disagree_ok (14/12): 2 ca trùng tầng C_win đã có nhãn hai người (cùng KHÔNG_HỢP_LÝ), 2 ca javaparser Tươi chấm KHÔNG_HỢP_LÝ; đủ tầng 3/14 HỢP_LÝ, xem `MANUAL_REVIEW_DISAGREE_OK_BO_SUNG.md`; ◻ (không bắt buộc) Nguyên chấm 2 ca javaparser; ◻ dựng lại PDF tiểu luận (cần WeasyPrint) |
| 8 | Đủ dữ liệu các lượt chạy; DOI Zenodo; xóa đường dẫn tuyệt đối | ✅ **Đường dẫn máy chạy đã xóa** (đợt đầu 20 tệp, đợt 20/12 thêm 53 tệp); ✅ lượt độ vững đã khôi phục; ✅ dữ liệu KB11 có trong repo (20/12); ◻ tạo DOI |
| 9 | Quy trình tìm tài liệu, bảng từ khóa, sơ đồ lọc; bổ sung 2026 | ✅ `Reference/README.md` (từ khóa, chuỗi truy vấn, PRISMA); ✅ 7 công trình 2026 thầy gợi ý đã xác minh trên arXiv và trích dẫn (bài báo [55]–[61], tiểu luận [60]–[66]), bổ sung đủ tác giả cho các mục thiếu (14/12, Dũng); N1–N5 ghi "không ghi nhận" (nhóm không lưu nhật ký, đã nêu là giới hạn ở mục 2.1); PDF CC BY của 32 tài liệu ở `Reference/pdf/` |
| 10 | Liên hệ tác giả SWE-Refactor; giọng xây dựng | ◻ Việc ngoài (nhóm gửi email cho tác giả) |
| + | Khai báo công cụ AI; giảng viên đồng ý đứng tên | ✅ có khai báo AI trong lời cam kết; ◻ xác nhận giảng viên |

## B. Việc đã hoàn thành trong phiên này (kết quả thật, tái lập được)

- **Khoảng tin cậy theo cụm dự án** cho mọi so sánh chính — chạy trên dữ liệu từng-instance
  thật (`runs/full_original`, `full_extended`, `gate1_DZ_*`); khớp số giảng viên tính lại.
  Kết luận quan trọng: *"ReStep hơn Best-of-N trên toàn tập" không còn đứng* khi tính theo cụm
  (CI [−7,2; +27,7]).
- Hợp nhất kết luận này vào bài báo bản cuối (§8.3, §9.8 Bảng 11b, §11.4, §12).
- Xóa đường dẫn máy chạy (thư mục gốc repo và thư mục home) khỏi các tệp văn bản. Đợt 20/12 sửa 53 tệp; trong JSONL chỉ các trường thông báo lỗi `message` và `msg` thay đổi. Lịch sử git vẫn còn đường dẫn cũ.
- Dựng cấu trúc kho theo thông báo: `Reference/`, `Code/`, `Paper/` (có `Paper/en/` bản tiếng Anh LaTeX), `Presentation/`.
- `final/DATA_AVAILABILITY.md`: kê khai minh bạch lượt chạy nào trong repo, lượt nào còn ngoài.
- `tieuluan.html`: điền bìa (nhóm + 7 thành viên + ô MSHV), đổi tiêu đề sang tên bản cuối, softening "nhân quả".
- Bản thảo tiếng Anh `Paper/en/main.tex` + `refs.bib` (54 tài liệu) cho arXiv/hội nghị.

## C. Việc còn phải làm cho `tieuluan.html` (hợp nhất số về bản cuối 25/11)

> Khuyến nghị: vì `final/PAPER_ReStep_final.md` đã là nội dung đúng và nhất quán, cách an toàn
> nhất là **dựng lại phần thân `tieuluan.html` từ bản cuối** (hoặc nhờ Claude làm một lượt riêng
> khi có WeasyPrint để xem trước), thay vì sửa lẻ từng số. Danh sách số cần đổi:

| Vị trí (ngữ cảnh) | Số cũ | Số bản cuối |
|---|---|---|
| Tỷ lệ lời giải developer qua cổng (P1), nhiều nơi | 47,3% (44/93, mẫu 100) | **49,2% (535/1.088, đủ 1.099), Wilson 46,2–52,1%** |
| Δexec trên Move (abstract, 5.3, kết luận) | +36,8 (C − A) | **+23,3 (C − Acand)**; kèm câu: phần lớn A→C là grounding + giao ước, không phải thực thi |
| "LLM thất bại 95,6% ở thực thi" | — | Diễn đạt lại: engine giúp +23,3 khi cùng thông tin; không nói "thất bại gần như hoàn toàn ở thực thi" |
| Abstract: ReStep hơn simple / CFL | +14,7 / +11,0 | **+14,6 / +10,9** |
| guava: nguồn lợi thế ReStep | 170/276 | **151/169 bài C thắng A là guava** (và thêm: ngoài guava BoN hơn ReStep) |
| RQ4 Aligned Success | (bản cũ ~9–11%) | **20–39% số thành công; ReStep thấp nhất 54/276 = 19,6%** |
| Bổ sung CI theo cụm (Bảng 11b) | chưa có | thêm bảng như §9.8 bản cuối |
| Danh mục tài liệu | ~10 | **54** (đồng bộ với `final/`); việc này kéo theo đánh lại số trích dẫn [n] → nên dựng lại từ bản cuối |
| Dựng PDF | — | chạy WeasyPrint trên `tieuluan.html` đã cập nhật (máy nhóm có môi trường) |

## D. Việc chỉ nhóm làm được

- Điền **MSHV** của 7 thành viên và **họ tên giảng viên** (bìa + `Paper/en/main.tex`).
- ~~Khôi phục các thư mục `runs/` còn ngoài repo~~: fair_noRM, fmt, extract_v5, pilot_extended đã khôi phục (14/12). KB11 đã chạy trên 200 bài Move (`DATA_AVAILABILITY.md` mục 2).
- ~~Phân xử 2 ca bất đồng của **đọc tay**~~: đã xong 14/12, lấy nhãn của Nguyên (`MANUAL_REVIEW_SCORE.md`, mục 5).
- Tạo **DOI Zenodo**; **liên hệ tác giả** SWE-Refactor.
- Tạo repo/chia sẻ cho giảng viên và **gửi email** (nhóm trưởng), **push** mã lên GitHub.

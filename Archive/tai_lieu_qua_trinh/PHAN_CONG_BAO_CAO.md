# Phân công hoàn thiện báo cáo tiểu luận (sau nhận xét của thầy, 08/12/2026)

Nguồn: bản đánh giá của thầy (`DanhGia_NhomKHMT01_ReStep.docx`, điểm hiện tại ≈ 7,9) và thông báo lần 2 (IT5440 kỳ 2026.1).

Phân công review và sửa tiểu luận theo từng tệp: [`PHAN_CONG_REVIEW_TIEU_LUAN.md`](PHAN_CONG_REVIEW_TIEU_LUAN.md).

## Mốc thời gian

| Khi nào | Việc |
|---|---|
| Thứ 4, 09/12 | Trình bày slide tiến độ lần 4 (`Presentation/ReStep_Bao_cao_tien_do_lan_4.pptx`) |
| 17h00, 09/12 | Nếu thầy chưa gửi format báo cáo: dùng cấu trúc hiện tại (`final/PAPER_ReStep_final.md`), mỗi người làm phần của mình theo bảng dưới |
| Sau khi có format | Chuyển nội dung sang format của thầy; Trung hợp nhất, rà số, xuất PDF vào `Paper/`, push |

Quy ước: mỗi người tự commit phần mình (để thầy thấy đóng góp cá nhân); mọi con số phải lấy từ `final/SUMMARY.md` hoặc script trong `restep_work/`, không gõ tay. AI được dùng để hỗ trợ viết, nhưng người phụ trách phải tự đọc lại, kiểm số và viết lại bằng lời của mình; bài đã có mục khai báo sử dụng AI.

## Phân công theo phần

| Người | Phần báo cáo | Việc cụ thể theo nhận xét của thầy |
|---|---|---|
| Nguyễn Nho Trung | Bìa, Tóm tắt, Mục 1 (giới thiệu, RQ, đóng góp, triết lý), Mục 13, hợp nhất | Điền bìa (nhóm, MSHV, giảng viên); bỏ bản PDF cũ, chỉ giữ một phiên bản; mở rộng mục triết lý (gọi tên lập trường); viết lại đóng góp theo bản cuối; thay "nhân quả" bằng "hiệu can thiệp có đối chứng" |
| Nguyễn Nho Dũng | Mục 2, Mục 3 (công trình liên quan), danh mục tài liệu, thư mục `Reference/` | Bảng từ khóa và chuỗi truy vấn, sơ đồ lọc kiểu PRISMA có số thật; đọc thêm các bài 2026 thầy gợi ý; bổ sung tác giả cho tài liệu còn thiếu; đưa PDF tài liệu vào `Reference/` |
| Lê Đình Quân | Mục 4 (kiểm toán oracle), Mục 10 (thảo luận, khuyến nghị) | Tách RQ1 thành tái lập và tính hợp lệ oracle; soạn email gửi tác giả SWE-Refactor hỏi lệnh build thực tế; rà giọng văn mang tính xây dựng |
| Dương Tiến Đạt | Mục 5–8 (thiết kế hoán đổi, ReStep, Aligned Success, thiết lập) | Δexec = C − Acand (không phải C − A); một script sinh mọi bảng từ `results.jsonl` |
| Nguyễn Thu Tươi | Mục 9.3–9.4 (Aligned Success, nới giao ước) | Đọc tay `final/MANUAL_REVIEW.md` cùng Nguyên (2 người, tính κ) |
| Nguyễn Phúc Nguyên | Mục 9.1–9.2, 9.5–9.11 (kết quả chính) | Kiểm số kết quả khớp `final/SUMMARY.md`; cùng Tươi đọc tay |
| Phạm Duy Khánh | Mục 9.12 (KB11, 3 model), Mục 11–12 (đe dọa, hướng phát triển) | Mục 9.12 đã có kết quả đo KB11 (20/12); sửa slide 27–28 lần 3 cho thống nhất |

## Checklist của thầy (trước khi nộp)

- [ ] Một phiên bản duy nhất; PDF, bài báo, slide dùng cùng bộ số (49,2%; AS 20–39%; BoN; guava)
- [ ] Bìa có tên nhóm, thành viên, MSHV, giảng viên
- [ ] Mọi số trong bài sinh từ script; không còn chênh +14,7/+14,6 hay +11,0/+10,9
- [ ] CI theo cụm dự án cạnh McNemar cho các so sánh chính
- [ ] "Nhân quả" thay bằng "hiệu can thiệp"; Δexec = C − Acand
- [x] Ít nhất 2 model (mục 9.12, KB11): đã đo 3 model khác trên 200 bài Move, nhánh Acand và C
- [x] Đọc tay có κ cho lời giải "thành công nhưng khác developer" (κ = 0,87, mục 9.3)
- [ ] Đủ dữ liệu các lượt chạy được dẫn; xóa đường dẫn tuyệt đối trong log
- [ ] Quy trình tìm tài liệu, bảng từ khóa, sơ đồ lọc; bổ sung công trình 2026
- [ ] Đã liên hệ tác giả SWE-Refactor
- [x] Khai báo công cụ AI

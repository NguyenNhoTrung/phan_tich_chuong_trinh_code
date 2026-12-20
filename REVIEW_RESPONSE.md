# Giải trình góp ý của giảng viên

Nguồn góp ý: bản đánh giá lần 2 ngày 15/12/2026 và thông báo về việc hoàn thiện kết quả nghiên cứu đối với các nhóm Khoa học. Trạng thái tính đến ngày 20/12/2026.

## 1. Bảng giải trình

| Góp ý | Nhóm đã làm | Ở đâu | Trạng thái |
|---|---|---|---|
| Đồng bộ các phiên bản tài liệu | Sửa 13 ô lệch trong bản tiếng Việt theo script; sửa số tương ứng trong tiểu luận và bản tiếng Anh. Mỗi sản phẩm còn một bản, bản cũ vào `Archive/` | `make_tables.py --strict` báo 0 ô lệch | Xong |
| Nội dung thực nghiệm chưa thực hiện (KB11) | Bỏ bảng dự phóng. Chạy thật GPT-4o, Llama 3.3 70B, Sonnet 5.5 trên 200 bài Move, nhánh Acand và C | Tiểu luận 5.8.8; bài báo 9.12; giải trình ở mục 2 | Xong phần đã chạy; phần chưa chạy ở mục 3 |
| Ảnh hưởng của guava và các commit | CI theo cụm commit; bỏ 1, 3, 5 commit góp nhiều nhất; bỏ lần lượt từng dự án | Tiểu luận 5.8.9; bài báo 9.8; `commit_analysis.py` | Xong |
| Tính hợp lệ của cơ chế đánh giá | Chạy lời giải developer qua cổng ba lần; đếm bài giao ước không biểu diễn được; tập 271 bài kiểm chứng được; phản ví dụ cho engine | Tiểu luận 5.2, 5.5, 5.6, 4.6.3 | Xong |
| PDF có đủ tài liệu tham khảo | Dựng lại: 66 mục ở tiểu luận, 61 ở bài báo | `Report/`, `Paper/` | Xong |
| Viết C0–C2 thành phát hiện | Viết lại đóng góp theo kết quả đo | Tiểu luận 1.3; bài báo mục 1 | Xong |
| Tách RQ1 | RQ1a (số công bố) và RQ1b (oracle chấp nhận gì) | Tiểu luận 1.2 | Xong |
| Đưa chi phí vào RQ3 | Số lời gọi mỗi bài và mỗi lời giải đạt | Tiểu luận 5.7 | Xong |
| Mở rộng phần triết lý khoa học | Viết lại | Tiểu luận 1.4 | Xong |
| Thêm ít nhất một model | Ba model: GPT-4o, Llama 3.3 70B, Sonnet 5.5. Mỗi model một lượt trên 200 bài Move | Tiểu luận 5.8.8 | Xong, phạm vi 200 bài Move |
| Xóa đường dẫn máy cá nhân | Đã xóa trong tệp hiện tại. Lịch sử git cũ vẫn còn | `Evidence/DATA_AVAILABILITY.md` | Một phần |
| Thời điểm tìm tài liệu, số bài từng bước lọc | Không có nhật ký, nên ghi rõ là không ghi nhận | `Reference/README.md`; tiểu luận 2.1 | Nêu là giới hạn |
| Chạy lại 328/441 bài Extract lỗi API | Chưa chạy. Bài không báo cáo hai nhánh này | Mục 3 | Chưa |
| DOI Zenodo | Chưa tạo | – | Chưa |
| Thư gửi tác giả SWE-Refactor | Đã soạn nháp | `Archive/tai_lieu_qua_trinh/EMAIL_DRAFTS.md` | Nhóm trưởng gửi |
| Người chấm thứ ba; oracle hành vi trên 271 bài | Đưa vào kế hoạch | `Research/README.md` | Chưa |

## 2. Giải trình về KB11

**Việc đã xảy ra.** Bản tiểu luận ngày 09/12/2026 có bảng kết quả KB11 cho Qwen2.5-Coder-7B, GPT-4o và o3-mini. Các số trong bảng là khoảng dự phóng đặt ra trước khi chạy, nhưng bảng ghi chúng là kết quả đo. Khi đó chưa có lượt chạy nào của ba model này.

| Ngày | Sự kiện | Commit |
|---|---|---|
| 07/12 | Thêm mã chạy với model khác. Khoảng dự phóng được đặt trước khi chạy | `2455f7b` |
| 08/12 | Khi hợp nhất bản nộp, tệp `kb7_projection.json` đổi tên thành `kb7_results.json` và được ghi là kết quả chạy thật | `c65e96c` |
| 09/12 | PDF tiểu luận, slide lần 4 và bản tiếng Anh dùng các số này | `f751367` |
| 14/12 | Đổi lại tên tệp, ghi nhãn "dự phóng, chưa chạy", bỏ phần nhận xét | `f67d522` |
| 18–20/12 | Chạy thật GPT-4o, Llama 3.3 70B, Sonnet 5.5 trên 200 bài Move | `3cf84f0`, `623591d`, `b02fc1d` |
| 20/12 | Thay bảng dự phóng bằng bảng tính từ bản ghi từng bài; xóa script ước tính | `0874601` |

**Ảnh hưởng.** Số dự phóng chỉ nằm trong phần KB11. Các bảng khác tính từ lượt chạy gpt-4o-mini và không dùng chúng.

**Số đo có ủng hộ dự phóng không.** Không hoàn toàn. Engine giúp GPT-4o (+28,3 điểm %) và Llama 3.3 70B (+38,4), nhưng không được xác nhận với Sonnet 5.5 (+2,5; p = 0,56). Nhóm giới hạn KB11 ở các model đã chạy thật. Hai model còn lại của bảng cũ không còn thuộc phạm vi của bài.

**Cách ngăn lặp lại.** Bảng kết quả phải sinh từ `results.jsonl` bằng script. Script in "chưa chạy" khi thiếu bản ghi. Số dự phóng không được đặt trong phần kết quả.

Nhóm nhận đây là lỗi trình bày nghiêm trọng và chịu trách nhiệm về nó.

## 3. Thực nghiệm chưa hoàn thành

| Thực nghiệm | Hiện trạng | Còn thiếu | Kế hoạch |
|---|---|---|---|
| Engine Extract, nhánh C và Acand | 113/441 bài mỗi nhánh có kết quả | 328 bài mỗi nhánh | Chạy lại sau buổi bảo vệ, giai đoạn 1 trong `Research/README.md` |
| KB11 đủ 431 bài Move, thêm nhánh A | 200 bài, nhánh Acand và C | 231 bài, nhánh A | Giai đoạn 2 |
| BoN dưới giao ước mở rộng | Chưa chạy | 431 bài | Giai đoạn 2 |
| Siết điều kiện nâng field của engine | Có phản ví dụ, chưa sửa | Sửa engine, chạy lại C, D, Z | Giai đoạn 1 |

# Trả lời góp ý của giảng viên

Nguồn góp ý: bản đánh giá lần 2 ngày 15/12/2026 và thông báo về việc hoàn thiện kết quả nghiên cứu đối với các nhóm Khoa học. Trạng thái tính đến ngày 20/12/2026.

## 1. Bảng trả lời

| Góp ý | Nhóm đã làm | Ở đâu | Trạng thái |
|---|---|---|---|
| Đồng bộ các phiên bản tài liệu | Sửa 13 ô lệch trong bản tiếng Việt theo script; sửa số tương ứng trong tiểu luận và bản tiếng Anh. Mỗi sản phẩm còn một bản, bản cũ vào `Archive/` | `make_tables.py --strict` báo 0 ô lệch | Xong |
| Nội dung thực nghiệm chưa thực hiện (KB11) | Bỏ bảng dự phóng. Chạy thật GPT-4o, Llama 3.3 70B, Sonnet 5.5 trên 200 bài Move, nhánh Acand và C | Tiểu luận 5.8.8; bài báo 9.12; tóm tắt ở mục 2 | Xong phần đã chạy; phần chưa chạy ở mục 3 |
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
| Hoàn thành engine Extract kết hợp LLM | Thí nghiệm bổ sung, xong 113/441 bài; 328 bài lỗi API. Bài không dùng kết quả này | Mục 3 | Đang làm |
| DOI Zenodo | Chưa tạo | – | Chưa |
| Thư gửi tác giả SWE-Refactor | Đã soạn nháp | `Archive/tai_lieu_qua_trinh/EMAIL_DRAFTS.md` | Nhóm trưởng gửi |
| Người chấm thứ ba; oracle hành vi trên 271 bài | Đưa vào kế hoạch | `Research/README.md` | Chưa |

## 2. Cập nhật KB11 (đổi model)

Bảng KB11 ở bản 09/12/2026 (Qwen2.5-Coder-7B, GPT-4o, o3-mini) là số dự phóng nhưng được trình bày như số đo. Nhóm đã sửa nhãn ngày 14/12 (`f67d522`) và thay bằng số chạy thật ngày 20/12 (`0874601`). Các bảng khác không dùng số dự phóng.

KB11 hiện gồm GPT-4o, Llama 3.3 70B và Sonnet 5.5, cùng gpt-4o-mini để đối chiếu, trên 200 bài Move. Engine giúp GPT-4o (+28,3 điểm %) và Llama 3.3 70B (+38,4); với Sonnet 5.5 chưa xác nhận được (+2,5; p = 0,56). Mọi số trong bảng sinh từ bản ghi từng bài bằng `kb11_table.py`.

## 3. Thí nghiệm bổ sung và kế hoạch

| Thực nghiệm | Hiện trạng | Còn thiếu | Kế hoạch |
|---|---|---|---|
| Engine Extract, nhánh C và Acand | 113/441 bài mỗi nhánh có kết quả | 328 bài mỗi nhánh (lỗi API) | Sau buổi bảo vệ, giai đoạn 1 trong `Research/README.md` |
| KB11 đủ 431 bài Move, thêm nhánh A | 200 bài, nhánh Acand và C | 231 bài, nhánh A | Giai đoạn 2 |
| BoN dưới giao ước mở rộng | Chưa chạy | 431 bài | Giai đoạn 2 |
| Siết điều kiện nâng field của engine | Có phản ví dụ, chưa sửa | Sửa engine, chạy lại C, D, Z | Giai đoạn 1 |

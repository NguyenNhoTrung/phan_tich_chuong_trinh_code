# Đề xuất nghiên cứu tiếp theo

## 1. Kết quả dùng lại được

- Harness chấm SWE-Refactor có phân loại lỗi hạ tầng, và kết quả chạy lời giải developer trên 1.099 bài.
- Tập 271 bài vừa có lời giải developer qua cổng, vừa thực sự chạy test.
- Thiết kế hoán đổi với đối chứng cùng thông tin (Acand) và cùng ngân sách (CFL, BoN).
- Bản ghi từng bài của mọi nhánh, gồm bốn model trên 200 bài Move.

## 2. Giới hạn cần giải quyết

- Cổng chấm không đo hành vi: guava không chạy test, và engine có phản ví dụ (tiểu luận 4.6.3).
- Lợi ích của engine dồn vào ít commit của guava.
- Với Sonnet 5.5, lợi ích của engine không được xác nhận.
- Nhánh C và Acand với engine Extract thiếu 328/441 bài.

## 3. Bài toán và câu hỏi tiếp theo

**Đánh giá refactoring bằng hành vi.** Làm sao chấm một refactoring bằng chính hành vi của chương trình, khi test có sẵn thiếu hoặc không chạy?

- RQ1. Bao nhiêu lời giải đạt cổng hiện tại thực sự giữ hành vi, theo từng nhánh?
- RQ2. Lợi ích của engine so với LLM viết mã thay đổi thế nào khi chấm bằng hành vi?
- RQ3. Khi model mạnh lên, phần nào của refactoring vẫn nên giao cho engine?

## 4. Phương pháp dự kiến

- **Kiểm thử vi sai:** sinh đầu vào cho method trước và sau refactoring, so giá trị trả về, ngoại lệ và trạng thái đối tượng.
- **Điều kiện an toàn cho engine:** method `m` chỉ được nâng field `f` thành tham số khi `f` là `final`, hoặc không lời gọi nào trong thân `m` có thể ghi `f`. Dùng phân tích hiệu ứng phụ bảo thủ trên đồ thị gọi; không chắc thì từ chối.
- **Mô hình thống kê:** hồi quy logistic hỗn hợp, hiệu ứng ngẫu nhiên theo dự án và commit, thay cho McNemar coi các bài là độc lập.

## 5. Thực nghiệm bổ sung

| Giai đoạn | Việc | Điều kiện hoàn thành |
|---|---|---|
| 1. Sửa nền | Siết điều kiện của engine; chạy lại C, D, Z trên 431 bài Move; chạy nốt 328 bài Extract của C và Acand | Phản ví dụ bị từ chối; đủ 441 bài mỗi nhánh |
| 2. Mở rộng | KB11 đủ 431 bài Move, thêm nhánh A; BoN ở giao ước mở rộng; chạy lặp lại; thêm một model nhỏ và một model suy luận | CI theo cụm cho mọi so sánh |
| 3. Oracle hành vi | Kiểm thử vi sai trên 271 bài và các bài guava; người chấm thứ ba ngoài nhóm | Tỷ lệ giữ hành vi theo nhánh |
| 4. Công bố | DOI cho mã và dữ liệu; bài báo mới | Thống nhất với giảng viên |

Thời gian từng giai đoạn: nhóm chốt sau buổi bảo vệ, khi biết số thành viên tiếp tục và ngân sách API.

## 6. Nơi công bố dự kiến

ICSME 2027 (Research Track) hoặc Journal of Systems and Software. Đây là định hướng của nhóm, chưa thống nhất với giảng viên. Khuôn bài của hai nơi nằm ở [`../Archive/khuon_hoi_nghi/`](../Archive/khuon_hoi_nghi/).

## 7. Thành viên

Danh sách thành viên đăng ký tiếp tục được nhóm trưởng gửi trong thư thông báo hoàn thành.

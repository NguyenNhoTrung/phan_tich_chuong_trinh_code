# Đề xuất nghiên cứu tiếp theo

## 1. Kết quả dùng lại được

- Harness chấm SWE-Refactor có phân loại lỗi hạ tầng, và kết quả chạy lời giải developer trên 1.099 bài.
- Tập 271 bài vừa có lời giải developer qua cổng, vừa thực sự chạy test.
- Thiết kế hoán đổi với đối chứng cùng thông tin (Acand) và cùng ngân sách (CFL, BoN).
- Bản ghi từng bài của mọi nhánh, gồm bốn model trên 200 bài Move (ba model chạy trong pipeline và một lượt thăm dò Sonnet 5.5 tạo ngoài pipeline).

## 2. Giới hạn cần giải quyết

- Cổng chấm không đo hành vi: guava không chạy test, và engine có hai phản ví dụ đổi hành vi (nâng field không `final` và khởi tạo tĩnh của lớp đích, tiểu luận 4.6.3).
- Bộ đọc đầu ra của mã gốc SWE-Refactor lấy ba khối cuối khi tách theo `####`, làm loại nhiều câu trả lời đúng ba phần chỉ vì có lời giải thích phía sau (139/198 câu Llama, 52/198 câu GPT-4o).
- Lợi ích của engine dồn vào ít commit của guava.
- Nhánh C và Acand với engine Extract thiếu 328/441 bài (112/441 bài hợp lệ, 1 lỗi hạ tầng, 328 lỗi HTTP 400).

## 3. Bài toán và câu hỏi tiếp theo

**Đánh giá refactoring bằng hành vi.** Làm sao chấm một refactoring bằng chính hành vi của chương trình, khi test có sẵn thiếu hoặc không chạy?

- RQ1. Bao nhiêu lời giải đạt cổng hiện tại thực sự giữ hành vi, theo từng nhánh?
- RQ2. Lợi ích của engine so với LLM viết mã thay đổi thế nào khi chấm bằng hành vi?
- RQ3. Khi model mạnh lên, phần nào của refactoring vẫn nên giao cho engine?

## 4. Phương pháp dự kiến

- **Sửa bộ đọc đầu ra và chấm lại KB11:** dùng bộ đọc nới (tách đúng 3 khối đầu ra thay vì lấy 3 khối cuối sau `####`) để chấm lại 159 câu trả lời đã lưu (Llama và GPT-4o): chạy tới bậc RefactoringMiner trước, chỉ build những câu qua bậc này.
- **Kiểm thử vi sai:** sinh đầu vào cho method trước và sau refactoring, so giá trị trả về, ngoại lệ và trạng thái đối tượng; đồng thời thử bật test cho guava.
- **Điều kiện an toàn cho engine:** (a) method `m` chỉ được nâng field `f` thành tham số khi `f` là `final`, hoặc không lời gọi nào trong thân `m` có thể ghi `f`; (b) cảnh báo hoặc từ chối khi lớp đích có khối khởi tạo tĩnh (`static { ... }`) có hiệu ứng phụ hoặc có thể ném ngoại lệ. Dùng phân tích bảo thủ; không chắc thì từ chối.
- **Mô hình thống kê:** hồi quy logistic hỗn hợp, hiệu ứng ngẫu nhiên theo dự án và commit, thay cho McNemar coi các bài là độc lập.

## 5. Thực nghiệm bổ sung và mốc thời gian dự kiến

Lộ trình bám theo hạn nộp ICSME 2027 Research Track (tóm tắt 19/02/2027, toàn văn 26/02/2027):

| Giai đoạn | Mốc thời gian dự kiến | Việc | Điều kiện hoàn thành |
|---|---|---|---|
| 1. Sửa nền | 25/12/2026 – 10/01/2027 | Sửa bộ đọc và chấm lại KB11 đã lưu; siết điều kiện engine theo cả 2 phản ví dụ rồi chạy lại C, D, Z trên 431 bài Move; chạy nốt 328 bài Extract lỗi API | Chấm xong 159 câu KB11; hai phản ví dụ bị từ chối/cảnh báo; đủ 441 bài Extract mỗi nhánh |
| 2. Mở rộng | 11/01/2027 – 25/01/2027 | KB11 đủ 431 bài Move, thêm nhánh A, chạy lại Sonnet 5.5 trong cùng pipeline (lưu tham số và đầu ra thô); BoN ở giao ước mở rộng; chạy lặp lại với các model đã dùng | Đủ 431 bài Move và CI theo cụm cho mọi so sánh |
| 3. Oracle hành vi | 26/01/2027 – 08/02/2027 | Kiểm thử vi sai trên 271 bài (`Evidence/VERIFIABLE_271.txt`) và thử bật test cho guava; mời người chấm thứ ba ngoài nhóm | Tỷ lệ giữ hành vi theo nhánh và κ ba người chấm |
| 4. Công bố | 09/02/2027 – 26/02/2027 | Tạo DOI Zenodo cho mã/dữ liệu; hoàn thiện bản nộp ICSME 2027 (rút gọn thân bài ≤ 10 trang, link ẩn danh) hoặc chuyển sang JSS sau khi thống nhất với giảng viên | DOI hoạt động; nộp đúng hạn 19/02 (tóm tắt) và 26/02/2027 (toàn văn) |

## 6. Nơi công bố dự kiến

ICSME 2027 (Research Track) hoặc Journal of Systems and Software. Đây là định hướng của nhóm, chưa thống nhất với giảng viên. Bản nháp theo khuôn của hai nơi nằm ở [`../Paper/icsme2027/`](../Paper/icsme2027/) và [`../Paper/jss/`](../Paper/jss/).

## 7. Thành viên đăng ký tiếp tục

Cả bảy thành viên nhóm KHMT01 đều đăng ký tiếp tục phát triển hướng nghiên cứu này sau học phần:

| Thành viên (MSHV) | Phần việc dự kiến |
|---|---|
| Nguyễn Nho Trung (20261235M), nhóm trưởng | Điều phối, sửa harness/bộ đọc, hoàn thiện bản nộp hội nghị/tạp chí |
| Nguyễn Nho Dũng (20261236M) | Cập nhật tổng quan tài liệu, chuẩn bị hồ sơ DOI Zenodo và ẩn danh |
| Lê Đình Quân (20261225M) | Thử bật test cho guava, liên hệ tác giả SWE-Refactor |
| Dương Tiến Đạt (20261265M) | Siết điều kiện engine Move (2 phản ví dụ), chạy lại C/D/Z và Extract |
| Nguyễn Thu Tươi (20261230M) | Chấm lại KB11, điều phối người chấm thứ ba ngoài nhóm, định dạng bản nộp |
| Nguyễn Phúc Nguyên (20261222M) | Chạy KB11 đủ 431 bài + nhánh A + Sonnet trong pipeline, mô hình hỗn hợp |
| Phạm Duy Khánh (20261087M) | Kiểm thử vi sai, mở rộng kiểm chứng hành vi trên tập 271 bài và guava |

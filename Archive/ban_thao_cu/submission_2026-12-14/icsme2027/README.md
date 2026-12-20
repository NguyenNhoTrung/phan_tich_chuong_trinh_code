# ICSME 2027 Research Track

Hội nghị quốc tế về bảo trì và tiến hóa phần mềm, IEEE xuất bản kỷ yếu. Đồng chủ tịch chương trình là Shiva Nejati và Lei Ma. Mỗi bài có ít nhất 3 thành viên ban chương trình phản biện.

## Mốc thời gian (23:59 AoE)

| Mốc | Ngày |
|---|---|
| Nộp tóm tắt | 19/02/2027 |
| Nộp bài | 26/02/2027 |
| Thông báo sớm | 26/04/2027 |
| Phản hồi phản biện | 27 đến 30/04/2027 |
| Thông báo cuối | 25/05/2027 |
| Bản cuối (camera-ready) | 25/06/2027 |

## Định dạng

| Yêu cầu của CFP | Trong `main.tex` |
|---|---|
| Khuôn IEEE hai cột, `\documentclass[conference]{IEEEtran}` | Đúng |
| Tối đa 10 trang, tính cả hình và phụ lục, cộng tối đa 2 trang chỉ chứa tài liệu tham khảo | Hiện 4 trang |
| Nộp PDF qua EasyChair (ngày 09/12/2026 CFP chưa công bố link) | |
| Bài sai định dạng hoặc ngoài phạm vi bị loại không qua phản biện | |

Bản hiện tại chỉ dài 4 trang vì bản thảo tiếng Anh còn ngắn. Phần chính còn trống khoảng 6 trang. Nên dùng chỗ đó cho các bảng kết quả đầy đủ, hình pipeline, khoảng tin cậy theo cụm dự án và phần đọc tay có hệ số κ.

## Ẩn danh hai chiều

- Bỏ tên và đơn vị của tác giả. `main.tex` đã ghi "Anonymous Author(s)". Ban chủ tịch kiểm tra điều này trước khi phản biện.
- Khi nhắc tới công trình trước của chính nhóm, viết ở ngôi thứ ba ("We build on the work of..."), không viết "our previous work".
- Tiêu đề phải khác tiêu đề bản arXiv. Tiêu đề trong `main.tex` là "What Does a Refactoring Benchmark Reward? ...", khác tiêu đề arXiv.
- Không dùng công khai tiêu đề này trong thời gian phản biện (không đăng lên mạng xã hội, không ghi vào CV).
- Link kho mã: dùng bản ẩn danh, ví dụ anonymous.4open.science. Kho GitHub `NguyenNhoTrung/...` lộ tên, không đưa vào bài.
- Ngày 09/12/2026, body không chứa tên thành viên, tên nhóm hay mã học phần. Chạy lại `grep -n -i 'KHMT\|IT5440\|Nguy' body.tex` sau mỗi lần đồng bộ.

## Open science

CFP ghi việc chia sẻ dữ liệu là mặc định. Khi nộp, nhóm chọn một trong ba cách: đưa dữ liệu lên kho lưu trữ (Zenodo, figshare, OSF), giải thích vì sao không chia sẻ được, hoặc hứa công bố khi được nhận. CFP khuyên dùng một trong hai cách đầu, vì cách thứ ba có thể làm phản biện viên nghi ngờ. Ban chương trình không bắt buộc chạy mã.

## Khai báo AI

ICSME theo hướng dẫn của IEEE: mọi nội dung do AI tạo (văn bản, hình, bảng, mã) phải được khai báo, nêu tên hệ thống AI, chỉ rõ mục nào dùng và mức độ AI tham gia. Mục "Use of AI-Generated Content" trong `main.tex` để điền phần này.

## Quy định khác

- Không được đang nộp hoặc chờ phản biện ở nơi khác, kể cả track khác của ICSME 2027.
- Nếu được nhận, ít nhất một tác giả phải đăng ký hội nghị trước hạn đăng ký sớm và trình bày bài.
- Bài tốt có thể được mời mở rộng (khoảng 30% nội dung mới) cho số đặc biệt của tạp chí EMSE.

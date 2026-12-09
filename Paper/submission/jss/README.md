# Journal of Systems and Software (JSS)

Tạp chí của Elsevier, nhận bài quanh năm, nộp qua Editorial Manager. Trang Guide for Authors trên ScienceDirect chặn công cụ đọc web (lỗi 403), nên các mục dưới đây lấy từ kết quả tìm kiếm trích trang đó và từ trang mẫu của bên thứ ba. Mục nào lấy từ bên thứ ba thì có ghi rõ. Mở guide chính thức để đối chiếu trước khi nộp.

## Loại bài

JSS có bài nghiên cứu thường, track "In Practice" (chuyển giao tri thức từ công nghiệp) và "New Ideas and Trends Papers" (ý tưởng mới, chưa cần kiểm chứng đầy đủ). Bài ReStep hợp loại bài nghiên cứu thường.

## Định dạng

| Yêu cầu | Nguồn | Trong thư mục này |
|---|---|---|
| Khuyến khích bài dưới 36 trang một cột (hoặc 18 trang hai cột). Dài hơn thì phải giải thích | Guide (qua kết quả tìm kiếm) | 12 trang, `preprint,12pt` |
| Lớp LaTeX của Elsevier (`elsarticle`) | Guide (qua kết quả tìm kiếm) | Đúng |
| Ẩn danh một chiều: giữ tên tác giả | Guide (qua kết quả tìm kiếm) | Có tên đủ 7 người |
| Thứ tự tác giả trong bài phải trùng thứ tự khai trên hệ thống | Guide (qua kết quả tìm kiếm) | |
| Highlights: tệp riêng, tên tệp có chữ "highlights", 3 đến 5 ý, mỗi ý tối đa 85 ký tự kể cả dấu cách | Guide (qua kết quả tìm kiếm) | `highlights.txt`, 5 ý, dài nhất 82 ký tự |
| Tóm tắt đọc được độc lập, không có trích dẫn | Guide (qua kết quả tìm kiếm) | |
| Tóm tắt tối đa 250 từ | Trang mẫu bên thứ ba | Tóm tắt hiện tại khoảng 390 từ, cần rút gọn |
| 1 đến 7 từ khóa | Trang mẫu bên thứ ba | 7 từ khóa |
| Đánh số dòng | Không thấy trong nguồn đã đọc | Đã bật `lineno`, bỏ nếu biên tập viên không cần |

## Các mục khai báo cuối bài

`main.tex` đã có sẵn các mục dưới đây. Tên mục theo mẫu chung của Elsevier, cần đối chiếu với guide của JSS.

- CRediT authorship contribution statement: mỗi tác giả một dòng, liệt kê vai trò theo CRediT.
- Declaration of competing interest: bắt buộc kể cả khi không có xung đột.
- Data availability: link Zenodo.
- Declaration of generative AI and AI-assisted technologies in the writing process.
- Acknowledgements: nguồn tài trợ, hoặc ghi không có tài trợ.

## Open science

JSS khuyến khích nộp gói tái lập (replication package) lên kho lưu trữ mở ngay khi nộp bài. Sau khi được nhận, Open Science Board của JSS có thể kiểm tra gói này và thêm dòng ghi nhận vào bài. Kết quả kiểm tra không ảnh hưởng tới việc nhận bài.

## Tệp trong thư mục

- `main.tex`: bản thảo theo `elsarticle`.
- `highlights.txt`: 5 ý, số liệu lấy từ tóm tắt của bản thảo tiếng Anh. Nộp thành tệp riêng.
- Thư xin đăng (cover letter): chưa có mẫu. Thư nên nêu bài chưa nộp nơi nào khác và, nếu ICSME đã từ chối, tóm tắt những gì đã sửa theo nhận xét.

## Nguồn

- Guide for Authors: https://www.sciencedirect.com/journal/journal-of-systems-and-software/publish/guide-for-authors
- Trang mẫu bên thứ ba (giới hạn tóm tắt và từ khóa): https://sciscribe.dev/latex-template/journal/journal-of-systems-and-software/
- Mô tả các track của JSS: https://mantis.myhuiban.com/journal/87

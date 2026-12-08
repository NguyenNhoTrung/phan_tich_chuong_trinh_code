# arXiv (cs.SE)

arXiv không phản biện. Người kiểm duyệt chỉ xem bài có phải nghiên cứu thật và đúng định dạng không. Bài lên trong khoảng một ngày làm việc: nộp trước 14:00 giờ miền Đông Mỹ (khoảng 02:00 sáng hôm sau giờ Việt Nam) thì 20:00 giờ miền Đông được công bố.

## Định dạng tệp

| Yêu cầu | Trong `main.tex` |
|---|---|
| Nộp mã nguồn TeX, không nộp PDF dựng từ TeX | Nén `main.tex`, `abstract.tex`, `keywords.txt`, `body.tex`, `refs.bib`, hình vào một tệp `.tar.gz` |
| pdfLaTeX được nhận diện tự động. Tài liệu arXiv không nói gì về XeLaTeX | Đã chuyển sang pdfLaTeX, tên tiếng Việt dùng `T5` |
| Cỡ chữ 10 đến 14 pt, giãn dòng đơn, lề tối thiểu 1 inch | 11pt, lề 1 inch |
| Không đánh số dòng, không watermark, không ghi chú lề | Không có |
| Không dùng `\today` trong `\date` | `December 2026` |
| Tên tệp chỉ gồm `a-z A-Z 0-9 _ + - . , =` | Đúng |
| Hình cho pdfLaTeX: PDF, PNG hoặc JPEG, không trộn với EPS | Chưa có hình |
| Có `.bib` thì arXiv tự chạy BibTeX. Nếu nộp `.bbl` thì phải trùng tên `main.bbl` | Nộp `refs.bib` là đủ |
| Đường link tới mã hoặc dữ liệu phải trỏ tới kho công khai | Thay link Zenodo trước khi nộp |

## Metadata điền trên form

Form chỉ nhận ký tự ASCII. Chữ có dấu phải gõ bằng lệnh TeX hoặc bỏ dấu.

- Tiêu đề: `Decision or Execution? A Controlled Swap Study and Oracle Audit of LLM-Based Refactoring on SWE-Refactor`. Tiêu đề này phải khác tiêu đề nộp ICSME.
- Tác giả: thứ tự "Tên Đệm Họ", cách nhau bằng dấu phẩy, ghi đủ, không dùng "et al.". Ví dụ bỏ dấu: `Trung Nho Nguyen, Dung Nho Nguyen, Quan Dinh Le, Dat Tien Duong, Tuoi Thu Nguyen, Nguyen Phuc Nguyen, Khanh Duy Pham (Hanoi University of Science and Technology)`. Nhóm cần thống nhất cách viết tên trước khi nộp.
- Tóm tắt: tối đa 1920 ký tự, không ghi chữ "Abstract". Tóm tắt hiện tại dài 2792 ký tự (khoảng 2570 ký tự sau khi bỏ lệnh LaTeX), nên phải viết một bản ngắn riêng cho form.
- Comments: số trang và số hình, ví dụ `7 pages, 2 tables`. Khi đã nộp nơi khác có thể thêm `Submitted to ...`, nhưng với ICSME thì không ghi tên hội nghị (xem README chung).
- Mục chính: `cs.SE`. Có thể thêm mục phụ `cs.LG` hoặc `cs.AI`.
- ACM-class (tùy chọn): theo ACM CCS 1998, viết dạng `D.2.7; I.2.7`.
- Journal-ref và DOI: để trống cho tới khi bài được đăng chính thức.

## Endorsement

Người nộp lần đầu vào một mục phải được một người đã đăng bài trong mục đó xác nhận (endorse). Cách làm: bắt đầu một bài nộp, chọn `cs.SE`, arXiv gửi email có mã endorsement 6 ký tự, rồi gửi mã đó cho một người đủ điều kiện (đã đăng bài cs.SE trong khoảng 3 tháng đến 5 năm trước). Giảng viên hướng dẫn là người nên hỏi đầu tiên. Tài khoản dùng email trường có thể được xác nhận tự động.

## Giấy phép

Chọn một lần, không đổi lại được cho phiên bản đó. Nếu sau này nộp IEEE (ICSME) hoặc Elsevier (JSS), giấy phép "arXiv.org perpetual, non-exclusive license" là lựa chọn ít vướng nhất vì nhóm vẫn giữ bản quyền để chuyển cho nhà xuất bản. Không chọn CC0, vì theo trang giấy phép của arXiv, CC0 không cho phép chuyển nhượng bản quyền.

## Rủi ro bị từ chối

Trang kiểm duyệt ghi arXiv có thể từ chối "course projects". Bản này đã bỏ mã học phần IT5440 và tên nhóm KHMT01 khỏi trang đầu. Không nhắc tới học phần trong phần Comments.

arXiv yêu cầu khai báo khi dùng AI tạo văn bản ở mức đáng kể, và không được ghi AI là tác giả. Điền mục "Use of Generative AI" trong `main.tex`.

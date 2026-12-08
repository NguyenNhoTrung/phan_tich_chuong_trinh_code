# Định dạng nộp bài cho arXiv, ICSME 2027 và JSS

Thứ hạng và lý do chọn từng nơi: xem [XEP_HANG.md](XEP_HANG.md).

Thư mục này có ba bản LaTeX của cùng một bài, mỗi bản theo đúng khuôn của một nơi nộp. Nội dung lấy từ bản thảo tiếng Anh `../en/main.tex`. Sửa nội dung thì sửa ở bản thảo, rồi chạy lại script đồng bộ.

| Thư mục | Nơi nộp | Lớp LaTeX | Phản biện | Hạn |
|---|---|---|---|---|
| [arxiv/](arxiv/) | arXiv, mục cs.SE | `article` 11pt, lề 1 inch | Không phản biện, chỉ kiểm duyệt | Nộp lúc nào cũng được |
| [icsme2027/](icsme2027/) | ICSME 2027 Research Track | `IEEEtran` (conference) | Ẩn danh hai chiều | Tóm tắt 19/02/2027, bài 26/02/2027 (23:59 AoE) |
| [jss/](jss/) | Journal of Systems and Software | `elsarticle` (preprint, 12pt) | Ẩn danh một chiều | Nộp lúc nào cũng được |

## Cách dựng

```bash
cd Paper/submission
python3 sync_from_draft.py
```

Script cắt `../en/main.tex` thành `abstract.tex`, `keywords.txt`, `body.tex` và chép `refs.bib` vào từng thư mục. Bốn tệp này do script sinh ra, đừng sửa tay. Sau đó dựng từng bản bằng pdfLaTeX:

```bash
cd arxiv && latexmk -pdf main.tex
```

Bản thảo gốc dùng XeLaTeX. Ba bản ở đây chuyển sang pdfLaTeX với `\usepackage[T5]{fontenc}` để gõ được tên tiếng Việt, vì arXiv chỉ ghi rõ là hỗ trợ pdfLaTeX. Ngày 09/12/2026 cả ba bản đều dựng được không lỗi: arXiv 7 trang, ICSME 4 trang, JSS 12 trang.

## Thứ tự nộp và các xung đột

Không được nộp ICSME và JSS cùng lúc. CFP của ICSME ghi bài "must not be under review or submitted for review elsewhere". Lộ trình đề xuất là nộp ICSME trước (26/02/2027). Nếu bị từ chối (thông báo cuối 25/05/2027) thì sửa theo nhận xét rồi nộp JSS.

arXiv và ICSME có xung đột về ẩn danh. ICSME cho phép đăng preprint nhưng đặt ba điều kiện:

1. Tiêu đề bài nộp ICSME phải khác tiêu đề bản trên arXiv. Hai tệp `main.tex` đã đặt hai tiêu đề khác nhau.
2. Trong thời gian phản biện, nhóm không được dùng công khai tiêu đề bài nộp ICSME.
3. Ban tổ chức khuyên chỉ đăng arXiv sau khi phản biện xong.

Vì vậy có hai lựa chọn. Cách an toàn là đăng arXiv sau 25/05/2027. Cách giữ quyền ưu tiên sớm là đăng arXiv trước 26/02/2027 với tiêu đề khác, chấp nhận rủi ro phản biện viên tìm ra tác giả. Nhóm cần chốt một trong hai.

## Việc chung trước khi nộp bất kỳ nơi nào

- [ ] Giảng viên đồng ý đứng tên hay không. Nếu có, thêm vào danh sách tác giả ở arXiv và JSS.
- [ ] Liên hệ nhóm tác giả SWE-Refactor về các lỗi oracle (thư nháp ở nhánh `feat/c4-c5`, tệp `Paper/EMAIL_DRAFTS.md`).
- [ ] Tạo DOI Zenodo cho mã và dữ liệu, thay `zenodo.XXXXXXX` trong mục Data Availability.
- [ ] Viết mục khai báo dùng AI theo đúng mẫu của từng nơi (mỗi `main.tex` đã có sẵn mục này).
- [ ] Kiểm tra lại từng mục trong `refs.bib` với bài gốc.

## Nguồn đã đọc (ngày 09/12/2026)

- ICSME 2027 Research Track CFP: https://conf.researchr.org/track/icsme-2027/icsme-2027-papers
- ICSME 2027 Open Science Policy: https://conf.researchr.org/attending/icsme-2027/open-science-policy
- arXiv, hướng dẫn nộp: https://info.arxiv.org/help/submit/index.html
- arXiv, nộp mã TeX: https://info.arxiv.org/help/submit_tex.html
- arXiv, yêu cầu định dạng: https://info.arxiv.org/help/policies/format_requirements.html
- arXiv, metadata: https://info.arxiv.org/help/prep.html
- arXiv, endorsement: https://info.arxiv.org/help/endorsement.html
- arXiv, giấy phép: https://info.arxiv.org/help/license/index.html
- arXiv, kiểm duyệt: https://info.arxiv.org/help/moderation/index.html
- JSS Guide for Authors: https://www.sciencedirect.com/journal/journal-of-systems-and-software/publish/guide-for-authors (ScienceDirect trả về lỗi 403 khi mở bằng công cụ, nên các mục JSS lấy qua kết quả tìm kiếm. Xem [jss/README.md](jss/README.md).)

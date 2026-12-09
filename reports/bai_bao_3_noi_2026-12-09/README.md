# Bài báo ReStep cho 3 nơi nộp (bản viết từ kết quả ngày 09/12/2026)

Thư mục này có bài báo đầy đủ bằng tiếng Anh cho ba nơi nộp đã chọn trong `Paper/submission/XEP_HANG.md`. Mỗi bản theo đúng khuôn của nơi đó. Phần nào đã có kết quả thì viết hẳn. Phần nào chưa đủ dữ liệu thì để một ô vàng viền đỏ ghi **[SẼ VIẾT SAU]** kèm lý do và việc cần làm.

Khác với `Paper/submission/` (khung 4 đến 12 trang cắt từ bản thảo `Paper/en/main.tex`), các bản ở đây viết đủ nội dung của `final/PAPER_ReStep_final.md`, gồm cả đọc tay hai người (κ = 0,87).

| Thư mục | Nơi nộp | Khuôn | Số trang hiện tại | Giới hạn |
|---|---|---|---|---|
| [icsme2027/](icsme2027/) | ICSME 2027 Research Track | `IEEEtran` conference, ẩn danh hai chiều | 11 (thân bài hết ở trang 10, sau đó là tài liệu tham khảo) | 10 trang thân bài + 2 trang chỉ có tài liệu tham khảo |
| [jss/](jss/) | Journal of Systems and Software | `elsarticle` preprint 12pt, có đánh số dòng | 36 | khuyến khích dưới 36 trang một cột |
| [arxiv/](arxiv/) | arXiv cs.SE | `article` 11pt, lề 1 inch | 25 | không giới hạn |

Tiêu đề ICSME khác tiêu đề arXiv và JSS, theo quy định của ICSME. Bản ICSME không có tên tác giả, tên nhóm, mã học phần hay link GitHub.

## Cấu trúc và cách dựng

Nội dung chỉ sửa ở `shared/`. Ba thư mục nơi nộp giữ bản chép để mỗi thư mục tự biên dịch và nộp được ngay (arXiv yêu cầu nộp mã nguồn TeX).

| Tệp trong `shared/` | Nội dung |
|---|---|
| `abstract.tex` | Tóm tắt chung: 250 từ, 1.599 ký tự khi bỏ lệnh LaTeX, không có trích dẫn. Đạt giới hạn của JSS (≤ 250 từ), IEEE (150 đến 250 từ) và form arXiv (≤ 1.920 ký tự) |
| `body1.tex` | Mục 1 đến 8: giới thiệu, bối cảnh, công trình liên quan, kiểm toán oracle, thiết kế hoán đổi, ReStep, Aligned Success, thiết lập thực nghiệm |
| `body2.tex` | Mục 9 đến 13: kết quả RQ2 đến RQ5, nới giao ước, phương sai, guava, khoảng tin cậy theo cụm, tập kiểm chứng được, độ vững, ngân sách vòng lặp, đổi model, thảo luận, đe dọa tính hợp lệ, kết luận |
| `appendix.tex` | Phụ lục cho bản dài: quy trình tìm tài liệu, tái lập |
| `fig_pipeline.tex` | Hình pipeline ReStep vẽ lại bằng TikZ, nhãn tiếng Anh (ảnh PNG cũ có chữ tiếng Việt) |
| `preamble.tex` | Gói dùng chung, macro `\sevietsau{...}` và cờ `\ifLONG` |
| `refs.bib` | Chép từ `Paper/en/refs.bib` (ref1 đến ref54, trùng số với danh mục của bản tiếng Việt) |

Bản ICSME đặt `\LONGfalse`: các khối `\ifLONG ... \fi` bị bỏ để vừa 10 trang (rút gọn công trình liên quan, bỏ bảng kịch bản, bảng giả thuyết, bảng đọc tay theo tầng, bảng đa model, phần đối chiếu chi tiết với công trình liên quan và phụ lục). arXiv và JSS đặt `\LONGtrue`.

```bash
cd reports/bai_bao_3_noi_2026-12-09
./dong_bo.sh            # chép shared/ vào cả 3 thư mục rồi dựng PDF bằng pdfLaTeX
./dong_bo.sh icsme2027  # chỉ một nơi
```

Ngày 09/12/2026 cả ba bản dựng được, không còn tham chiếu thiếu và không còn dòng tràn lề quá 10pt.

## Phần đã viết

Mọi số trong bài lấy từ `final/PAPER_ReStep_final.md` (bản 25/11, cộng phần κ ngày 09/12) và đối chiếu được với `final/SUMMARY.md`, `final/MANUAL_REVIEW_SCORE.md`, `final/DATA_AVAILABILITY.md`.

| Phần | ICSME | JSS, arXiv |
|---|---|---|
| Giới thiệu, RQ1 đến RQ5, 4 đóng góp | Có | Có |
| Bối cảnh SWE-Refactor, giao ước static-delegate | Có | Có |
| Công trình liên quan (6 chủ đề) | Rút gọn | Đầy đủ |
| Kiểm toán oracle: 74% Move không biểu diễn được, developer qua 49,2%, guava bỏ test, tập 271 bài | Có | Có |
| Thiết kế hoán đổi, 8 nhánh, H1 đến H5 | Có | Có |
| ReStep: engine Move, engine Extract, hình pipeline | Có | Có |
| Aligned Success | Có | Có |
| Thiết lập, nguyên tắc số liệu, thống kê, đăng ký trước | Có | Có, thêm bảng 11 kịch bản KB1 đến KB11 |
| Kết quả RQ2 (Move, Extract), RQ3, RQ4 (gồm đọc tay κ = 0,87), nới giao ước, RQ5 | Có | Có, thêm bảng đọc tay theo tầng |
| Bảng giả thuyết H1 đến H5 | Không | Có |
| Phương sai pilot 200 × 3 | Một đoạn | Đầy đủ |
| guava, khoảng tin cậy theo cụm dự án, tập kiểm chứng được | Có | Có |
| Độ vững (bỏ RefactoringMiner khỏi vòng, formatter) | Có | Có, thêm phần chấm lại lỗi hạ tầng |
| Ngân sách vòng lặp k = 1, 2, 3 | Rút gọn | Đầy đủ |
| KB11: 3 model khác (số tổng hợp) | Một đoạn, không bảng | Có bảng |
| Thảo luận, khuyến nghị cho benchmark | Có | Có, thêm đối chiếu với công trình liên quan |
| Đe dọa tính hợp lệ, kết luận | Có | Có |
| Phạm vi và hướng phát triển | Không | Có |
| Highlights (JSS) | — | `jss/highlights.txt`: 5 ý, dài nhất 82 ký tự |
| Tóm tắt dạng chữ thường cho form arXiv | — | `arxiv/abstract_form_arxiv.txt` |

## Phần SẼ VIẾT SAU

> **Cập nhật 09/12/2026 (bản hoàn thiện):** các ô trong `shared/` và `arxiv/main.tex` đã được thay
> bằng văn bản nêu rõ giới hạn (không thêm số mới): P4b chỉ có mẫu 300 bài, nhánh LLM với engine
> Extract chưa đủ tập, BoN theo k và k > 3 chưa chạy, KB11 chỉ có số tổng hợp, không có số PRISMA
> từng bước. Bản arXiv có link GitHub, tác giả liên hệ và khai báo dùng AI. Còn lại: link ẩn danh
> (ICSME), CRediT và tài trợ (JSS). Máy không có TeX Live thì `dong_bo.sh` dùng Tectonic
> (`TECTONIC=/đường/dẫn/tectonic ./dong_bo.sh`). Bảng dưới là danh sách gốc, giữ để biết việc cần
> làm nếu muốn thay các giới hạn đó bằng kết quả thật.

Mỗi chỗ dưới đây đã có ô [SẼ VIẾT SAU] đúng vị trí trong bài. Trước khi nộp phải xóa hết: `grep -n 'sevietsau{' */main.tex shared/*.tex`.

### Thiếu kết quả thí nghiệm

| Chỗ trong bài | Vì sao chưa viết được | Cần làm |
|---|---|---|
| Mục 4.5, cạnh số công bố 438 | P4b (chấm lại đầu ra đã công bố dưới cổng của nhóm) mới chạy trên mẫu 300/1.099 bài | Chạy P4b đủ tập ở hai cổng strict và lenient, thêm bảng đối chiếu |
| Mục 9.1, sau bảng Extract | Lượt `extract_v5` của nhánh C và Acand chỉ có 112/441 bài (OpenRouter lỗi HTTP 400 ở 328 lời gọi) | Chạy lại 328 bài (ước tính dưới $1), viết so sánh C − Acand cho Extract |
| Mục 9 (ngân sách vòng lặp) | Log BoN của lượt Full chưa có trong bản sao dữ liệu | Chạy `budget_ablation.py` cho BoN; nếu kịp thì chạy CFL, BoN với k = 5 và 10 trên tập 271 bài |
| Mục 9 (model khác) | Repo chỉ có số tổng hợp `kb7_results.json`; thư mục `runs/kb7_*` còn ở máy chạy | Khôi phục `runs/kb7_*`, chạy `kb7_table.py` và `summarize.py`, viết so sánh ghép cặp theo từng model |
| Phụ lục A (chỉ JSS, arXiv) | Số PRISMA N1 đến N5 và ngày tìm chưa có | Xuất số thật từ nhật ký tìm kiếm ACM, IEEE, Scopus. Không điền số ước lượng |
| Phụ lục B (chỉ JSS, arXiv) | Các lượt `kb7_*`, `extract_v5`, `fair_noRM_*`, `fmt_*`, `pilot_extended` còn ở ngoài repo | Khôi phục vào `restep_work/runs/`, chạy lại 4 script, xác nhận số khớp |

### Cần nhóm quyết định hoặc điền thông tin

| Chỗ | Nơi |
|---|---|
| Link kho dữ liệu: DOI Zenodo (arXiv, JSS), link ẩn danh anonymous.4open.science (ICSME) | cả 3 |
| Khai báo dùng AI theo mẫu của từng nơi (IEEE, arXiv, Elsevier) | cả 3 |
| Cách viết tên tác giả dạng ASCII cho form, giảng viên có đứng tên không, người endorse cs.SE | arXiv |
| Email tác giả liên hệ, thứ tự tác giả chốt, CRediT cho từng người, tài trợ (Acknowledgements) | JSS |

## Lưu ý khi nộp

- Không nộp ICSME và JSS cùng lúc. Lộ trình đề xuất (xem `Paper/submission/README.md`): ICSME ngày 26/02/2027 trước, nếu bị từ chối (thông báo 25/05/2027) thì sửa rồi nộp JSS.
- Bản ICSME gần chạm giới hạn: thân bài hết ở trang 10. Khi thay các ô [SẼ VIẾT SAU] bằng nội dung thật, dựng lại và kiểm tra nhãn `endofbody` trong `icsme2027/main.aux`, số thứ hai phải ≤ 10.
- JSS đang ở 36 trang, đúng mức khuyến khích. Nếu thêm nội dung thì cần rút phần khác hoặc giải thích độ dài trong thư xin đăng.
- Tóm tắt dài đúng 250 từ. Nếu sửa tóm tắt, đếm lại để không vượt giới hạn của JSS.

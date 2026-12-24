# Trả lời góp ý của giảng viên

Nguồn góp ý: bản đánh giá lần 2 ngày 15/12/2026, thông báo hoàn thiện kết quả nghiên cứu đối với các nhóm Khoa học, và bản góp ý lần 3 (`GopY_NhomKHMT01_ReStep.docx`, 23/12/2026). Trạng thái tính đến ngày 23/12/2026.

## 1. Bảng trả lời góp ý lần 2 (15/12/2026)

| Góp ý | Nhóm đã làm | Ở đâu | Trạng thái |
|---|---|---|---|
| Đồng bộ các phiên bản tài liệu | Sửa 13 ô lệch trong bản tiếng Việt theo script; sửa số tương ứng trong tiểu luận và bản tiếng Anh. Mỗi sản phẩm còn một bản, bản cũ vào `Archive/` | `make_tables.py --strict` báo 0 ô lệch | Xong |
| Nội dung thực nghiệm chưa thực hiện (KB11) | Bỏ bảng dự phóng. Chạy thật GPT-4o, Llama 3.3 70B trên 200 bài Move, nhánh Acand và C; khôi phục lượt thăm dò Sonnet 5.5 kèm bảng chỉ gồm câu đọc được | Tiểu luận 5.8.8; bài báo 9.12; tóm tắt ở mục 2 | Xong phần đã chạy; phần chưa chạy ở mục 3 |
| Ảnh hưởng của guava và các commit | CI theo cụm commit; bỏ 1, 3, 5 commit góp nhiều nhất; bỏ lần lượt từng dự án | Tiểu luận 5.8.9; bài báo 9.8; `commit_analysis.py` | Xong |
| Tính hợp lệ của cơ chế đánh giá | Chạy lời giải developer qua cổng ba lần; đếm bài giao ước không biểu diễn được; tập 271 bài kiểm chứng được (`Evidence/VERIFIABLE_271.txt`); hai phản ví dụ cho engine | Tiểu luận 5.2, 5.5, 5.6, 4.6.3 | Xong |
| PDF có đủ tài liệu tham khảo | Dựng lại: 68 mục ở tiểu luận (63 chuyên ngành + 5 nền), 63 ở bài báo (gồm Macedo et al. và Hasan & Lwowski) | `Report/`, `Paper/` | Xong |
| Viết C0–C2 thành phát hiện | Viết lại đóng góp theo kết quả đo | Tiểu luận 1.3; bài báo mục 1 | Xong |
| Tách RQ1 | RQ1a (số công bố) và RQ1b (oracle chấp nhận gì) | Tiểu luận 1.2 | Xong |
| Đưa chi phí vào RQ3 | Số lời gọi mỗi bài và mỗi lời giải đạt (ngoài guava: 7,7 so với 9,5) | Tiểu luận 5.7; bài báo 9.5 | Xong |
| Mở rộng phần triết lý khoa học | Viết lại | Tiểu luận 1.4 | Xong |
| Thêm ít nhất một model | Ba model thêm trên 200 bài Move: GPT-4o, Llama 3.3 70B (trong pipeline) và Sonnet 5.5 (thăm dò ngoài pipeline) | Tiểu luận 5.8.8 | Xong, phạm vi 200 bài Move |
| Xóa đường dẫn máy cá nhân | Đã xóa trong tệp hiện tại. Lịch sử git cũ vẫn còn | `Evidence/DATA_AVAILABILITY.md` | Một phần |
| Thời điểm tìm tài liệu, số bài từng bước lọc | Không có nhật ký, nên ghi rõ là không ghi nhận | `Reference/README.md`; tiểu luận 2.1 | Nêu là giới hạn |
| Hoàn thành engine Extract kết hợp LLM | Thí nghiệm bổ sung, xong 112/441 bài hợp lệ, 1 lỗi hạ tầng, 328 lỗi HTTP 400. Bài không dùng kết quả này | Mục 3 | Đang làm |
| DOI Zenodo | Chưa tạo | – | Chưa |
| Thư gửi tác giả SWE-Refactor | Đã soạn nháp | `Archive/tai_lieu_qua_trinh/EMAIL_DRAFTS.md` | Nhóm trưởng gửi |
| Người chấm thứ ba; oracle hành vi trên 271 bài | Đưa vào kế hoạch có mốc thời gian | `Research/README.md` | Chưa |

## 2. Giải trình về bảng KB11 ngày 09/12/2026 và trạng thái hiện tại

1. **Các con số được sinh ra bằng cách nào:** Các khoảng số trong bảng KB11 của bản 09/12/2026 (Qwen2.5-Coder-7B, GPT-4o, o3-mini) nằm trong tệp `kb7_projection.json`. Đây là các khoảng **dự phóng do nhóm tự đặt ra trước khi chạy** để minh họa các kịch bản có thể xảy ra khi trình bày báo cáo tiến độ lần 3 (25/11/2026); không có bất kỳ lượt chạy LLM hay tệp `results.jsonl` nào sinh ra các số này.
2. **Vì sao slide tiến độ và bản 09/12 ghi là kết quả thật:** Ở commit `c65e96c` (08/12/2026), khi hợp nhất báo cáo cuối, tệp `kb7_projection.json` bị đổi tên thành `kb7_results.json` và ghi nhầm chú thích là "kết quả thật chạy trên máy thuê". Từ đó slide tiến độ lần 4 và bản PDF tiểu luận ngày 09/12 sao chép lại bảng mà không kiểm tra sự tồn tại của dữ liệu từng bài (`results.jsonl`). Khi nhóm tự phát hiện lỗi ngày 14/12 (`f67d522`), nhóm đã đổi lại nhãn dự phóng, rồi ngày 20/12 (`0874601`) thay bằng số chạy thật. Các tệp slide tiến độ lần 3, lần 4 và `Archive/` ngày cũ đã được khôi phục nguyên bản từ Git kèm trang đính chính ở đầu slide.
3. **Nhóm đã đổi quy trình kiểm tra ra sao:** (a) Thêm kiểm thử tự động trong `Code/restep_pilot/tests/test_models.py` cấm tồn tại tệp dự phóng tự xưng là kết quả; (b) mọi bảng KB11 chỉ được sinh trực tiếp từ `results.jsonl` bằng `Code/restep_work/kb11_table.py`, không sửa tay; (c) bắt buộc chạy `bash Code/replay.sh` (đối chiếu 4 báo cáo), `make_tables.py --strict` (0 ô lệch), `Report/src/ghep.py` và `pytest`, đồng thời dựng lại toàn bộ PDF/PPTX trong một lần trước khi gắn tag.

**Trạng thái KB11 hiện tại (198 bài Move hợp lệ ở cả 4 model):** gồm `gpt-4o-mini` (đối chiếu), `GPT-4o`, `Llama 3.3 70B` (chạy trong pipeline) và `Sonnet 5.5` (**thăm dò**, câu trả lời tạo ngoài pipeline, không lưu tham số sinh). Do bộ đọc của mã gốc SWE-Refactor lấy 3 khối cuối khi tách theo dấu `####`, nhánh Acand có 15/198 câu gpt-4o-mini, 52/198 câu GPT-4o, 139/198 câu Llama và 21/198 câu Sonnet không đọc được; **64/77 bài C thắng với Llama rơi vào câu không đọc được**. Nhóm đã bổ sung bảng chỉ gồm các câu đọc được (`gpt-4o-mini`: 36 vs 70 trên 183; `GPT-4o`: 25 vs 65 trên 146; `Llama`: 5 vs 17 trên 59; `Sonnet 5.5`: 77 vs 78 trên 177) và giới hạn kết luận theo bảng đó.

## 3. Thí nghiệm bổ sung và kế hoạch

| Thực nghiệm | Hiện trạng | Còn thiếu | Kế hoạch |
|---|---|---|---|
| Engine Extract, nhánh C và Acand | 112/441 bài hợp lệ, 1 lỗi hạ tầng | 328 bài mỗi nhánh (lỗi HTTP 400) | Giai đoạn 1 (`25/12/2026 – 10/01/2027`) |
| Chấm lại 159 câu KB11 bằng bộ đọc đã sửa | Đã lưu đầu ra thô của GPT-4o và Llama | Sửa bộ đọc, chấm tới bậc RM trước rồi build | Giai đoạn 1 (`25/12/2026 – 10/01/2027`) |
| KB11 đủ 431 bài Move, thêm nhánh A, chạy lại Sonnet | 200 bài, nhánh Acand và C | 231 bài, nhánh A; tham số và log thô cho Sonnet | Giai đoạn 2 (`11/01/2027 – 25/01/2027`) |
| BoN dưới giao ước mở rộng | Chưa chạy | 431 bài | Giai đoạn 2 (`11/01/2027 – 25/01/2027`) |
| Siết điều kiện engine theo 2 phản ví dụ | Có 2 phản ví dụ chạy thật, chưa sửa | Từ chối nâng field không `final` có lời gọi; cảnh báo khởi tạo tĩnh lớp đích; chạy lại C, D, Z | Giai đoạn 1 (`25/12/2026 – 10/01/2027`) |

## 4. Bảng trả lời góp ý lần 3 (`GopY_NhomKHMT01_ReStep.docx`, 23/12/2026)

| TT | Góp ý | Cách nhóm đã xử lý |
|---|---|---|
| 1 | Sonnet 5.5 nhất quán mọi bản | Khôi phục `kb11_sonnet55` & `kb11_sonnet55_rm`, đưa vào mọi bản tài liệu, bảng, slide và README kèm nhãn **thăm dò** (tạo ngoài pipeline, không lưu tham số) |
| 2 | Slide tiến độ lần 3, 4 và Archive ngày cũ | Khôi phục `lan_3.pptx`, `lan_4.pptx` từ `c65e96c` và chèn trang đính chính ở đầu mỗi tệp; khôi phục `en_2026-12-08/` từ `c65e96c` (PDF từ `f6daaef`) và `submission_2026-12-14/` từ `e3d616d` |
| 3 | Giải trình 3 ý về bảng KB11 ngày 09/12 | Đã bổ sung đủ 3 ý tại mục 2 trên và tiểu luận mục 5.8.8 |
| 4 | Bảng KB11 chỉ gồm câu đọc được + nêu 64/77 Llama | Đã thêm vào `kb11_table.py`, tiểu luận 5.8.8 (Bảng 5.13j–5.13k), bài báo 9.12 (Bảng 18), bản tiếng Việt và slide 14 |
| 5 | Mệnh đề 3 điều kiện (v) khởi tạo tĩnh + phản ví dụ 2 | Đã thêm điều kiện (v) và phản ví dụ `twice` + `Target static {}` vào `phan_vi_du_field_lift.py`, tiểu luận 4.6.2–4.6.3, bài báo 6.1 và slide 6, 15, 16 |
| 6 | Danh sách 271 bài kiểm chứng được | Đã thêm `Evidence/VERIFIABLE_271.txt`, `Code/restep_work/verifiable_subset.py`, dẫn chiếu ở `Evidence/README.md`, `REPRODUCE.md`, phụ lục tiểu luận/bài báo |
| 7 | Mã sha256 đăng ký trước và nhật ký sau 01/12 | Đã ghi rõ bản băm `6976bac0...` là bản tiền-commit trước commit gốc `55aa83a` (kèm sha256 của `55aa83a`); bổ sung nhật ký 20/12 (KB11, commit analysis) và 23/12 là ngoài đăng ký |
| 8 | Dựng lại toàn bộ PDF/PPTX trong một lần + gắn tag | Đã dựng lại cả 5 PDF và cập nhật PPTX trong một lượt, kiểm chứng tự động và gắn tag `IT5440-FINAL-20261223` |
| 4.x | Đối chiếu bộ đọc đầu ra với mã gốc SWE-Refactor + 2 trích dẫn mới | Đối chiếu `SWE-Refactor/code/llm_refactoring.py` (dòng 456–467, 534–563): lỗi tách `#{26}` lấy 3 khối cuối nằm ngay trong mã gốc (loại 147/200 Llama, 67/200 GPT-4o, nhiều hơn `harness.py`). Đã đọc và trích Macedo et al. (`arXiv:2403.17214`) và Hasan & Lwowski (`arXiv:2611.03377`) |
| 3.x | Các câu chữ, số liệu lẻ (`7.7/9.5`, `112/441`, `tms-linhnguyen`, `Presentation/README`, `README`) | Đã sửa đủ 10/10 mục; `tms-linhnguyen` là tài khoản GitHub công việc của Nguyễn Thu Tươi (20261230M) |

## 5. Chỉnh sửa sau bản nộp (25/12/2026)

Bản nộp ngày 23/12/2026 là commit `486c89b`. Ngày 25/12/2026, tag `IT5440-FINAL-20261223` được dời sang commit chứa các sửa đổi dưới đây. Không số liệu nào thay đổi, và ba bản PDF bài báo giữ nguyên.

| Chỗ sửa | Nội dung |
|---|---|
| `Code/experiments/phan_vi_du_field_lift.py` | Tự tìm JDK ở `JAVA_HOME`, `PATH` và Homebrew; báo rõ khi thiếu JDK thay vì dừng với lỗi khó hiểu |
| Slide bảo vệ, trang 14 và 15 (PPTX, PDF) | Tiêu đề bị hiển thị màu đen trên nền đỏ, đổi về màu trắng như các trang khác |
| Tiểu luận 5.8.8 | Nêu tỷ lệ đọc được 59/198 của Llama trước Bảng 5.13i, tức trước con số +38,4 |
| Tiểu luận, Tóm tắt | Sửa câu về lỗi của bộ đọc đầu ra cho rõ nghĩa |
| `AI_USAGE.md` | Sửa số test từ 50 thành 45 theo `pytest`; ghi lần rà soát này |

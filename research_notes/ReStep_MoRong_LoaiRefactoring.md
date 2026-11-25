# ReStep: mở rộng engine sang các loại refactoring khác ngoài Move Method

*Ghi chú nghiên cứu, 18/11/2026. Trạng thái: đề xuất, chưa cài đặt.*

## 0. Tóm tắt

- Engine hiện tại (`sd_move`, `restep_pilot/engine.py`) chỉ làm **Move** và **Move & Rename** (`ENGINE_TYPES`, `restep_pilot/arms.py:35`). Với Extract và Inline, ReStep đi đường dự phòng (gần bằng nhánh A). Bảng 2: C = 86 so với A = 84 ở Extract, C = A = 9 ở Inline.
- Phần dùng lại được: cách tách *LLM quyết định / engine thực thi*, bộ phân tích `jsrc`, harness, thang kiểm tra L0–L3 và khung hoán đổi A/B/C/D/Z.
- **Bản thân việc làm engine cho Extract hay Inline không phải điểm mới.** EM-Assist đã làm Extract (LLM gợi ý, IntelliJ thực thi), MM-assist đã làm Move, và RefactoringMirror áp lại refactoring bằng engine của IDE.
- Điểm mới phải nằm ở **phép đo**: chưa thấy công trình nào *hoán đổi* quyết định và thực thi trên nhiều loại refactoring để xem nút thắt nằm ở đâu theo từng loại. Mục 3 nêu các đóng góp ứng viên, kèm mức độ tự tin về tính mới.

> ⚠️ Các khẳng định "chưa ai làm" dưới đây dựa trên một vòng tìm kiếm nhanh (mục 6), **chưa phải khảo sát hệ thống**. Cần chạy hết checklist ở mục 6.3 trước khi viết vào paper.

---

## 1. Từng loại cần quyết định gì, cần thực thi gì

| Loại (số bài) | LLM quyết định | Engine phải làm | Hiện tại (Bảng 2, C) | Khả thi |
|---|---|---|---|---|
| Move, Move & Rename (431) | Lớp đích, tên mới | `sd_move` (đã có) | 174 + 4 | Đã làm |
| **Inline (71)** | Gần như không có: benchmark đã cho method cần inline và nơi inline | Thay lời gọi bằng thân method: gán tham số, đổi tên biến trùng, xử lý `return`, xóa method | 9 | **Cao, dễ nhất** |
| **Extract (441)** | Đoạn câu lệnh cần tách + tên method mới (+ có thay các đoạn trùng hay không) | Extract Method kinh điển: tham số là biến dùng trong đoạn nhưng khai báo trước đó, giá trị trả về là biến được gán trong đoạn và dùng sau đó; chặn `break`/`continue`/`return` thoát ra ngoài đoạn | 86 | **Trung bình**, nhiều bài nhất |
| Extract & Move (142) | Đoạn + tên + lớp đích | Engine Extract rồi `sd_move` | 3 | Thấp: RM chỉ nhận ra loại này với recall 0,701 |
| Move & Inline (14) | Lớp đích | `sd_move` + engine Inline | 0 | Không đáng làm (n quá nhỏ) |

## 2. Số liệu đo nhanh trên `pure_refactoring_data.json`

*Heuristic so khớp ở mức chuỗi, chỉ dùng để ước lượng; cần đo lại bằng AST trước khi đưa vào paper.*

### 2.1. Inline (71 bài)

| Đặc điểm | Số bài |
|---|---|
| Thân method chỉ có ≤ 1 câu lệnh | 52 |
| 2–3 câu lệnh | 8 |
| Dài hơn | 11 |
| Có ≤ 1 `return` | 67 |
| Method được gọi ở > 1 chỗ trong file | 50 |
| Được gọi ở đúng 1 chỗ | 20 |

Phần lớn là dạng engine xử lý chắc chắn được. Nếu gọi ở nhiều chỗ thì engine phải inline tất cả lời gọi rồi mới xóa method. Mức lợi tối đa: khoảng +60 bài, tức khoảng +5 điểm % trên toàn benchmark.

### 2.2. Extract (441 bài)

| Đặc điểm | Số bài |
|---|---|
| Đoạn developer tách nằm liền mạch trong method gốc | 138 |
| Không liền mạch | 83 |
| **Không có câu lệnh nào trùng nguyên văn** giữa method mới và method gốc (developer sửa hoặc tham số hóa khi tách) | 210 |
| Method mới được gọi > 1 lần trong file sau refactor (developer thay luôn các đoạn trùng) | 145/221 |
| Method mới trả về giá trị / `void` | 138 / 83 |

Đã có từ RQ2: biết đúng đoạn cần tách thì B đạt 145/436, nhưng **khoảng 67% vẫn trượt**, nên lỗi thực thi vẫn lớn và engine có chỗ để giúp.

Khó về kỹ thuật: `jsrc` chỉ tách token, không có thông tin kiểu. Engine phải lấy được kiểu biến cục bộ (vướng với `var`, tham số lambda, biến trong `for` dạng `:`) và tự phân tích luồng dữ liệu. Nên dùng JavaParser (có symbol solver) hoặc Eclipse JDT chạy headless.

---

## 3. Đóng góp ứng viên (điểm mới)

Xếp theo mức độ tự tin là chưa ai làm.

### N1. Luật phân rã nút thắt theo loại refactoring — *tự tin cao*

**Câu hỏi:** Với mỗi loại refactoring, thất bại của LLM chủ yếu đến từ *quyết định* hay từ *thực thi*?

- Hiện mới đo cho Move: S(C) − S(A) = +0,368, S(B) − S(A) ≈ 0, nghĩa là nút thắt là thực thi.
- RQ2 đã gợi ý Extract khác hẳn: B − A = +14,3 điểm % (p < 1e-10), nghĩa là quyết định quan trọng.
- Chạy đủ ma trận A/B/C/D/Z cho **Move, Extract, Inline** thì có bức tranh *theo loại* đầu tiên: phần nào của mỗi loại nên giao cho LLM, phần nào nên giao cho công cụ.

**Vì sao mới:** EM-Assist, MM-assist, CoRenameAgent và RefactoringMirror đều *giả định* phép tách có lợi, và mỗi công cụ chỉ làm một loại. CodeTaste có oracle chọn kế hoạch nhưng không thay phần thực thi bằng công cụ tất định. MANTRA chỉ cắt bỏ từng agent. Theo tìm kiếm của mình, chưa có ai hoán đổi *cả hai chiều* trên *nhiều loại* trong cùng một benchmark và cùng một cổng chấm.

**Câu viết vào paper (nháp):** *"We present the first cross-type decomposition of LLM refactoring failures into decision and execution error, using symmetric oracle swaps on 3 refactoring types."*

### N2. "Lượng quyết định" dự báo lợi ích của engine — *tự tin trung bình–cao*

Ba loại có lượng quyết định khác nhau rõ:

| Loại | Không gian quyết định |
|---|---|
| Inline | ≈ 0 (benchmark đã cho đủ) |
| Move | Chọn 1 trong k lớp (+ tên) |
| Extract | Chọn đoạn con (O(n²) cách) + tên + có thay đoạn trùng không |

**Giả thuyết tiền đăng ký (H-new):** lợi ích của engine, S(C) − S(A), *giảm* khi lượng quyết định tăng; lợi ích của oracle quyết định, S(B) − S(A), *tăng* khi lượng quyết định tăng.

Nếu đúng, đây là một nguyên tắc thiết kế tổng quát: khi nào nên dùng engine, khi nào nên đầu tư cho LLM ra quyết định. Nếu sai, đó cũng là kết quả đáng báo cáo. Ba điểm dữ liệu thì mỏng, nên muốn chắc hơn thì tách Extract theo độ dài method hoặc theo số ứng viên để có nhiều mức hơn.

### N3. Tính biểu diễn được của giao ước, mở rộng sang Extract — *tự tin trung bình*

Paper đã có phép đo này cho Move: giao ước static-delegate không biểu diễn được một phần quyết định của developer (mục 3.2). Với Extract, con số 210/441 bài "không trùng nguyên văn" gợi ý rằng **nhiều Extract của developer không phải phép tách thuần túy**, dù benchmark gắn nhãn "pure" (RefactoringMiner cho phép thay thế có ánh xạ).

Đóng góp: đo xem bao nhiêu phần trăm Extract của developer *có thể* tái tạo bằng phép tách nguyên văn; đây là trần của mọi engine tất định. Sau đó tách AS thành "không khớp vì chọn khác" và "không khớp vì engine không được phép biểu diễn", như đã làm cho Move.

**Cần kiểm:** con số 210 có thể bị thổi phồng do heuristic chuẩn hóa câu lệnh. Đo lại bằng ánh xạ câu lệnh của RefactoringMiner (`purityCheckResultList`, `diffSourceCodeSet`).

### N4. Extract có thay đoạn trùng như một quyết định riêng — *tự tin thấp–trung bình*

145/221 method mới được gọi nhiều lần: developer tách *và* gộp các đoạn trùng. EM-Assist và các công cụ tách thường chỉ thay đoạn được chọn. Có thể tách quyết định thành hai phần: (a) đoạn nào, (b) thay ở những chỗ trùng nào. Rồi đo xem phần (b) đóng góp bao nhiêu vào AS.

**Rủi ro:** JDeodorant và các công trình về refactor đoạn mã trùng (clone refactoring) đã làm phần "gộp trùng" bằng phân tích tĩnh. Điểm mới chỉ còn ở việc *đo* phần này trong khung hoán đổi, nên yếu hơn N1–N3.

### N5. Inline: ca "không có quyết định" làm đối chứng tự nhiên — *tự tin trung bình*

Theo tìm kiếm, chưa có công cụ LLM nào chuyên cho Inline; MANTRA chỉ báo Inline như một loại trong nhiều loại. Nhưng **làm engine Inline tự nó không mới**: mọi IDE đều có. Giá trị nằm ở chỗ Inline là **ca đối chứng**: không có quyết định nên S(B) ≈ S(A) và mọi lợi ích đều đến từ engine. Nó neo một đầu của đường cong trong N2.

### Những gì KHÔNG mới (đừng nhận)

- "Lần đầu dùng LLM + engine tất định cho Extract": đã có EM-Assist (2024) và nghiên cứu so sánh LLM mã nguồn mở cho Extract (arXiv 2510.26480).
- "Lần đầu cho Move": đã có MM-assist (ICSME 2025). Paper đã ghi nhận đúng.
- "Engine tốt hơn LLM tự viết mã": RefactoringMirror đã cho thấy áp lại bằng engine an toàn hơn.

---

## 4. Kế hoạch

| Bước | Việc | Ước lượng | Đầu ra |
|---|---|---|---|
| 1 | Engine Inline bằng `jsrc` (thân ≤ 3 câu lệnh, ≤ 1 `return`; inline mọi lời gọi; đổi tên biến trùng) | 1–2 ngày | `engine.inline()`, tỷ lệ áp dụng được trên 71 bài |
| 2 | Chạy A/B/C/D/Z cho Inline ở cổng rm, rồi build | 0,5 ngày | Điểm dữ liệu "quyết định ≈ 0" cho N2/N5 |
| 3 | Đo lại tính biểu diễn được của Extract bằng ánh xạ của RM | 1 ngày | Trần của engine Extract (N3) |
| 4 | Engine Extract dạng dễ: đoạn liền mạch, ≤ 1 giá trị trả về, không có lệnh nhảy thoát ra ngoài; dùng JavaParser để lấy kiểu | 4–6 ngày | `engine.extract()`, tỷ lệ áp dụng được (giống P3 cho Move) |
| 5 | Nhánh C cho Extract: LLM trả JSON `{start_line, end_line, new_name, replace_duplicates}`, engine thực thi, vòng kiểm tra ≤ 3 | 1–2 ngày | |
| 6 | **Tiền đăng ký** H-new và các phép so sánh mới **trước** khi chạy đầy đủ | 0,5 ngày | Cập nhật `PREREGISTRATION.md` |
| 7 | Chạy đầy đủ 441 + 71 bài, McNemar + Holm, Wilson | 2–3 ngày máy | Bảng mới cho RQ2/RQ3 |

**Bỏ qua:** Extract & Move (cổng RM yếu, gần 0 ở mọi nhánh) và Move & Inline (n = 14). Ghi vào mục Hạn chế.

**Cần sửa luôn khi mở rộng:** vòng kiểm tra trong vòng hiện không cân bằng giữa các nhánh (A/B: V = 0; C/Z: V = 3; D: 0). Nếu không sửa, so sánh C với B ở loại mới sẽ bị lẫn đúng như ở Move. Đề xuất thêm nhánh B+V (B có vòng kiểm tra 3 lần) và D+V.

## 5. Rủi ro

- **N2 chỉ có 3 điểm**, nên reviewer sẽ nói là chưa đủ để gọi là "luật". Giảm rủi ro bằng cách phân tầng trong từng loại (Extract theo độ dài đoạn, Move theo số ứng viên).
- **Engine Extract có thể đạt tỷ lệ áp dụng thấp** vì `jsrc` không có kiểu. Nếu dưới khoảng 40% thì lợi ích sẽ chìm trong đường dự phòng; khi đó báo cáo kết quả trên tập con áp dụng được, ghi rõ là phân tích có điều kiện.
- **Cổng test yếu:** chỉ 366/1.099 bài có test chạy qua method mục tiêu. Mọi khẳng định về "đúng" phải đi kèm AS và câu nói rõ giới hạn này.
- **Đụng hàng:** có thể có công trình 2026 vừa ra mà vòng tìm kiếm nhanh chưa thấy. Xem mục 6.3.

## 6. Công trình liên quan đã kiểm (vòng tìm kiếm nhanh, 18/11/2026)

### 6.1. Đã có (phải trích dẫn và phân biệt)

- **EM-Assist / Together We Go Further** (Pomian et al., FSE 2024 demo; arXiv 2401.15298, 2405.20551): LLM gợi ý Extract Method, IntelliJ lọc và thực thi. 57,4% gợi ý thô của LLM không hợp lệ. Recall top-5 53,4% so với 39,4% của JExtract. *Không hoán đổi, không đo đóng góp của phép tách.*
- **MM-assist** (Batole et al., ICSME 2025; arXiv 2503.20934): tương tự cho Move. Tới 80% gợi ý của LLM là ảo giác. Recall cải thiện 1,7 lần.
- **RefactoringMirror**: LLM refactor tự do, phát hiện rồi áp lại bằng engine IntelliJ.
- **MANTRA** (arXiv 2503.14340): multi-agent + RAG, có Inline trong các loại. Ablation chỉ là bỏ từng agent (mất 40,7–61,9%), không phải hoán đổi oracle.
- **CodeTaste**: có oracle chọn kế hoạch (alignment 20,6%), nhưng phần thực thi vẫn do LLM làm.
- **Automated Extract Method Refactoring with Open-Source LLMs: A Comparative Study** (arXiv 2510.26480): so sánh LLM cho Extract. *Cần đọc kỹ, chưa kiểm phần phương pháp.*
- **SWE-Refactor** (arXiv 2602.03712): benchmark đang dùng.

### 6.2. Chưa tìm thấy

- Phép hoán đổi quyết định/thực thi đối xứng (oracle cho quyết định, engine cho thực thi) trên **nhiều loại** refactoring.
- Công cụ LLM chuyên cho Inline Method.
- Phép đo tính biểu diễn được của giao ước engine so với refactoring của developer cho Extract.

### 6.3. Checklist trước khi khẳng định "chưa ai làm"

- [ ] Đọc đầy đủ arXiv 2510.26480 (Extract + LLM mã nguồn mở).
- [ ] Đọc phần ablation của CodeTaste và MANTRA, xác nhận không có thay phần thực thi bằng công cụ.
- [ ] Tìm thêm: "oracle substitution" / "counterfactual" / "error attribution" + "refactoring" + LLM; các bài ICSE/FSE/ASE/ICSME 2026.
- [ ] Tìm trong code repair: các nghiên cứu thay oracle định vị lỗi (paper đã trích SWE-bench + oracle file) để chắc phép hoán đổi *hai chiều* chưa có ở mảng gần.
- [ ] Hỏi nhóm của Dig (Colorado) xem có bản mở rộng EM/MM-assist đo phép tách hay không (họ đang dạy môn về đúng chủ đề này).

## Nguồn

- [Together We Go Further: LLMs and IDE Static Analysis for Extract Method Refactoring (arXiv 2401.15298)](https://arxiv.org/abs/2401.15298v1)
- [EM-Assist: Safe Automated ExtractMethod Refactoring with LLMs (arXiv 2405.20551)](https://arxiv.org/html/2405.20551v1)
- [EM-Assist, FSE 2024 Demonstrations](https://2024.esec-fse.org/details/fse-2024-demonstrations/8/EM-Assist-Safe-automated-ExtractMethod-refactoring-with-LLMs)
- [Leveraging LLMs, IDEs, and Semantic Embeddings for Automated Move Method Refactoring (arXiv 2503.20934)](https://arxiv.org/abs/2503.20934)
- [MANTRA (arXiv 2503.14340)](https://arxiv.org/html/2503.14340v2)
- [Automated Extract Method Refactoring with Open-Source LLMs: A Comparative Study (arXiv 2510.26480)](https://arxiv.org/html/2510.26480v1)
- [CodeTaste](https://codetaste.logicstar.ai)
- [SWE-Refactor (arXiv 2602.03712)](https://arxiv.org/html/2602.03712v1)
- [Evaluating LLMs Driven Java Code Refactoring from a Developer's Perspective (ICSE 2026 LLM4Code)](https://conf.researchr.org/details/icse-2026/llm4code-2026-papers/22/Evaluating-LLMs-Driven-Java-Code-Refactoring-from-a-Developer-s-Perspective)

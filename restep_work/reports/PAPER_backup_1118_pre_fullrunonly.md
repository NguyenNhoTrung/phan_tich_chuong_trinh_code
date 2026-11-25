# SWE-Refactor thực sự đo gì? Tách quyết định, thực thi và hiệu ứng oracle trong refactoring bằng LLM

*What Does SWE-Refactor Measure? Disentangling Decision, Execution, and Oracle Effects in LLM-Based Refactoring*

> **Bản nháp cho môn học, 18/11/2026.** **Nguyên tắc số liệu:** mọi con số kết quả trong bài đều lấy từ lượt chạy thật của chúng tôi (`restep_work/runs/*`, `restep_work/p1*`, `restep_work/runs/p4b`). Không dùng số tự báo cáo của paper gốc, cờ "success" trong file Zenodo hay dữ liệu rebuttal của tác giả làm kết quả, và không có ô ước lượng/quy đổi. Đầu ra đã công bố của các baseline chỉ được dùng làm *đầu vào* để chấm lại bằng harness của chúng tôi (P4b).
>
> **Trạng thái 18/11, 03:00 UTC:** Đã có BoN trên Full (H4), đủ 7 nhánh cho giao ước mở rộng, pilot 200 bài × 3 lần chạy cho cả hai giao ước (mục 8.7), và kết quả chấm lại strict + lenient cho đầu ra simple, RAG, multi-agent và agent đã công bố (P4b). **Còn đang chạy:** P1 trên đủ 1.099 bài (đã có 494/1.099, số trong mục 3.4 là số tạm) và bước chấm P4b cuối của `run_rest.sh`. Chi phí API tổng: ~$26,6.

---

## Tóm tắt

SWE-Refactor là benchmark 1.099 refactoring mức method lấy từ 18 dự án Java. Chúng tôi xây dựng lại harness chấm theo đúng mô tả của paper gốc (RefactoringMiner phát hiện đúng loại refactoring, build và chạy test của dự án), rồi đặt ba câu hỏi: oracle chấp nhận điều gì, LLM thất bại ở khâu *quyết định* hay khâu *thực thi*, và các lời giải "thành công" có đúng với quyết định của developer không. Mọi số trong bài là số đo bằng harness của chúng tôi; với các baseline đã công bố, chúng tôi chấm lại chính đầu ra lưu trên Zenodo thay vì dùng số tự báo cáo.

**(1) Kiểm toán oracle.**
- Dưới cổng build + test (strict), simple prompt GPT-4o-mini chạy lại với nguyên văn prompt đã lưu đạt **116/1.099 (10,6%)**; dưới cổng bỏ test (lenient) đạt **326/1.099 (29,7%)**.
- Chấm lại đầu ra simple prompt đã công bố trên Zenodo: strict **191/1.099 = 17,4%**, lenient **386/1.099 = 35,1%**. Cổng build đổi kết quả gấp 2–2,8 lần, lớn hơn chênh lệch giữa các phương pháp.
- Chấm lại đầu ra RAG, multi-agent (GPT-4o-mini) và agent (GPT-4o) đã công bố: strict **44 / 74 / 104**, lenient **109 / 182 / 212** trên 1.099 (cận dưới, vì một phần đầu ra không dựng lại được thành file hoàn chỉnh).
- Chạy chính commit của developer qua cổng strict: chỉ **48,7%** qua (236/485 bài xác định được, số tạm trên 494/1.099 bài đã chạy; mẫu 100 trước đó: 47,3%), tức khoảng một nửa benchmark không giải được "đúng như developer".

**(2) Thí nghiệm hoán đổi** (đổi người quyết định giữa LLM và developer, người thực thi giữa LLM và engine tất định):
- Thay bên thực thi bằng engine nâng tỷ lệ thành công trên Move từ 4,7% lên 41,6%.
- Đưa đúng quyết định của developer cho LLM nhưng để LLM tự viết mã không cải thiện Move (4,4%) dưới giao ước gốc. Khi giao ước cho phép biểu diễn quyết định đó, cùng nhánh này tăng lên 31,9% (mục 8.4): một phần của "lỗi thực thi" là do giao ước.

**(3) ReStep** (LLM chỉ quyết định, engine thực thi, kiểm tra theo bước) đạt **276/1.099**, hơn simple prompt **+14,7 điểm %** (McNemar p < 1e-4), hơn vòng phản hồi compiler **+10,9 điểm %** và hơn Best-of-N (≈ 2 lời gọi/bài) **+10,2 điểm %**, cùng model. Chấm lại các đầu ra đã công bố bằng cùng harness, ReStep cũng cao hơn: strict 276 so với 191 (simple), 104 (agent GPT-4o), 74 (multi-agent), 44 (RAG); lenient **497/1.099 = 45,2%** (Wilson 42,3–48,2%) so với 35,1% của simple (McNemar +229/−117, p = 1,8·10⁻⁹) và 16,6% của multi-agent (cận dưới). ReStep chỉ dùng khoảng 1 lời gọi LLM mỗi bài. Trên pilot 200 bài chạy 3 lần, ReStep hơn A và CFL ở cả 3 lần (mục 8.7).

**(4) Lách oracle.** 142/169 bài ReStep thắng thuộc nhóm Move mà developer chuyển method **trong cùng file**, điều giao ước của benchmark không biểu diễn được. Ở nhóm này oracle chấp nhận *bất kỳ* lớp đích nào ở file khác, nên Aligned Success (thành công **và** khớp quyết định developer) bằng 0. Trên mọi phương pháp, kể cả đầu ra đã công bố khi chấm lại, Aligned Success dưới cổng strict chỉ bằng **5–16%** số thành công.

**(5) Nới giao ước.** Khi cho phép đích là kiểu lồng hoặc kiểu cùng file, việc thực thi chính quyết định của developer tăng từ 6,3% lên **50,0%**. Khi đó ReStep và heuristic ngang nhau về thành công chính thức (212 so với 201, p = 0,24), nhưng Aligned Success của ReStep cao gấp ba lần (146 so với 42, p < 1e-20): giá trị của LLM chỉ lộ ra khi oracle cho phép làm đúng.

Chúng tôi kết luận metric chính thức của SWE-Refactor chủ yếu đo khả năng *thực thi*, và đo cả *khả năng lách giao ước*; nó không đo việc đưa ra *đúng* refactoring. Chúng tôi đề xuất ba sửa đổi cho benchmark.

---

## 1. Giới thiệu

Các benchmark refactoring bằng LLM thường chấm theo hai điều kiện: một công cụ phát hiện refactoring (RefactoringMiner) nhận ra đúng loại thao tác, và dự án vẫn build và qua test. Cách chấm này ngầm giả định rằng *qua cổng* nghĩa là *refactoring đúng*. SWE-Refactor [1] là benchmark lớn nhất theo kiểu này cho Java mức method, và thất bại của LLM trên benchmark này tập trung ở Move Method.

Câu hỏi tự nhiên là: LLM thất bại vì *chọn sai* (lớp đích, đoạn mã cần extract) hay vì *viết sai mã* cho một lựa chọn đúng? Các nghiên cứu trước trả lời bằng phân loại lỗi thủ công [3, 5], vốn chủ quan. Chúng tôi **đo trực tiếp** bằng thí nghiệm hoán đổi phản thực tế: trên cùng một instance, lần lượt thay người quyết định (LLM ↔ developer) và người thực thi (LLM ↔ engine tất định), cộng thêm một nhánh không dùng LLM.

Trong lúc dựng harness, chúng tôi gặp ba hiện tượng làm thay đổi cách đọc mọi con số trên benchmark:
1. Kết quả phụ thuộc mạnh vào cổng build: cùng một đầu ra, bỏ test làm số thành công tăng 2–2,8 lần.
2. Giao ước đầu ra của prompt không biểu diễn được quyết định của developer ở 74% bài Move, nhưng oracle vẫn chấm "thành công" cho lời giải khác hoàn toàn.
3. Lời giải của chính developer không phải lúc nào cũng qua được cổng.

**Đóng góp:**
- **C0: kiểm toán oracle.** Chạy lại, chấm lại đầu ra đã công bố dưới hai cổng, đo trần khả thi dưới giao ước (mục 3, RQ1).
- **C1: quy kết lỗi bằng hoán đổi** với năm nhánh A/B/C/D/Z (mục 4, RQ2).
- **C2: ReStep**, LLM chỉ quyết định, engine thực thi, cùng các baseline công bằng: ứng viên giống hệt (Acand) và vòng phản hồi compiler (CFL) (mục 5, RQ3).
- **C3: Aligned Success**, áp lên mọi đầu ra đã công bố (mục 6, RQ4).

---

## 2. Bối cảnh

**SWE-Refactor.** 1.099 instance gồm Extract Method 441, Move Method 410, Extract And Move 142, Inline 71, Move And Rename 21, Move And Inline 14. Mỗi instance có mã trước refactoring, mã của developer sau refactoring, lệnh build và JDK.

Với Move, prompt bắt buộc đầu ra gồm ba khối: đường dẫn file đích, method chuyển đi dưới dạng `public static`, và method gốc gọi sang lớp đích (giao ước *static-delegate*). Harness chèn method vào trước dấu `}` cuối của file đích và **từ chối file đích trùng file nguồn**.

**Đầu ra đã công bố [1].** Zenodo v4 lưu đầu ra của simple prompt GPT-4o-mini (876 bài), RAG GPT-4o-mini (702), multi-agent GPT-4o-mini (697, chỉ 10/18 dự án) và agent GPT-4o (1.087). Chúng tôi không dùng số thành công do paper tự báo cáo; thay vào đó, các đầu ra này được chấm lại bằng harness của chúng tôi (mục 8.2, Bảng 2c).

---

## 3. Kiểm toán oracle (RQ1)

### 3.1. Harness tái lập

Harness của chúng tôi làm đúng như mô tả trong mục 3.2 của paper:
- Ghép đầu ra vào repository ở commit trước refactoring.
- RefactoringMiner phải phát hiện đúng loại.
- Chạy `compileCommand` của benchmark (build + test) với đúng JDK.

Lỗi hạ tầng (mạng, khóa cache, timeout do quá tải) được nhận diện từ log và chạy lại tối đa 3 lần. Sau 3 lần mà vẫn lỗi hạ tầng thì loại khỏi so sánh: dưới 1% mỗi nhánh. Cổng phụ **lenient** bỏ test, và nếu build đỏ thì tắt dần checkstyle/spotless. Với Gradle, đây đúng là chuỗi lệnh trong `compile_experiment.py:40` của code công bố.

### 3.2. Cổng build quyết định con số

Mọi số dưới đây đo bằng harness của chúng tôi trên toàn bộ 1.099 bài (bài không có đầu ra tính là thất bại).

| Simple prompt GPT-4o-mini | Cổng strict (build + test) | Cổng lenient (bỏ test, tắt style check) |
|---|---|---|
| Chạy lại, nguyên văn prompt đã lưu (A) | **116 (10,6%; Wilson 8,9–12,5%)** | **326 (29,7%; Wilson 27,0–32,4%)** |
| Đầu ra Zenodo của paper, chấm lại (876 bài có đầu ra) | 191 (17,4%; Wilson 15,3–19,7%) | 386 (35,1%; Wilson 32,4–38,0%) |

- Nới từ strict sang lenient làm số thành công tăng 2,8 lần với A và 2,0 lần với đầu ra công bố: chọn cổng ảnh hưởng mạnh hơn chọn phương pháp.
- Dưới cùng cổng, đầu ra công bố qua nhiều hơn đầu ra chạy lại (strict 191 so với 116; lenient 386 so với 326, McNemar +127 / −67, p = 2·10⁻⁵). Đầu ra của chúng tôi giống đầu ra công bố ở mức trung vị similarity 0,95; phần chênh nằm ở những khác biệt nhỏ trong mã LLM sinh ra.

**Code công bố.** Đọc `compile_experiment.py` trên Zenodo: hàm `compile_project` chạy `./gradlew clean build -x test`, rồi lần lượt thử lại với `-x checkstyleMain`, `-x spotlessJavaCheck`, `-x enforceRules`, `-x spotlessJava`; lệnh Maven chỉ còn ở dạng bị comment. Cổng lenient của chúng tôi dùng đúng chuỗi lệnh Gradle này. Vì không xác định được lệnh đã dùng thực tế, chúng tôi báo cáo cả hai cổng cho mọi phương pháp.

### 3.3. Giao ước không biểu diễn được quyết định của developer

- **308/410 bài Move (75%)** là developer chuyển method sang một kiểu nằm **trong cùng file** (lớp lồng hoặc lớp bao ngoài). Giao ước static-delegate cấm file đích trùng file nguồn, nên không phương pháp nào làm đúng ý developer được.
- Kiểm tra precondition của engine trên lớp đích của developer: 313/431 khả thi về mặt cơ học. Tuy vậy, lớp đó chỉ nằm trong tập ứng viên hợp lệ theo giao ước ở **67/431** bài.

### 3.4. Lời giải của developer qua cổng (P1)

Chạy chính commit của developer qua cổng strict trên mẫu 100 bài: **44/100 qua**; 7 bài lỗi hạ tầng ở mọi lần chạy, nên trên 93 bài xác định được tỷ lệ là **47,3% (Wilson 95%: 37,5–57,4%)**.

**Chạy trên đủ 1.099 bài, mỗi bài build 3 lần (số tạm, 494/1.099 bài, 18/11).** 236/485 bài xác định được qua cổng: **48,7% (Wilson 44,2–53,1%)**, khớp với mẫu 100. 9 bài lỗi hạ tầng ở mọi lần chạy; 18 bài flaky (kết quả khác nhau giữa 3 lần build); 106 bài RefactoringMiner không nhận ra đúng loại ngay trên commit của developer.

| Nhóm | Qua / xác định được |
|---|---|
| Extract Method | 154/232 |
| Move Method | 43/114 |
| Extract And Move Method | 2/77 |
| Inline Method | 31/43 |
| Move And Rename Method | 6/10 |
| Move And Inline Method | 0/9 |
| Dự án qua 0%: checkstyle, commons-lang, pmd, junit5, shardingsphere-elasticjob | 0/160 |

Bốn dự án checkstyle, commons-lang, pmd và junit5 (và 1 bài shardingsphere-elasticjob đã chạy) không có bài nào qua. Như vậy khoảng một nửa benchmark không thể giải "đúng như developer" dưới chính cổng của nó.

**Trả lời RQ1.** Oracle chấp nhận lời giải khác quyết định của developer. Kết quả phụ thuộc mạnh vào cổng build: cùng một đầu ra, bỏ test và style check làm số thành công tăng 2–2,8 lần. Trần của benchmark dưới giao ước gốc thấp hơn nhiều so với 100%.

---

## 4. Thiết kế hoán đổi (RQ2)

| Nhánh | Ai quyết định | Ai thực thi | Vai trò |
|---|---|---|---|
| **A** | LLM | LLM | Simple prompt của paper, nguyên văn prompt đã lưu |
| Acand | LLM (có danh sách ứng viên) | LLM | Cân bằng thông tin với C |
| **B** | Developer | LLM | LLM có thực thi được khi quyết định đã đúng? |
| **C** | LLM | Engine | **ReStep** |
| **D** | Developer | Engine | Trần engine (chẩn đoán) |
| **Z** | Heuristic (top-1 bộ xếp hạng) | Engine | Baseline không dùng LLM |
| CFL | LLM | LLM + phản hồi compiler (≤ 3 vòng) | Baseline vòng lặp |
| BoN | LLM (nhiều mẫu) | LLM | Baseline lấy mẫu: sinh nhiều lời giải, lấy lời giải đầu tiên qua thang kiểm tra (ngân sách ≤ 3) |

B và D dùng đáp án nên **chỉ để chẩn đoán**, không phải phương pháp cạnh tranh.

---

## 5. ReStep

**Nguyên lý:** LLM chỉ chọn trong tập ứng viên đã kiểm tra precondition và trả về JSON (`ranking`, `new_name`). Engine tất định thực thi. Mỗi bước qua thang kiểm tra: parse → cấu trúc → RefactoringMiner → build + test.

- **Ứng viên:** lớp xuất hiện trong kiểu tham số, kiểu field, kiểu được truy cập trong thân method, kiểu trả về, lớp cùng package. Lọc bằng precondition của engine, xếp hạng bằng heuristic.
- **Engine static-delegate:** sao chép method vào lớp đích thành `public static`; nếu dùng thành viên instance thì thêm tham số `self` và viết lại `this`; nâng truy cập chỉ-đọc tới thành viên `private` thành tham số; bổ sung import; thay thân method gốc bằng lời gọi delegate.
- **Dự phòng:** khi engine không áp dụng được, hoặc với các loại refactoring chưa có engine (Extract, Inline), ReStep dùng đầu ra của LLM, đi qua cùng thang kiểm tra.
- **Giao ước mở rộng:** cho phép đích là kiểu lồng hoặc kiểu bao ngoài trong cùng file. Tên kiểu đọc từ vỏ `class X { … }` của khối mã.

Tỷ lệ đường đi (1.099 bài): engine 346, dự phòng 85, không có engine cho loại đó 668.

---

## 6. Aligned Success (C3)

| Loại | Điều kiện "khớp developer" |
|---|---|
| Move, Move And Rename | Cùng file **và** cùng kiểu đích (kể cả kiểu lồng) |
| Extract | Jaccard giữa tập câu lệnh bị extract và tập developer extract ≥ 0,8 |
| Extract And Move | Cùng lớp đích **và** Jaccard ≥ 0,8 |
| Inline | Chưa cài (SiteMatch), tính AS = 0. **AS là cận dưới** |

**Aligned Success (AS)** = thành công chính thức **và** khớp developer. Metric tính được trên mọi đầu ra, kể cả đầu ra đã công bố, mà không cần gọi LLM.

---

## 7. Thiết lập thực nghiệm

- **Dữ liệu:** toàn bộ 1.099 instance (Zenodo v4) cho mọi kết quả chính. Riêng phần phương sai (mục 8.7) dùng pilot 200 bài phân tầng theo loại (37 bài mỗi tầng) và 85 bài Move cho giao ước mở rộng.
- **Model:** `gpt-4o-mini-2024-07-18` qua OpenRouter, temperature 0. Full chạy một lần; pilot chạy 3 lần (rep 0–2).
  - 4 instance hibernate-orm có prompt khoảng 130k token theo ước tính của OpenRouter (113k token thật), vượt giới hạn 128k của OpenRouter. Với các bài này, chúng tôi cắt khối "Project Structure", giữ các file gần file nguồn nhất.
- **Ngân sách:** ReStep ≤ 3 lần xác minh; CFL ≤ 3 vòng phản hồi; BoN ≤ 3 mẫu. Số lời gọi LLM trung bình mỗi instance (Full, giao ước gốc): A 1,00; C 1,04; CFL 1,96; BoN 1,99; D, Z 0.
- **Thống kê:** McNemar chính xác trên cặp, hiệu chỉnh Holm, khoảng tin cậy Wilson 95%.
- **Tiền đăng ký:** kế hoạch và mọi thay đổi sau ngày chốt ghi trong `PREREGISTRATION.md` (mục 9).
- **Chi phí:** tổng chi phí API cho toàn bộ thực nghiệm khoảng **$26,6**.
- **Kiểm tra tuần tự = song song (Cổng 0):** chạy D và Z (không gọi LLM) trên 20 bài theo hai chế độ. **Không đạt:** 35/40 cặp khớp, 5 cặp khác (mục 10).

---

## 8. Kết quả

### 8.1. RQ2: Quy kết lỗi bằng hoán đổi

**Bảng 1.** Tỷ lệ thành công (cổng strict) trên 429 bài Move có đủ các nhánh (427 với giao ước mở rộng).

| | A: LLM–LLM | B: Dev–LLM | **C: LLM–Engine** | D: Dev–Engine | Z: Heuristic–Engine |
|---|---|---|---|---|---|
| S(·), giao ước gốc | 0,047 | 0,044 | **0,415** | 0,063 | 0,459 |
| S(·), giao ước mở rộng | 0,171 | 0,319 | **0,496** | 0,504 | 0,471 |

| Đại lượng | Gốc | Mở rộng | Diễn giải |
|---|---|---|---|
| Lợi ích engine, S(C) − S(A) | **+0,368** | **+0,325** | Thực thi là nút thắt ở cả hai giao ước |
| Lợi ích quyết định hoàn hảo khi LLM tự viết mã, S(B) − S(A) | −0,002 | **+0,148** | Ở giao ước gốc, biết đáp án không giúp vì đáp án không biểu diễn được; ở giao ước mở rộng thì giúp rõ rệt |
| Lỗi thực thi thuần của LLM, 1 − S(B) | 0,956 | 0,681 | |
| Chi phí quyết định của LLM, S(D) − S(C) | −0,352 | +0,008 | Gốc: âm vì giao ước không biểu diễn được quyết định của developer (mục 3.3). Mở rộng: LLM chọn gần bằng developer |
| Giá trị LLM so với heuristic, S(C) − S(Z) | −0,044 (p = 0,013) | +0,026 (p = 0,24) | Theo metric chính thức, LLM không hơn heuristic |

**Với Extract Method**, nhánh B đã sửa prompt (xem PREREGISTRATION, mục 9) đạt **145/436 = 33,3% (Wilson 95%: 29,0–37,8%)**, so với A 83/436 = 19,0% trên cùng các bài (McNemar B thắng 78 / thua 16, p < 1e-10; 5 bài bị loại vì lỗi hạ tầng sau 3 lần chạy). AS của B trên Extract là 45 (B cũ: 6). Khác với Move, ở Extract việc *biết đoạn cần extract* giúp LLM rõ rệt.

**Trả lời RQ2.**
- Với Move: thất bại chủ yếu do thực thi (S(C) ≫ S(A) ở cả hai giao ước). Dưới giao ước gốc, S(B) ≈ S(A) khiến lỗi trông như *hoàn toàn* do thực thi; giao ước mở rộng cho thấy khi quyết định đúng được phép biểu diễn, chỉ riêng việc biết quyết định đó đã lấp gần một nửa khoảng cách A → C (S(B) − S(A) = +0,148 so với S(C) − S(A) = +0,325). Đây vẫn là kịch bản A trong đề xuất, nhưng ở mức yếu hơn.
- Với Extract: quyết định đóng góp đáng kể (S(B) ≈ 2 × S(A)).

### 8.2. RQ3: Hiệu quả của ReStep

**Bảng 2.** Kết quả trên 1.099 bài, cổng strict (build + test).

| Phương pháp | Thành công | % | Extract | Move | Extract & Move | Inline | Move & Rename | AS |
|---|---|---|---|---|---|---|---|---|
| A: simple prompt (tái lập) | 116 | 10,6 | 84 | 20 | 3 | 9 | 0 | 19 |
| Acand | – | – | – | 76 | – | – | 2 | 9 |
| CFL (phản hồi compiler) | 157 | 14,3 | 88 | 56 | 3 | 9 | 1 | 20 |
| BoN (≤ 3 mẫu) | 166 | 15,2 | 123 | 22 | 7 | 11 | 3 | 24 |
| Z (0-LLM, chỉ Move) | – | – | – | 197 | – | – | 0 | 5 |
| **C: ReStep** | **276** | **25,1** | 86 | **174** | 3 | 9 | 4 | **28** |
| *B: Dev–LLM (chẩn đoán)* | *54 → 174* | *15,9* | *25 → 145* | *18* | *3* | *7* | *1* | *24 → 63* |
| *D: Dev–Engine (chẩn đoán)* | – | – | – | *22* | – | – | *5* | *26* |

**Bảng 3.** So sánh ghép cặp (McNemar, Holm).

| So sánh | n | Thắng / thua | Δ (điểm %) | p |
|---|---|---|---|---|
| C vs A | 1.089 | +169 / −9 | **+14,7** | < 1e-4 |
| C vs CFL | 1.095 | +136 / −17 | **+10,9** | < 1e-4 |
| C vs BoN | 1.090 | +178 / −67 | **+10,2** | < 1e-4 |
| BoN vs A | 1.092 | +79 / −29 | +4,6 | < 1e-4 |
| CFL vs A | 1.098 | +44 / −3 | +3,7 | < 1e-4 |
| C vs Acand (Move) | 429 | +116 / −16 | **+23,3** | < 1e-4 |
| Acand vs A (Move) | 430 | +70 / −12 | +13,5 | < 1e-4 |
| C vs Z (Move) | 429 | +17 / −36 | −4,4 | 0,013 |

ReStep hơn A, CFL và BoN rõ rệt khi chỉ dùng thêm 0,04 lời gọi LLM mỗi instance (CFL và BoN dùng gần gấp đôi). BoN mạnh nhất ở Extract (123 so với 86 của C, vì ReStep chưa có engine cho Extract và đi đường dự phòng ≈ A), nhưng gần như không giúp Move (22 so với 20 của A, 174 của C): lấy thêm mẫu không sửa được lỗi thực thi của LLM ở Move. Lợi thế của ReStep so với Acand cho thấy phần cải thiện **không** đến từ thông tin ứng viên: cùng danh sách ứng viên, LLM tự viết mã chỉ đạt 18%, còn engine đạt 42%.

**So với đầu ra đã công bố, chấm lại dưới cùng harness (P4b, toàn bộ 1.099 instance).** Dưới cổng lenient, ReStep đạt **497/1.099 = 45,2% (Wilson 42,3–48,2%)**, so với đầu ra simple-prompt của paper chấm lại 386/1.099 = 35,1% (McNemar +229 / −117, p = 1,8·10⁻⁹) và A tái lập 326/1.099 = 29,7% (McNemar +182 / −10, p < 1e-40). Nới từ cổng strict sang lenient làm A tăng 2,8 lần (10,6% → 29,7%) nhưng ReStep chỉ tăng 1,8 lần (25,1% → 45,2%): mã do engine sinh ít trượt test hơn mã do LLM viết. ReStep chỉ dùng ~1 lời gọi LLM mỗi bài.

**Bảng 2c.** Chấm lại mọi đầu ra đã công bố bằng harness của chúng tôi (P4b, 1.099 bài; bài không có đầu ra hoặc không dựng lại được tính là thất bại).

| Phương pháp | Có đầu ra | Không dựng lại được | **Strict** | **Lenient** | C vs · (strict) | C vs · (lenient) |
|---|---|---|---|---|---|---|
| simple GPT-4o-mini | 876 | 0 | 191 (17,4%) | 386 (35,1%) | +178 / −93, p = 3·10⁻⁷ | +229 / −117, p = 2·10⁻⁹ |
| RAG GPT-4o-mini | 702 | 217 | 44 (4,0%) | 109 (9,9%) | +258 / −26 | +432 / −44 |
| multi-agent GPT-4o-mini | 697 | 185 | 74 (6,7%) | 182 (16,6%) | +237 / −35 | +381 / −66 |
| agent GPT-4o | 1.087 | 388 | 104 (9,5%) | 212 (19,3%) | +241 / −70 | +385 / −101 |
| **ReStep (C)** | 1.095 | 0 | **276 (25,1%)** | **497 (45,2%)** | | |

Mọi so sánh RAG, multi-agent, agent đều có p < 1e-20. Số của ba phương pháp này là **cận dưới**: đầu ra lưu trên Zenodo thường thiếu mã method trong log, bị lược `// ...` hoặc thiếu package, nên không ghép lại được thành file hoàn chỉnh. Ngay cả khi coi mọi bài không dựng lại được là thành công, multi-agent dưới cổng lenient cũng chỉ đạt tối đa 182 + 185 = 367 (vẫn tính 402 bài của 8 dự án không có dữ liệu là thất bại), thấp hơn 497 của ReStep. Tuy vậy, trên riêng 697 bài có dữ liệu multi-agent thì ReStep đạt 281 dưới cổng lenient, nằm giữa cận dưới 182 và cận trên 367, nên chưa kết luận được trên tập này. Riêng Move, cả RAG lẫn multi-agent đều đạt 0 ở cả hai cổng.

**Trả lời RQ3.** Dưới cùng cổng và cùng model, ReStep gấp 2,4 lần simple prompt, 1,8 lần vòng phản hồi compiler và 1,7 lần Best-of-N. Khi chấm lại bằng cùng harness, ReStep cũng hơn mọi đầu ra đã công bố, gồm cả agent GPT-4o (với đầu ra công bố, đây là so sánh với cận dưới). Phần lớn cải thiện tập trung ở Move (mục 8.3).

### 8.3. RQ4: Lách oracle và Aligned Success

**Bảng 4.** Tách Move theo vị trí đích của developer (giao ước gốc).

| Nhánh | Không phải Move (662) | Move cùng file (315) | Move khác file (113) |
|---|---|---|---|
| A | 96 (AS 16) | 12 (AS 0) | 8 (AS 3) |
| CFL | 100 (AS 16) | 47 (AS 0) | 10 (AS 4) |
| BoN | 141 (AS 19) | 13 (AS 0) | 12 (AS 5) |
| Z | – | 153 (AS 0) | 44 (AS 5) |
| **C** | 98 (AS 16) | **152 (AS 0)** | **26 (AS 12)** |
| D | – | 0 | 27 (AS 26) |

- **142/169 bài C thắng A thuộc nhóm "Move cùng file"**, nơi AS = 0 với *mọi* phương pháp. Oracle chấp nhận việc chuyển method sang một lớp ở file khác, dù developer giữ method trong cùng file.
- **Trên Move khác file**, nơi so sánh có ý nghĩa: C hơn A **+15,9 điểm %** (+24/−6, p = 0,0014) với AS **12 so với 3**. C hơn Acand +8,8 điểm % (p = 0,031).
- Z qua nhiều hơn C (44 so với 26) nhưng AS chỉ 5 so với 12: **heuristic thắng metric chính thức, LLM thắng về độ khớp với developer.** Trên 429 cặp Move, AS của C hơn Z +8/−1 (McNemar p = 0,039, chưa hiệu chỉnh); số bài nhỏ nên đây là bằng chứng yếu.

**Bảng 5.** AS trên mọi phương pháp, chấm bằng harness của chúng tôi (P4b, 1.099 bài, cổng strict; lenient trong ngoặc).

| Phương pháp | Thành công strict | AS strict | AS / thành công | AS lenient |
|---|---|---|---|---|
| simple GPT-4o-mini (đầu ra công bố) | 191 | 24 | 13% | 34 / 386 |
| RAG GPT-4o-mini (đầu ra công bố) | 44 | 2 | 5% | 6 / 109 |
| multi-agent GPT-4o-mini (đầu ra công bố) | 74 | 8 | 11% | 20 / 182 |
| agent GPT-4o (đầu ra công bố) | 104 | 12 | 12% | 23 / 212 |
| A: simple prompt (tái lập) | 116 | 19 | 16% | 37 / 326 |
| CFL | 157 | 20 | 13% | – |
| BoN | 166 | 24 | 14% | – |
| **C: ReStep** | **276** | **28** | 10% | **49 / 497** |

Extract And Move có AS = 0 ở mọi phương pháp. Tỷ lệ AS / thành công của ReStep (10%) tương đương các phương pháp khác. Tính trên số lần thử thì AS của ReStep cao nhất (28 so với 2–24), nhưng chênh lệch nhỏ: trong các nhánh tự chạy, chỉ C vs A có p < 0,05 (+12/−3, p = 0,035; sau Holm không còn ý nghĩa).

**Trả lời RQ4.** Chỉ 5–16% số thành công của bất kỳ phương pháp nào khớp với quyết định của developer. Metric chính thức thưởng cho việc lách giao ước.

### 8.4. Nới giao ước: khi oracle cho phép làm đúng

**Bảng 6.** 431 bài Move, giao ước gốc so với giao ước mở rộng (cho phép đích là kiểu lồng hoặc cùng file).

| Nhánh | Gốc: thành công | Gốc: AS | **Mở rộng: thành công** | **Mở rộng: AS** |
|---|---|---|---|---|
| D: Dev–Engine | 27 (6,3%) | 26 | **215 (50,0%)** | **215** |
| Z: Heuristic–Engine | 197 | 5 | 201 (46,9%) | 42 |
| **C: ReStep** | 178 | 12 | **212 (49,5%)** | **146** |
| Acand: LLM có ứng viên, tự viết mã | 78 | 9 | 164 (38,1%) | 110 |
| B: Dev–LLM | 19 | 18 | 136 (31,6%) | 128 |
| CFL | 57 | 4 | 136 (31,8%) | 65 |
| A: simple prompt | 20 | 3 | **73 (17,0%)** | **46** |

Mẫu số giao ước mở rộng sau khi loại lỗi hạ tầng: D 430, Z 429, C 428, Acand 430, B 430, CFL 428, A 429. (Bản trước dùng D 409, Z 408; lượt chạy lại INFRA đã gỡ phần lớn số bài bị loại.) BoN không chạy ở giao ước mở rộng trên Full.

Thêm vào đó, bộ xếp hạng ứng viên có Recall@1 tăng từ 0,10 lên 0,20 và Recall@5 từ 0,17 lên 0,66.

Khi giao ước biểu diễn được quyết định của developer, D tăng gấp 8 lần. Thành công kiểu "lách" (Z) giữ nguyên số lượng, nhưng AS của Z tăng từ 5 lên 42. Điều này xác nhận giao ước gốc, chứ không phải độ khó của bài, là thứ chặn lời giải đúng.

Dưới giao ước mở rộng:
- **Thành công chính thức:** C và Z ngang nhau (212/428 so với 201/429; ghép cặp n = 428, C +42 / −31, p = 0,24). Ở giao ước gốc, Z hơn C có ý nghĩa (−4,4 điểm %, p = 0,013); khoảng cách này biến mất.
- **AS:** C hơn Z rất rõ: 146 so với 42 (ghép cặp +117 / −13, p ≈ 4·10⁻²²). Đây là bằng chứng mạnh nhất trong bài rằng LLM chọn lớp đích *đúng ý developer* tốt hơn heuristic, điều mà metric chính thức không thấy được.
- **C so với A:** +152 / −13 về thành công (Δ = +32,6 điểm %), +118 / −18 về AS (Δ = +23,4 điểm %), cả hai p < 1e-4.
- **C so với Acand (H1 ở giao ước mở rộng):** +74 / −26 về thành công (Δ = +11,2 điểm %, p < 1e-4), +78 / −42 về AS (Δ = +8,4 điểm %, p = 0,0013). Lợi ích của engine vẫn còn khi cùng danh sách ứng viên, nhưng nhỏ hơn một nửa so với giao ước gốc (+23,3).
- **C so với CFL:** +97 / −21 (Δ = +17,8 điểm %), AS +104 / −23, cả hai p < 1e-4. CFL chỉ thêm thành công so với A (+63 / −0) chứ không thêm AS đáng kể (65 so với 46).
- **B (Dev–LLM):** khi giao ước cho phép, đưa quyết định của developer cho LLM nâng thành công từ 73 lên 136 (+94 / −31) và AS từ 46 lên 128. AS của B (128) gần bằng C (146), nhưng thành công thấp hơn nhiều (136 so với 212): biết đáp án giúp LLM chọn đúng, còn việc *viết mã* cho đúng vẫn là nút thắt.
- AS của C tập trung ở nhóm Move cùng file (142/146). Ở nhóm khác file, AS của C giảm từ 12 (giao ước gốc) xuống 4 dù số thành công giữ nguyên 26: khi được phép, LLM chuyển sang chọn kiểu lồng hoặc kiểu cùng file ngay cả ở những bài developer chuyển sang file khác.

### 8.5. RQ5: Chi phí

| Nhánh | Lời gọi LLM / instance | Thành công | Lời gọi / thành công |
|---|---|---|---|
| A | 1,00 | 116 | 9,4 |
| CFL | 1,96 | 157 | 13,6 |
| BoN | 1,99 | 166 | 13,1 |
| **C** | **1,04** | **276** | **4,1** |
| Z, D | 0 | – | 0 |

Toàn bộ thực nghiệm tốn khoảng **$26,6** API: 8 nhánh × 1.099 bài ở giao ước gốc (gồm BoN), 7 nhánh × 431 bài ở giao ước mở rộng, các lượt chẩn đoán, và pilot 200 bài × 3 lần × 2 giao ước. Chi phí chính là thời gian build + test (3–25 phút mỗi lần chấm, tùy dự án).

### 8.6. Đối chiếu với giả thuyết đã đăng ký và mục tiêu đề xuất

**Bảng 7.** Giả thuyết H1–H5 (`PREREGISTRATION.md`, mục 1), Full 1.099, giao ước gốc, metric official.

| Mã | Phép so sánh | Kết quả | Kết luận |
|---|---|---|---|
| H1 | C vs Acand (Move) | Gốc: +23,3 điểm %; mở rộng: +11,2 điểm %; cả hai p < 1e-4. Pilot: 3/3 lần ở giao ước gốc, 0/3 lần ở giao ước mở rộng | Ủng hộ trên Full; ở giao ước mở rộng hiệu ứng nhỏ hơn và pilot 85 bài không đủ để thấy |
| H2 | Acand − A so với C − Acand (Move) | Gốc: +13,5 < +23,3. Mở rộng: +21,2 > +11,2 | Ủng hộ ở giao ước gốc, **đảo chiều** ở giao ước mở rộng: khi được phép chọn kiểu cùng file, danh sách ứng viên giúp LLM nhiều hơn engine |
| H3 | B − A so với C − Acand | Move: −0,2 < +23,4. Extract: B − A = +14,3 (p < 1e-10) | Không bác bỏ theo tiêu chí, nhưng chỉ đúng hẳn với Move: ở Extract, quyết định đúng giúp rõ rệt |
| H4 | C vs CFL, C vs BoN | CFL: +10,9 điểm %; BoN: +10,2 điểm %; cả hai p < 1e-4. Pilot 3 lần: C > CFL có ý nghĩa ở 3/3 lần, C > BoN ở 1/3 lần | Ủng hộ trên Full. Ở pilot, lợi thế so với BoN ổn định về hướng nhưng nhỏ so với cỡ mẫu |
| H5 | C vs Z, official và AS (Move) | Official: −4,4 (p = 0,013). AS: +8/−1 (p = 0,039) | Không bác bỏ theo tiêu chí đã chốt, nhưng giá trị của LLM chỉ thấy ở AS |

**Bảng 8.** Mục tiêu đặt ra trong đề xuất (trước khi kiểm toán oracle).

| Mục tiêu | Kết quả | Đạt? |
|---|---|---|
| ReStep + GPT-4o-mini ≥ 620/1.099 | Strict 276. Lenient 497 (Wilson 42,3–48,2% = 465–530) | **Không** |
| ReStep riêng Move ≥ 218/410 | Strict 174 | **Không** |
| Z (0 LLM) trên Move ≥ 109/410 | 197 | Đạt về số, nhưng 153 bài thuộc nhóm Move cùng file (AS = 0) |
| ReStep + Qwen 14B ≥ mức simple prompt GPT-4o-mini | Không chạy | **Chưa kiểm** |

Các mục tiêu này được đặt trước khi kiểm toán oracle, khi giả định con số thành công của benchmark ổn định qua cổng build. Mục 3.2 cho thấy giả định đó sai: dưới cổng strict, chính simple prompt chỉ đạt 116. Vì vậy so sánh có ý nghĩa là so sánh ghép cặp dưới cùng cổng (Bảng 3) và so với đầu ra công bố chấm lại (Bảng 2c). Ngay cả dưới cổng lenient, ReStep vẫn chưa đạt mục tiêu 620; so với đầu ra công bố chấm lại, ReStep cao nhất ở cả hai cổng.

### 8.7. Phương sai qua các lần chạy (pilot 200 × 3)

Pilot gồm 200 bài phân tầng theo loại (giao ước gốc, 8 nhánh) và 85 bài Move (giao ước mở rộng). Mỗi nhánh dùng LLM chạy 3 lần (rep 0–2). D và Z không dùng LLM nên giống hệt nhau qua các lần chạy.

**Bảng 9.** Tỷ lệ thành công chính thức, trung bình (min–max) qua 3 lần chạy.

| Nhánh | Gốc, 200 bài | Mở rộng, 85 bài Move | AS mở rộng (số bài) |
|---|---|---|---|
| A | 7,2% (6,5–8,5) | 11,0% (8,2–14,1) | 4 / 2 / 5 |
| Acand (Move) | 12,6% (10,7–15,3) | 27,5% (26,2–28,2) | 16 / 12 / 14 |
| B | 10,9% (10,6–11,1) | 24,6% (22,6–26,2) | 19 / 19 / 21 |
| CFL | 9,6% (7,6–11,1) | 22,6% (20,2–25,0) | 7 / 5 / 10 |
| BoN | 11,5% (9,1–13,2) | 23,4% (22,4–24,1) | 11 / 14 / 12 |
| **C: ReStep** | **17,0% (16,1–17,6)** | **29,9% (28,6–31,0)** | **12 / 13 / 14** |
| Z (0-LLM) | 37,6% trên 85 bài Move | 38,8% | 6 |
| D (chẩn đoán) | 11,9% trên 84 bài Move | 34,5% | 29 |

Số pilot thấp hơn Full vì pilot phân tầng đều theo loại, gồm nhiều bài Extract And Move và Move And Inline, là hai loại hầu như không nhánh nào qua.

**Bảng 10.** Số lần (trên 3) mà so sánh ghép cặp có p < 0,05 (McNemar, chưa hiệu chỉnh).

| So sánh | Gốc, official | Mở rộng, official | Mở rộng, AS |
|---|---|---|---|
| C > A | **3/3** (p ≤ 0,0014) | **3/3** | **3/3** |
| C > CFL | **3/3** | 0/3 | 1/3 |
| C > BoN | 1/3 | 0/3 | 0/3 |
| C > Acand | **3/3** | 0/3 (Δ 0 đến +3,6) | 0/3 |
| C vs Z | Z hơn 1/3 (cả 3 lần cùng chiều Z > C) | Z hơn 2/3 | C hơn 1/3 (cả 3 lần cùng chiều C > Z) |

- **Phương sai giữa các lần chạy nhỏ so với hiệu ứng chính.** Ở giao ước gốc, C dao động 16,1–17,6%, còn khoảng cách ghép cặp C − A là 9,0–10,7 điểm %. Trên 200 bài, thứ hạng C > {BoN, B, CFL} > A giữ nguyên ở cả 3 lần.
- **Hướng của mọi so sánh trùng với Full.** Các so sánh không có ý nghĩa ở pilot (C vs BoN, các so sánh ở giao ước mở rộng) đều cùng chiều với kết quả Full, và chỉ thiếu cỡ mẫu (n = 83–85).
- **Ngoại lệ:** ở pilot mở rộng, Z hơn C về thành công chính thức ở 2/3 lần chạy (p = 0,02; 0,04), trong khi trên Full mở rộng thì C ≈ Z (p = 0,24). Về AS thì C luôn hơn Z, giống Full.

---

## 9. Thảo luận

1. **Metric chính thức đo thực thi, không đo quyết định.** Với Move dưới giao ước gốc, thay bên thực thi tạo ra gần như toàn bộ cải thiện; thay bên quyết định không tạo ra gì. Khi giao ước cho phép biểu diễn quyết định của developer, quyết định đúng mới bắt đầu có giá trị (B − A = +14,7 điểm %), nhưng lợi ích engine vẫn lớn gấp đôi (+32,5). Một engine tất định đơn giản cộng heuristic, không dùng LLM, đã vượt mọi phương pháp dùng LLM tự viết mã trên Move, kể cả Best-of-N và các đầu ra đã công bố khi chấm lại.
2. **Giao ước đầu ra là một phần của oracle.** 75% bài Move không thể làm đúng ý developer dưới giao ước static-delegate khác file, nhưng vẫn được chấm "thành công" nếu chuyển đi đâu đó. Mọi so sánh trên Move cần báo cáo tách "cùng file / khác file", hoặc dùng giao ước mở rộng.
3. **Cổng build quyết định thứ hạng.** Chênh lệch giữa cổng strict và cổng lenient lớn hơn chênh lệch giữa các phương pháp. Số trên benchmark phải đi kèm lệnh build chính xác.
4. **Khuyến nghị cho benchmark:**
   - (i) chạy lời giải developer qua cổng và loại các bài không qua;
   - (ii) dùng giao ước biểu diễn được mọi quyết định của developer;
   - (iii) báo cáo Aligned Success cạnh success chính thức;
   - (iv) công bố lệnh build cho từng dự án.

---

## 10. Hạn chế

- **Một model.** Full chỉ chạy một lần; phương sai qua các lần chạy chỉ đo trên pilot 200 bài × 3 lần (mục 8.7). Không chạy được Qwen2.5-Coder 14B (không có trên OpenRouter, không có GPU) và gpt-5-mini.
- **Cổng 0 (tuần tự = song song) không đạt.** Trên 20 bài × 2 nhánh không dùng LLM có 5/40 cặp khác nhau: 3 cặp build đỏ khi chạy tuần tự nhưng xanh khi chạy song song (commons-io, hibernate-search), 2 cặp chỉ khác cách ghi nhãn lỗi parse. Như vậy cổng build có nhiễu phụ thuộc môi trường ở mức vài phần trăm. Nhiễu này áp lên mọi nhánh như nhau nên không đổi chiều các so sánh ghép cặp lớn, nhưng các chênh lệch nhỏ (cỡ ±2 điểm %) cần đọc thận trọng.
- **Lỗi hạ tầng còn sót:** junit5 (lỗi mạng Maven khi tải thư viện) và hibernate-search (timeout) để lại 1–7 bài INFRA mỗi nhánh sau 3 lần thử; các bài này bị loại khỏi so sánh ghép cặp.
- **OpenRouter thay vì OpenAI trực tiếp.** 4 bài hibernate-orm bị cắt khối project structure.
- **Môi trường test.** Một số test phụ thuộc lịch sử git hoặc dịch vụ cục bộ. Đó là lý do cần P1 để biết trần. P1 trên đủ 1.099 bài mới xong 494 bài lúc viết; số trong mục 3.4 là số tạm.
- **guava (300 bài):** chính lệnh của benchmark đã có `-DskipTests`.
- **Engine chỉ cho Move.** Extract và Inline của ReStep đi theo đường dự phòng (≈ A).
- **AS là cận dưới** (Inline chưa có metric) và đo *đồng thuận với developer*, không phải *độ đúng*.
- **Đầu ra đã công bố** không dựng lại được hoàn toàn: agent GPT-4o mất 388/1.087 bài vì log không lưu mã method, RAG mất 217/702 và multi-agent mất 185/697. Số chấm lại của các phương pháp này (Bảng 2c) là cận dưới. Đầu ra DeepSeek-V3 chưa được chấm lại.
- **Đầu ra multi-agent trên Zenodo chỉ có 10/18 dự án** (697 bài); 402 bài còn lại tính là thất bại khi chấm lại, nên số multi-agent ở Bảng 2c là cận dưới trên toàn 1.099.
- **Không đạt mục tiêu đề xuất** (Bảng 8): ReStep không đạt 620 dưới bất kỳ cổng nào, và mục tiêu cho model nhỏ chưa được kiểm.
- **BoN chỉ chạy ở giao ước gốc trên Full**; ở giao ước mở rộng, BoN chỉ có trên pilot 85 bài.

---

## 11. Công trình liên quan

- **SWE-Refactor [1]:** benchmark gốc. **RefactorPlatform [2]:** harness và kết quả trên tập compound.
- **MANTRA [3]:** RAG + multi-agent, đếm số ca giống hệt developer.
- **CodeTaste [4]:** khoảng cách giữa thực thi và khám phá ở refactoring nhiều file.
- **RefactoringMirror [5]:** áp lại refactoring của LLM bằng engine IDE.
- **CoRenameAgent [6], EM-Assist [7], MM-assist [8]:** LLM gợi ý, IDE thực thi, mỗi công cụ cho một loại refactoring.
- **Kiểm định tương đương bằng fuzzing vi sai [18]:** test của dự án không bắt hết thay đổi hành vi.

Khác biệt của chúng tôi: đo nhân quả bằng hoán đổi trên cùng instance, kiểm toán chính oracle của benchmark, và metric AS ở mức method.

---

## 12. Kết luận

Trên SWE-Refactor, LLM thất bại ở Move chủ yếu vì thực thi, và một engine tất định gỡ được nút thắt đó: ReStep đạt 276 so với 116 của simple prompt, cùng model, cùng cổng. Tuy vậy, phần lớn mức tăng nằm ở nhóm bài mà oracle chấp nhận lời giải lệch quyết định của developer. Con số thành công phụ thuộc mạnh vào cổng build (bỏ test làm tăng 2–2,8 lần), và chỉ 5–16% số "thành công" khớp với developer. Chúng tôi đề nghị đánh giá refactoring bằng LLM luôn kèm theo: lệnh build tường minh, kiểm tra lời giải developer, giao ước biểu diễn được quyết định thật, và Aligned Success.

---

## Tài liệu tham khảo

1. Xu, Yang, Chen. *SWE-Refactor: A Repository-Level Benchmark for Real-World LLM-Based Code Refactoring.* arXiv:2602.03712, 2026. Zenodo 10.5281/zenodo.23194601 (v4).
2. Ben Amor et al. *RefactorPlatform.* EMNLP 2026 Demo, arXiv:2609.04898.
3. Xu, Lin, Yang, Chen, Tsantalis. *MANTRA.* arXiv:2503.14340, 2025.
4. Thillen et al. *CodeTaste.* ICML 2026, arXiv:2603.04177.
5. Liu et al. *An Empirical Study on the Potential of LLMs in Automated Software Refactoring* (RefactoringMirror). arXiv:2411.04444.
6. *Multi-Agent Coordinated Rename Refactoring.* arXiv:2601.00482.
7. Pomian et al. *EM-Assist.* ICSME 2024.
8. Batole et al. *MM-assist.* ICSME 2025, arXiv:2503.20934.
9. Tsantalis, Ketkar, Dig. *RefactoringMiner 2.0.* IEEE TSE 48(3), 2022.
10. *A Differential Fuzzing-Based Evaluation of Functional Equivalence in LLM-Generated Code Refactorings.* arXiv:2602.15761.

---

## Phụ lục A. Nguồn của từng con số

| Kết quả | File chạy |
|---|---|
| Bảng 1–4, mục 8.1–8.3 (giao ước gốc) | `runs/full_original`, `runs/full_original_Bfix` (B Extract), `runs/gate1_DZ_original` |
| Bảng 6, mục 8.4 (giao ước mở rộng) | `runs/full_extended`, `runs/gate1_DZ_extended` |
| Mục 3.2, Bảng 2c, Bảng 5 (strict + lenient, đầu ra công bố chấm lại) | `runs/p4b/results.jsonl` → `reports/P4b_two_gates.md` |
| Mục 3.4 (P1) | `p1/results.jsonl` (mẫu 100), `p1_full3/results.jsonl` (đủ 1.099, đang chạy) |
| Mục 8.7 (pilot 3 lần) | `runs/pilot_original`, `runs/pilot_extended` |
| Cổng 0 (mục 7, 10) | `runs/equiv_seq`, `runs/equiv_par` → `reports/equiv_compare.txt` |

## Phụ lục B. Tái lập

- Code: `restep_pilot/`. Script: `restep_work/{e1_aligned,p4b_rescore,p4b_report,summarize}.py`.
- Bản ghi từng instance: `restep_work/runs/*/results.jsonl`.
- Log build: `restep_work/build_logs/`.
- Kế hoạch và nhật ký thay đổi: `PREREGISTRATION.md`.

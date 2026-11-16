# ReStep v4: Swap – Decide – Execute – Verify
## Đo bằng thí nghiệm hoán đổi xem LLM thất bại ở quyết định hay ở thực thi, rồi dùng chính phép đo đó để vượt các phương pháp đang có số trên SWE-Refactor

> **Ngày:** 12/11/2026. Bản này **thay thế** v3.
> **Nguồn đã đối chiếu trực tiếp ngày 12/11/2026:** arXiv 2602.03712v1 (bản HTML đầy đủ), arXiv 2609.04898 (PDF), Zenodo 10.5281/zenodo.23194601 (v4), ICORE portal (ICORE2026), trang chính thức COMPSAC 2027, EASE 2027, ENASE 2027.
> **Ký hiệu độ tin cậy:** `[ĐKC]` đã kiểm chứng trên nguồn gốc · `[SR]` suy ra bằng phép tính từ số công bố · `[GT]` giả thuyết, phải kiểm chứng bằng thí nghiệm · `[CXM]` chưa xác minh.
> **Lưu ý trung thực:** không có ý tưởng nào "chắc chắn ra paper". Thứ gần chắc chắn nhất là: các phần *bắt buộc* trong mục 12 luôn tạo ra số liệu báo cáo được, dù ReStep có vượt baseline hay không. Mọi con số mục tiêu đều là giả thuyết.

---

## 0. Tóm tắt một trang

**Kết quả rà soát.** Tính đến 12/11/2026 chỉ có **hai nguồn** công bố số trên SWE-Refactor: paper gốc và phụ lục của RefactorPlatform (kết quả sơ bộ, chỉ trên compound). Tôi chưa tìm thấy paper phương pháp nào lấy SWE-Refactor làm benchmark chính (tìm kiếm có thể sót, phải tra lại "cited by" trước khi nộp). Cạnh tranh trực tiếp hiện thấp, nhưng benchmark vẫn là preprint đang trong vòng phản biện và số baseline có thể đổi (Zenodo v4 ngày 06/10/2026 đã thêm thư mục `gpt-4o_result` và `rebuttal-artifact/`).

**Điểm yếu lớn nhất của v3.** Luận điểm "lỗi là do thực thi, không phải quyết định" được chống đỡ bằng phân loại lỗi thủ công và bằng số liệu vay từ RefactorPlatform (số đó đo agent của họ, không đo baseline của paper gốc). Ý tưởng tách quyết định/thực thi cũng không mới (EM-Assist, MM-assist, RefactoringMirror, CoRenameAgent đã làm cho từng loại refactoring).

**Ý tưởng cuối cùng của v4.** Không *lập luận* nữa mà *đo*: trên cùng một instance, lần lượt hoán đổi **người ra quyết định** (LLM ↔ developer) và **người thực thi** (LLM ↔ engine tất định), cộng một nhánh **không dùng LLM**. Thiết kế 2×2 này cho ra con số quy kết lỗi mang tính nhân quả, không phụ thuộc người phân loại. Hệ thống ReStep (kế thừa v3) là nhánh "LLM quyết định, engine thực thi" của chính thí nghiệm đó, nên paper có một mạch duy nhất.

**Bốn đóng góp:**

| Mã | Đóng góp | Phụ thuộc việc vượt baseline? |
|---|---|---|
| C0 | Kiểm toán harness và oracle của SWE-Refactor (metric chính thức thực sự chấp nhận cái gì) | Không |
| C1 | Quy kết lỗi bằng hoán đổi phản thực tế 2×2 + baseline 0-LLM | Không |
| C2 | ReStep: quyết định có cấu trúc, thực thi tất định theo đúng giao ước của benchmark, kiểm tra theo bước | Có |
| C3 | Metric đồng thuận quyết định, áp lên mọi đầu ra đã công bố | Không |

Ba trên bốn đóng góp không phụ thuộc vào việc thắng. Đó là lý do bản này an toàn hơn v3.

---

## 1. Bối cảnh cạnh tranh (đã kiểm chứng 12/11/2026)

### 1.1. Ai đang có số trên SWE-Refactor

| Nguồn | Phương pháp | Model | Tập | Kết quả | Tin cậy |
|---|---|---|---|---|---|
| Paper gốc | Simple prompt | GPT-4o-mini | 1.099 | 438 (39,85%); EM 259, IM 53, MM 92, EM+MM 33, MM+RM 1, MM+IM 0 | ĐKC |
| Paper gốc | Simple prompt | DeepSeek-V3 | 1.099 | 457 (41,58%); EM 301, IM 50, MM 76, EM+MM 30 | ĐKC |
| Paper gốc | Simple prompt | GPT-3.5-turbo | 1.099 | 82 (7,46%) | ĐKC |
| Paper gốc | Simple prompt | Qwen2.5-Coder 14B / 7B | 1.099 | 7 / 6 | ĐKC |
| Paper gốc | Simple prompt | DeepSeek-Coder 16B / 6.7B | 1.099 | 3 / 7 | ĐKC |
| Paper gốc | Simple prompt | CodeLlama 13B / 7B | 1.099 | 1 / 12 | ĐKC |
| Paper gốc | RAG | GPT-4o-mini | 1.099 | 451; MM 107, EM+MM 36 | ĐKC |
| **Paper gốc** | **Multi-agent (Developer + Reviewer)** | GPT-4o-mini | 1.099 | **579 (52,7%)**; MM 109, EM+MM 115 | ĐKC |
| Paper gốc | Codex agent | GPT-5.1-Codex | 200 phân tầng | 151/200 (75,5%); atomic 138/167; compound 13/33 | ĐKC |
| RefactorPlatform (phụ lục A) | S1, một lượt | qwen3.6-flash | 177 compound | 43/177 (24%) | ĐKC |
| RefactorPlatform | S1, một lượt | minimax-m3 | 177 compound | 51/177 (29%) | ĐKC |
| RefactorPlatform | S1, một lượt | gpt-5-mini | 75 compound | 15/75 (20%) | ĐKC |
| RefactorPlatform | S1-eval (vòng phản hồi compiler) | gpt-5-mini | 33 compound | 28/33 (85%) | ĐKC |
| Zenodo v4 | `gpt-4o_result` | GPT-4o | ? | chưa đọc | CXM |

Số suy ra cần dùng:

| Đại lượng | Giá trị | Cách tính |
|---|---|---|
| Multi-agent trên compound | 116/177 | Bảng 5 của RefactorPlatform dẫn lại paper gốc; khớp 115 + 1 `[SR]` |
| Multi-agent trên Extract + Inline | 354/512 | 579 − 109 − 116 `[SR]` |
| Thất bại còn lại của multi-agent | 520, trong đó Move 301 (58%) | 1.099 − 579; 410 − 109 `[SR]` |
| Simple prompt GPT-4o-mini trượt cổng compile & test | 562 trên 661 thất bại (85%) | 1.099 − 537; 1.099 − 438 `[SR]` |
| Qwen2.5-Coder 14B: qua RefactoringMiner 101, qua compile & test chỉ 22 | — | Bảng 2 paper gốc `[ĐKC]` |

Dòng thứ tư là bằng chứng mở đầu tốt hơn con số 73,5% mà v3 dùng: nó lấy thẳng từ bảng của paper gốc, đúng model và đúng phương pháp cần so.

### 1.2. Các công trình reviewer sẽ nhắc (không chạy trên SWE-Refactor)

| Công trình | Điều liên quan đến mình |
|---|---|
| CodeTaste (ICML 2026, arXiv 2603.04177) | Đã nêu "khoảng cách thực thi – khám phá": agent mạnh thực thi tốt khi được chỉ dẫn chi tiết, nhưng kém khi phải tự chọn refactoring. Cũng nói SWE-Refactor nhanh lỗi thời vì Codex đạt 75%. **Phải định vị rõ so với paper này.** |
| RefactoringMirror (arXiv 2411.04444) | Phát hiện refactoring trong mã LLM sinh ra rồi áp lại bằng engine IntelliJ; áp lại được 94,3%. Đây là tiền lệ trực tiếp của "engine thực thi". v3 bỏ sót. |
| CoRenameAgent (arXiv 2601.00482) | Agent bị cấm sửa mã trực tiếp, chỉ được gọi công cụ refactoring của IDE (cho Rename). v3 bỏ sót. |
| EM-Assist, MM-assist | LLM gợi ý, IDE lọc và thực thi; mỗi công cụ một loại refactoring. |
| MANTRA (arXiv 2503.14340) | Tiền thân của multi-agent trong paper gốc; đã đếm số refactoring "giống hệt developer". Metric đồng thuận của mình phải nói rõ khác gì. |
| SmellBench (arXiv 2605.07001 và 2606.05574, hai paper trùng tên), SWE-Bench ProMax (arXiv 2608.09802), SWE Atlas | Các benchmark mới hơn về refactoring và sửa code smell, thiên về thay đổi nhiều file. Reviewer có thể hỏi vì sao không dùng. |
| REFINE (arXiv 2608.23611), RefAgent (arXiv 2511.03153) | Multi-agent refactoring Java, chấm bằng code smell; không so trực tiếp được. |
| Differential fuzzing cho refactoring (arXiv 2602.15761); Ripple study (arXiv 2610.24790) | Test của dự án không bắt hết thay đổi hành vi. Dùng làm mối đe dọa và hướng kiểm tra bổ sung. |
| "SWE Refactor Bench" (arXiv 2608.23564) | Benchmark **khác**, trùng gần hết tên (di trú stack cả repository). Khi viết phải ghi đủ tác giả và số arXiv để tránh nhầm. |

### 1.3. Đính chính so với v3

| # | v3 viết | Thực tế sau khi đối chiếu | Hệ quả |
|---|---|---|---|
| 1 | RefactorPlatform chấm "không test" | Bảng 5 và phụ lục A chỉ có cột extract / compile / RefactoringMiner; nhưng mục 2.5 và README lại nói có chạy test | Phải đọc mã nguồn của họ trước khi ghi "cổng RP" |
| 2 | "28/33 compound" ngầm hiểu trùng 33 compound của Codex | 33 là tập con do giới hạn rate limit của họ; không có căn cứ là trùng | Không đặt hai số 85% và 39,4% cạnh nhau như cùng một tập |
| 3 | 73,5% lỗi compile ủng hộ luận điểm | Con số đo 302 thất bại của agent terminal trong RefactorPlatform trên compound | Chỉ dùng làm bằng chứng gián tiếp; bằng chứng chính lấy từ mục 1.1 và thí nghiệm hoán đổi |
| 4 | Chế độ "True-move" là một lựa chọn | Prompt Move của benchmark **bắt buộc** method chuyển đi thành `public static` và method gốc gọi sang lớp đích; định dạng đầu ra chỉ gồm đường dẫn file đích, mã lớp đích, mã method gốc | Harness kiểu prompt có thể không nhận sửa call-site ở file khác. Engine phải tuân theo giao ước này trước |
| 5 | Baseline cố định | Zenodo v4 (06/10/2026) có `gpt-4o_result` và `rebuttal-artifact/`; tác giả để ẩn danh | Paper gốc đang được phản biện; số và baseline có thể đổi. Khóa phiên bản Zenodo trong paper |
| 6 | Bảng điểm mới thiếu tiền lệ | Thiếu RefactoringMirror, CoRenameAgent | Bổ sung, nếu không reviewer sẽ đánh vào tính mới |
| 7 | Chưa nói về mất cân bằng dự án | guava chiếm 300/1.099 (27%), pmd 125, junit5 105 | Thêm trung bình theo dự án và phân tích bỏ guava |

### 1.4. Đọc vị cạnh tranh

- **Đối thủ phải vượt trên toàn tập:** multi-agent GPT-4o-mini, 579/1.099.
- **Đối thủ trên compound:** multi-agent 116/177; RefactorPlatform một lượt 43–51/177; S1-eval 28/33 (cổng chấm cần xác minh).
- **Đối thủ "trần":** Codex 151/200. Không cần thắng; cần cho thấy model rẻ đến gần với chi phí thấp hơn nhiều.
- **Đối thủ khó chịu nhất về lập luận:** vòng phản hồi compiler của RefactorPlatform. Nếu một vòng lặp đơn giản đã đưa gpt-5-mini lên 85%, reviewer sẽ hỏi engine để làm gì. Vì vậy **vòng phản hồi compiler cùng ngân sách phải là một baseline tự chạy** (mục 6.6).

---

## 2. Review v3

**Giữ lại:** cấu trúc theo luận điểm; thiết kế "kết quả nào cũng viết được"; giao thức T0/T1; ngân sách B; Best-of-N + Verifier; tập Dev tách riêng; thang kiểm tra theo bước; ưu tiên Move.

**Phải sửa:**

| # | Điểm yếu | Vì sao nguy hiểm | Sửa ở v4 |
|---|---|---|---|
| 1 | Quy kết lỗi bằng phân loại thủ công (κ) | Chủ quan; ranh giới "thực thi" và "quyết định" mờ (chọn lớp không tồn tại là lỗi nào?) | Hoán đổi 2×2 làm phép đo chính; phân loại thủ công chỉ để đối chứng |
| 2 | Tính mới của "tách quyết định/thực thi" | Đã có tiền lệ cho từng loại refactoring | Tính mới chuyển sang: phép đo nhân quả, baseline 0-LLM, đánh giá đầu-cuối nhiều loại trên benchmark có compile + test |
| 3 | Chưa hiểu harness chấp nhận hình dạng mã nào | Có thể xây engine sinh ra mã bị RefactoringMiner gán nhãn khác | Bước 0 thành đóng góp C0, làm ngay tuần đầu |
| 4 | Thiếu baseline 0-LLM | Nếu engine + heuristic đã đủ thắng thì vai trò LLM là gì? Reviewer sẽ hỏi | Thêm nhánh Z; biến câu hỏi đó thành kết quả |
| 5 | So với model nhỏ ~0% | Dễ bị coi là đánh hình nộm, vì chúng trượt do sai định dạng | Tự chạy baseline model nhỏ có sửa định dạng + vòng phản hồi compiler, cùng ngân sách |
| 6 | Chỉnh trọng số xếp hạng trên 110 instance của chính benchmark | Vẫn là dữ liệu cùng phân phối với tập test | Chỉnh bộ xếp hạng trên 905 refactoring của Refactoring Oracle Dataset (paper gốc xác nhận không trùng SWE-Refactor) |
| 7 | Viết engine Move đầy đủ bằng JavaParser trong 5 ngày | Rủi ro tiến độ cao | Engine tối thiểu theo giao ước static-delegate trước; dành 1 ngày thử tái dùng engine có sẵn |
| 8 | Metric đồng thuận có thể bị thổi phồng do model đã thuộc commit | Các dự án đều nổi tiếng, commit cũ | Tách theo ngày commit so với mốc dữ liệu của model; so với nhánh 0-LLM (không thể thuộc) |

---

## 3. Luận điểm và ý tưởng cuối cùng

### 3.1. Luận điểm (viết lại cho bác bỏ được)

> Trên SWE-Refactor, khi giữ nguyên quyết định và chỉ thay bên thực thi từ LLM sang engine tất định, tỷ lệ thành công tăng mạnh; khi giữ nguyên bên thực thi và chỉ thay quyết định của LLM bằng quyết định của developer, tỷ lệ thành công gần như không đổi. Vì vậy metric chính thức chủ yếu đo cơ chế thực thi, và cần thêm một metric đo chất lượng quyết định.

Luận điểm này sai nếu dữ liệu cho thấy điều ngược lại, và khi đó paper vẫn có kết luận rõ ràng (kịch bản C, mục 11).

### 3.2. Định vị so với CodeTaste

CodeTaste kết luận agent mạnh thực thi tốt và kém ở khâu chọn refactoring, trên refactoring lớn nhiều file. v4 nói một điều khác và bổ sung: với **model rẻ và model nhỏ** trên refactoring **mức method**, thực thi mới là nút thắt, và nút thắt đó gỡ được bằng công cụ tất định chứ không cần model lớn hơn. Sau khi gỡ, khoảng cách còn lại chính là thứ CodeTaste đo, và v4 cung cấp metric để đo nó ở mức method.

### 3.3. Vì sao ý tưởng này khó bị bác

- Phép đo hoán đổi không phụ thuộc người phân loại và lặp lại được.
- Nhánh 0-LLM cho ra một con số mà kết quả nào cũng đáng báo cáo: cao thì metric chính thức có vấn đề; thấp thì quyết định của LLM có giá trị đo được.
- C0 và C3 chạy trên dữ liệu đã công bố, không cần gọi LLM.
- Câu hỏi "sao không dùng model mạnh hơn" được trả lời bằng chi phí và bằng tính đúng theo cấu trúc, không bằng điểm số.

---

## 4. C0 – Kiểm toán harness và oracle (làm ngay 12–15/11)

Mục tiêu: biết chính xác metric chính thức chấp nhận gì trước khi viết dòng engine nào.

| Mã | Phép thử | Câu hỏi trả lời | Kết quả mong đợi |
|---|---|---|---|
| P1 | Đưa mã *của developer* qua harness chính thức, tối thiểu 50 instance phân tầng, lý tưởng là cả 1.099 | Benchmark có tự qua được cổng của nó không? Có test chập chờn không? | 100%; mọi lệch đều là phát hiện về nhiễu của benchmark |
| P2 | Với 20 instance Move, dựng ba hình dạng: (a) static-delegate đúng prompt, (b) chuyển thật + sửa call-site, (c) delegate qua instance. Ghi nhãn RefactoringMiner và kết quả harness | Hình dạng nào được tính là "Move Method"? Hình dạng (a) có bị gán "Extract and Move Method" không? | Chưa biết `[GT]`. Kết quả quyết định chế độ chính của engine |
| P3 | Phân tích tĩnh cả 410 Move: method có đọc/ghi thành viên `private` của lớp nguồn, dùng `super`, hay tham số kiểu của lớp không? | Bao nhiêu instance **không khả thi** dưới giao ước static-delegate nếu không sửa phần khác của lớp nguồn? | Một tỷ lệ > 0 `[GT]`; đây là trần lý thuyết của mọi phương pháp dùng prompt gốc |
| P4 | Chấm lại 50 đầu ra đã công bố của multi-agent và simple prompt | Harness của mình có khớp không? | Khớp 100% |
| P5 | Đọc `multiple_agent_rag_refactoring_main.py`: có compile/test trong vòng lặp không, tối đa bao nhiêu vòng, trung vị số lần gọi LLM | Ngân sách B và giao thức công bằng | Số B đo được |
| P6 | Đọc `gpt-4o_result`, `rebuttal-artifact/`, `openai-codex_result` | Có baseline mới không? Có danh sách ID 200 instance của Codex không? Codex được chấm bằng diff cả repository hay bằng định dạng prompt? | Bảng baseline cập nhật |
| P7 | Kiểm tra `{refactoring_operation}` trong prompt chứa gì | Trường `description` (do RefactoringMiner sinh, có thể chứa tên lớp đích) có lọt vào prompt không? | Nếu có thì quyết định lớp đích đã bị lộ, phải báo cáo |

**Quy tắc ra quyết định sau P2:**

| Kết quả P2 | Chế độ engine chính |
|---|---|
| (a) được nhận là Move Method | Static-delegate (SD). Đơn giản nhất, đúng prompt |
| (a) bị gán Extract and Move; (b) được nhận và harness nhận sửa nhiều file | True-move (TM) cho Move; SD cho Extract and Move. Báo cáo phát hiện về prompt gốc như một kết quả của C0 |
| (a) bị gán sai; harness không nhận sửa nhiều file | Phát hiện oracle lớn: prompt gốc tự mâu thuẫn với cổng chấm. Paper xoay sang kịch bản D và dùng harness kiểu Codex (diff cả repository) làm cổng chính |

Dữ liệu P3 là một kết quả tự thân: "trần khả thi" của benchmark dưới giao ước prompt chưa ai báo cáo.

---

## 5. C1 – Quy kết lỗi bằng hoán đổi phản thực tế

### 5.1. Thiết kế

Trên cùng một instance, chạy năm nhánh. "Quyết định" gồm: lớp đích (Move), đoạn câu lệnh (Extract), tập call-site (Inline), tên mới (Rename, Extract).

| Nhánh | Ai quyết định | Ai thực thi | Vai trò |
|---|---|---|---|
| **A** | LLM | LLM | Baseline (simple prompt hoặc multi-agent) |
| **B** | Developer | LLM | Chẩn đoán: LLM thực thi được không khi quyết định đã hoàn hảo? |
| **C** | LLM | Engine | **ReStep** |
| **D** | Developer | Engine | Chẩn đoán: trần của engine |
| **Z** | Heuristic (top-1 của bộ xếp hạng, giữ tên cũ) | Engine | Baseline 0-LLM |

Quyết định của developer lấy từ `filePathAfter`, `diffLocations`, `sourceCodeAfterRefactoring` trong schema, hoặc chạy RefactoringMiner trên diff gốc. Nhánh B và D **chỉ là công cụ chẩn đoán**, không bao giờ được trình bày như một phương pháp cạnh tranh, vì chúng dùng đáp án.

### 5.2. Các đại lượng suy ra

Ký hiệu S(X) là tỷ lệ thành công chính thức của nhánh X.

| Đại lượng | Công thức | Ý nghĩa |
|---|---|---|
| Lỗi thực thi thuần của LLM | 1 − S(B) | Thất bại dù quyết định đã đúng như developer |
| Lợi ích của engine | S(C) − S(A) | Phần cải thiện do thay bên thực thi |
| Lợi ích của quyết định hoàn hảo, khi LLM thực thi | S(B) − S(A) | Phần thất bại của baseline do quyết định |
| Chi phí quyết định của LLM, khi engine thực thi | S(D) − S(C) | Bao nhiêu instance mất vì LLM chọn sai |
| Trần engine và nhiễu oracle | 1 − S(D) | Lỗi engine + precondition + nhiễu cổng chấm |
| Giá trị của LLM so với heuristic | S(C) − S(Z), và AS(C) − AS(Z) | LLM có đóng góp gì ngoài việc engine đã làm? (AS = Aligned Success) |

**Dự đoán nếu luận điểm đúng `[GT]`:** S(B) ≈ S(A); S(C) ≫ S(A); S(D) − S(C) nhỏ.
**Dự đoán nếu luận điểm sai:** S(B) ≫ S(A); S(D) ≫ S(C).

Kiểm định: McNemar chính xác trên từng cặp nhánh; báo cáo bảng 2×2 số cặp bất đồng, không chỉ p-value.

### 5.3. Phạm vi

| Nhóm | N | Nhánh chạy được | Điều kiện |
|---|---|---|---|
| Move, Move & Rename | 431 | A, B, C, D, Z | Engine Move (P1) |
| Extract, Extract & Move | 583 | A, B ngay; C, D, Z khi có engine Extract (P2) | Extract & Move cần cùng phân tích luồng dữ liệu với Extract |
| Inline, Move & Inline | 85 | A, B; C, D nếu có engine Inline (P3) | Ưu tiên thấp |

Nhánh A và B chỉ tốn lời gọi LLM, chạy được cho mọi loại. Như vậy ngay cả khi chưa có engine Extract, vẫn đo được "lợi ích của quyết định hoàn hảo" cho toàn bộ benchmark.

### 5.4. Phân loại thủ công (đối chứng, thu gọn)

Giữ bảng mã F / X1–X6 / D1–D2 / O của v3, nhưng chỉ lấy 100 thất bại của multi-agent (ưu tiên Move), hai người phân loại, báo cáo Cohen's κ. Mục đích: kiểm tra phân loại thủ công có *đồng ý* với kết quả hoán đổi không. Nếu hai phương pháp lệch nhau, đó là một quan sát đáng viết.

---

## 6. C2 – Hệ thống ReStep

### 6.1. Nguyên lý (giữ từ v3)

LLM chỉ chọn trong tập ứng viên đã được kiểm tra precondition và trả về JSON nhỏ. Engine tất định thực thi. Mỗi bước phải qua thang kiểm tra. Khi engine không áp dụng được, LLM tự sinh mã, và mã đó đi qua cùng thang kiểm tra.

### 6.2. Kiến trúc

```text
Đầu vào: method đích, loại refactoring, lớp + hierarchy, caller/callee, project structure, build config
│
├─ PLAN        Template tất định theo loại (compound → chuỗi bước atomic)
├─ CANDIDATES  Liệt kê lựa chọn hợp lệ, đã kiểm tra precondition của engine
├─ DECIDE      LLM chọn + đặt tên → JSON theo schema (constrained decoding với model open-weight)
├─ EXECUTE     Engine theo chế độ đã chọn ở P2 (SD hoặc TM); dự phòng: LLM sinh mã → bộ sửa symbol
├─ VERIFY      parse → tham chiếu treo → chống suy biến → compile tăng dần → RefactoringMiner đúng loại của bước
│              lỗi → phản hồi có định vị → ứng viên kế tiếp (tối đa k vòng)
└─ FINAL       Build đầy đủ + toàn bộ test + RefactoringMiner trên toàn diff (đúng metric chính thức)
```

### 6.3. Engine tối thiểu theo giao ước benchmark

**Move kiểu static-delegate (SD-Move)** từ `A.m` sang lớp `B`:

1. *Precondition:* `B` tồn tại, không phải lớp test hay lớp sinh tự động; `B` chưa có method cùng chữ ký; `m` không phải constructor, không abstract, không dùng `super`; mọi thành viên của `A` mà `m` dùng đều truy cập được từ `B`, **hoặc** là truy cập chỉ-đọc tới thành viên `private` (xử lý ở bước 3).
2. Sao chép `m` vào `B` thành `public static`. Nếu `m` dùng thành viên instance thì thêm tham số `A self`, viết lại `this` và tham chiếu không định danh thành `self.x`; thành viên static của `A` thành `A.x`. Tham số kiểu của lớp `A` chuyển thành tham số kiểu của method.
3. *Nâng truy cập private chỉ-đọc thành tham số:* giá trị `private` chỉ được đọc trong `m` được truyền vào như tham số bổ sung tại lời gọi delegate. Ghi vào thành viên `private` thì precondition không thỏa `[GT: cần P3 xác nhận tỷ lệ]`.
4. Thêm import còn thiếu ở file của `B`.
5. Thay thân `A.m` bằng lời gọi `B.m(...)`.

**Rename:** đổi tên method vừa chuyển trong `B` và tại lời gọi delegate. Ở chế độ SD chỉ có một call-site nên gần như miễn phí.

**Bộ sửa symbol** (dùng chung cho đường dự phòng): bổ sung import, đổi tên đơn thành tên đầy đủ khi mơ hồ, sửa `static`/instance, sửa visibility của *method mới tạo*.

**Extract kiểu hạn chế (P2):** đoạn câu lệnh liên tiếp trong cùng khối; biến đọc trong đoạn mà khai báo trước đó thành tham số; tối đa một biến được gán trong đoạn và dùng sau đó thành giá trị trả về; không có `break`/`continue`/`return` thoát ra ngoài. Dùng lại cho Extract & Move bằng cách đặt method mới vào lớp đích dưới dạng `public static`.

**True-move (TM):** chỉ cài nếu P2 yêu cầu và harness nhận sửa nhiều file.

### 6.4. Tự viết hay tái dùng

Dành đúng **một ngày** (20/11) thử gọi engine có sẵn ở chế độ không giao diện (refactoring của Eclipse JDT qua language server, hoặc Spoon, hoặc OpenRewrite). Nếu trong một ngày chạy được Move và Extract trên 10 instance thì dùng, và paper có thêm lập luận "engine đã được kiểm thử rộng rãi". Nếu không, quay về JavaParser + symbol solver với engine tối thiểu ở 6.3. Ghi lại kết quả thử trong paper dù thành hay bại.

### 6.5. Xếp hạng lớp đích

Ứng viên: lớp tồn tại trong project thuộc ít nhất một nhóm (kiểu tham số, kiểu field của lớp nguồn, kiểu được truy cập trong thân method, kiểu trả về, lớp cùng package), sau khi lọc bằng precondition của engine. Điểm là tổng có trọng số của: số truy cập thành viên của lớp ứng viên trong thân method, xuất hiện làm tham số, cùng package, tần suất trong caller/callee.

**Trọng số chỉnh trên 905 refactoring thuần của Refactoring Oracle Dataset** (tập paper gốc dùng làm kho RAG; nếu Zenodo không kèm tập này thì trích lại bằng pipeline của họ), không chỉnh trên SWE-Refactor. Việc chỉnh chỉ cần mã trước refactoring và lớp developer chọn, không cần build. Báo cáo Recall@1/@3/@5 trên SWE-Refactor như một kết quả độc lập.

### 6.6. Giao thức công bằng và baseline tự chạy

| Chế độ | Trong vòng lặp được dùng | So với |
|---|---|---|
| **T0 (chính)** | compile + RefactoringMiner + phân tích tĩnh; không chạy test | Simple, RAG, multi-agent đã công bố (sau khi P5 xác nhận) |
| T1 (phụ) | T0 + các test phủ method đích | Baseline được trao cùng phản hồi test |

Ngân sách B lời gọi LLM mỗi instance, lấy từ P5. Thao tác engine không tính vào B, nhưng thời gian luôn được báo cáo.

Baseline phải tự chạy, cùng model, cùng B:

| Baseline | Mô tả | Vì sao cần |
|---|---|---|
| **CFL** | Simple prompt + vòng phản hồi lỗi compiler, kiểu S1-eval của RefactorPlatform | Đối thủ lập luận mạnh nhất; rẻ và đơn giản |
| BoN-V | N ứng viên simple prompt, lọc bằng compile + RefactoringMiner | Tách "kiểm tra" khỏi "kiến trúc" |
| Small + FR + CFL | Model nhỏ, có sửa định dạng đầu ra và vòng phản hồi compiler | So sánh công bằng cho model nhỏ, thay cho số ~0% |

---

## 7. C3 – Metric đồng thuận quyết định

Tính **sau khi chạy**, dùng mã của developer có sẵn trong benchmark.

| Loại | Metric | Định nghĩa |
|---|---|---|
| Move | **TargetMatch** | Lớp đích trùng lớp developer chọn |
| Move | TargetMatch@package | Nới lỏng: cùng package với lớp developer chọn |
| Move | Ranker Recall@k | Lớp của developer nằm trong top-k của bộ xếp hạng |
| Extract | **FragmentJaccard** | Jaccard giữa tập câu lệnh được extract và tập developer extract; "khớp" nếu ≥ 0,8 |
| Extract, Rename | Name sub-token F1 | Chỉ báo cáo phụ, không tính vào điều kiện khớp |
| Inline | SiteMatch | Tập call-site được inline trùng của developer |
| Mọi loại | **Aligned Success (AS)** | Thành công chính thức **và** mọi quyết định cấu trúc đều khớp |

Bốn việc làm cho metric này đứng vững:

1. **Áp lên mọi đầu ra đã công bố** (simple, RAG, multi-agent, Codex, và GPT-4o nếu có). Không tốn lời gọi LLM nào.
2. **Đo giá trị bổ sung:** báo cáo tương quan giữa AS và CodeBLEU (metric "giống người" hiện có của benchmark). Nếu tương quan thấp, AS đo một thứ khác.
3. **Đối chiếu thủ công 50 ca bất đồng**, phân thành "thay thế chấp nhận được" và "kém hơn". Gọi đúng tên là *đồng thuận với developer*, không phải *độ đúng*.
4. **Kiểm soát việc model thuộc dữ liệu:** tách kết quả theo ngày commit so với mốc dữ liệu huấn luyện của model; so với nhánh Z, vốn không thể thuộc.

Khác biệt cần nêu trong paper: MANTRA chỉ đếm số ca giống hệt developer; CodeBLEU đo giống bề mặt; alignment của CodeTaste đo mẫu mã ở quy mô nhiều file. AS đo từng quyết định cấu trúc ở mức method và chỉ tính trên các ca đã đúng về chức năng.

---

## 8. Research Questions

- **RQ1 – Cổng chấm:** Metric chính thức của SWE-Refactor chấp nhận những hình dạng mã nào, và bao nhiêu instance khả thi dưới giao ước của prompt gốc? (C0)
- **RQ2 – Quy kết lỗi:** Khi hoán đổi bên quyết định và bên thực thi, thất bại của LLM chia thế nào giữa hai phía? Baseline 0-LLM đạt bao nhiêu? (C1)
- **RQ3 – Hiệu quả:** Theo metric chính thức và cùng ngân sách, ReStep đạt bao nhiêu so với simple prompt, RAG, multi-agent, CFL, BoN-V, ở cả model rẻ và model nhỏ? Khoảng cách tới Codex trên Pilot còn bao nhiêu? (C2)
- **RQ4 – Chất lượng quyết định:** Aligned Success của từng phương pháp, kể cả các đầu ra đã công bố, là bao nhiêu? LLM bất đồng với developer ở đâu, và bất đồng đó có phải là lựa chọn kém hơn không? (C3)
- **RQ5 – Chi phí:** Số lần gọi LLM, token, USD và thời gian trên mỗi lời giải thành công; tỷ lệ bước đi theo engine so với đường dự phòng.

---

## 9. Thiết kế thực nghiệm

### 9.1. Dữ liệu

| Tập | Nội dung | Vai trò |
|---|---|---|
| Full | 1.099 instance, khóa ở Zenodo v4 (10.5281/zenodo.23194601) | Kết quả chính |
| Pilot | 200 instance phân tầng; dùng đúng danh sách ID của Codex nếu P6 tìm thấy | Hoán đổi nhánh A/B, ablation, chạy lặp 3 lần, so với Codex |
| Compound-177 | Toàn bộ compound | So với RefactorPlatform và multi-agent |
| Dev-Rank | 905 refactoring thuần từ Refactoring Oracle Dataset | Chỉnh trọng số bộ xếp hạng; không trùng SWE-Refactor |
| Dev-Prompt | 60 instance phân tầng lấy từ Full, không thuộc Pilot | Chỉnh prompt, k, schema. Báo cáo song song "Full trừ Dev-Prompt" |

### 9.2. Model

| Mã | Model | Lý do | Rủi ro |
|---|---|---|---|
| M1 | gpt-4o-mini-2024-07-18 | So trực tiếp với 438 / 451 / 579 | Kiểm tra ngay model còn được phục vụ qua API không `[CXM]`. Nếu không, phải tự chạy lại simple prompt bằng model thay thế để có mốc so |
| M2 | gpt-5-mini | So với RefactorPlatform (15/75 và 28/33) | — |
| M3 (tùy chọn) | qwen3.6-flash qua OpenRouter | Có số công bố 43/177 trên compound | — |
| **S1** | Qwen2.5-Coder 14B, lượng tử hóa 4-bit | Có số công bố 7/1.099 | Ghi rõ cấu hình lượng tử hóa và seed |
| S2 (tùy chọn) | Qwen2.5-Coder 7B | Xu hướng theo kích thước | — |

### 9.3. Ma trận thí nghiệm

| Mã | Nội dung | Model | Tập | RQ | Tốn LLM? |
|---|---|---|---|---|---|
| E0 | Các phép thử P1–P7 | — | 50–1.099 | RQ1 | Không |
| E1 | Metric đồng thuận trên đầu ra đã công bố | — | Full | RQ4 | Không |
| E2 | Nhánh Z và D | — | 431 Move/Move & Rename; thêm 583 khi có engine Extract | RQ2 | Không |
| E3 | Nhánh A và B | M1, S1 | Pilot; mở rộng ra Full nếu đủ ngân sách | RQ2 | Có |
| **E4** | **ReStep (nhánh C)** | **M1** | **Full** | RQ2, RQ3 | Có |
| E5 | ReStep và Small + FR + CFL | S1 (S2) | Full (ReStep); Pilot (baseline) | RQ3 | Tự host |
| E6 | Giai thừa 3×2 của v3 + CFL + BoN-V + ablation bộ xếp hạng | M1, S1 | Pilot × 3 lần | RQ3 | Có |
| E7 | So với Codex và RefactorPlatform | M2 (M3) | Pilot + Compound-177 | RQ3 | Có |
| E8 | Chi phí, tỷ lệ engine/dự phòng | Mọi cấu hình | — | RQ5 | — |

Thiết kế giai thừa của E6 giữ nguyên từ v3: {LLM sinh mã; LLM sinh mã + sửa symbol; LLM quyết định + engine} × {kiểm tra một lần ở cuối; kiểm tra theo bước}.

### 9.4. Thống kê

- McNemar chính xác cho so sánh cặp, hiệu chỉnh Holm; khoảng tin cậy Wilson 95%.
- Báo cáo cả **trung bình vi mô** (trên instance) và **trung bình vĩ mô** (trên 18 dự án); thêm bảng **bỏ guava**.
- Chạy 3 lần trên Pilot; nhóm n < 30 chỉ báo cáo số đếm.
- Kiểm tra thủ công 50 ca thành công của ReStep để tìm thay đổi hành vi mà test không bắt.

### 9.5. Hạ tầng và ước lượng tài nguyên

- Mỗi dự án một image container ở đúng JDK (8/11/17/21 qua jenv), cache bản build trước refactoring theo commit.
- Trong vòng lặp chỉ compile tăng dần; build đầy đủ + toàn bộ test chỉ ở FINAL.
- Ước lượng thô `[GT]`: 3–10 phút cho mỗi lần chấm FINAL tùy dự án (guava lâu nhất), tức khoảng 60–180 giờ CPU cho một lượt Full. Với 6–8 container song song là 1–2 ngày mỗi lượt. **Đo trên 20 instance rồi ngoại suy trước khi lên lịch E4/E5.**
- Chi phí API: chạy thử 20 instance, nhân lên, cộng 30% dự phòng.

---

## 10. Mục tiêu định lượng để vượt từng đối thủ

Tất cả là giả thuyết `[GT]`.

| Tầng | Mục tiêu | Đối thủ và số của họ | Ghi chú |
|---|---|---|---|
| **T1** | ReStep + M1, Full, T0, ≤ B: **≥ 620/1.099** | Multi-agent 579 | Với khoảng 300–400 cặp bất đồng, McNemar cần chênh khoảng 35–40 instance `[SR, xấp xỉ]` |
| **T2** | Move: **≥ 218/410** | Multi-agent 109 | Dư địa lớn nhất (301 thất bại) |
| T2b | Compound: **≥ 130/177** | Multi-agent 116; RefactorPlatform một lượt 43–51 | Cổng chấm của RefactorPlatform phải xác minh trước khi so |
| **T3** | Nhánh Z (0-LLM) trên Move: **≥ 109/410** | Multi-agent 109 | Nếu đạt: "baseline không tốn token nào ngang multi-agent trên Move" là kết quả gây chú ý nhất |
| **T4** | ReStep + S1, Full: **≥ 438** | Simple prompt GPT-4o-mini 438; Small + FR + CFL tự chạy | Model 14B open-weight ngang model API |
| T5 | Pilot: ReStep + M1 hoặc M2 **≥ 140/200**, compound **≥ 20/33** | Codex 151/200; 13/33 | Mục tiêu vươn tới. n = 33 nhỏ, chỉ báo cáo số đếm và khoảng tin cậy |

Điều kiện tiên quyết của T1–T3 là kết quả P2. Nếu hình dạng static-delegate không được cổng chấm nhận là Move Method, các mục tiêu trên Move phải tính lại theo chế độ TM.

---

## 11. Kịch bản kết quả

| Kịch bản | Dấu hiệu | Câu chuyện paper | Hạng nhắm tới |
|---|---|---|---|
| **A. Luận điểm đúng** | S(B) ≈ S(A); S(C) ≫ S(A); đạt T1, T2; AS thấp hơn nhiều success chính thức | "Thực thi là nút thắt, gỡ được bằng công cụ tất định; phần khó còn lại là quyết định, và đây là metric đo nó" | B; có cửa A (EASE) |
| **B. Model nhỏ thắng lớn, model rẻ cải thiện vừa** | Đạt T4, không đạt T1 rõ ràng | "Tách quyết định/thực thi làm model nhỏ dùng được cho refactoring" | B hoặc C |
| **C. Quyết định là nút thắt** | S(B) ≫ S(A); S(D) ≫ S(C) | "Nút thắt là quyết định"; trọng tâm chuyển sang bộ xếp hạng và metric đồng thuận | C; B nếu phép đo hoán đổi trọn vẹn |
| **D. Phát hiện oracle lớn** | P1 < 100%, hoặc P2 cho thấy prompt gốc mâu thuẫn cổng chấm, hoặc P3 cho thấy nhiều instance không khả thi | "SWE-Refactor thực sự đo gì": kiểm toán benchmark + đề xuất sửa | C; hoặc EASE track Reproducibility and Negative Results / Short Papers |
| **E. 0-LLM gần bằng ReStep** | S(Z) ≈ S(C) theo metric chính thức | "Metric chính thức không cần LLM"; giá trị của LLM chỉ lộ ra ở AS (hoặc không lộ ra, cũng là kết quả) | B hoặc C |

Trong mọi kịch bản, C0, C3 và nhánh Z, D đều có số liệu, vì chúng không cần LLM và không cần thắng.

---

## 12. Kế hoạch triển khai

### 12.1. Mức ưu tiên

| Mức | Công việc |
|---|---|
| **Bắt buộc** | E0 (P1–P7); trích quyết định của developer từ schema; E1; engine SD-Move + Rename + bộ sửa symbol; bộ xếp hạng (chỉnh trên Dev-Rank); nhánh Z và D trên Move; nhánh A, B, C trên Pilot với M1; E4 (M1, Full) |
| **Nên có** | Baseline CFL và BoN-V cùng ngân sách; E5 (S1, Full); E6 trên Pilot × 3; phân tích 50 ca bất đồng; phân loại thủ công 100 ca có κ |
| Nếu còn thời gian | Engine Extract (mở khóa thêm 583 instance cho nhánh C, D, Z); E7; engine Inline; chế độ T1; S2; kiểm tra fuzzing vi sai trên mẫu nhỏ |

### 12.2. Tiến độ

| Thời gian | Việc | Đầu ra |
|---|---|---|
| 12–15/11 | Tải Zenodo v4; đọc harness và mã multi-agent; P1–P7; kiểm tra M1 còn dùng được | Báo cáo C0 một trang; ngân sách B; quyết định chế độ engine |
| 16–17/11 | Trích quyết định developer; chạy E1 trên đầu ra đã công bố; dựng container cho các dự án trong Pilot | Bảng AS của baseline (kết quả đầu tiên của paper) |
| **18–19/11 – Báo cáo lần 1** | Bối cảnh cạnh tranh, đính chính, C0, kết quả E1, thiết kế hoán đổi | Mục 1–5, 7 |
| 20/11 | Một ngày thử engine có sẵn (6.4) | Quyết định tự viết hay tái dùng |
| 21–25/11 | Engine SD-Move + Rename + sửa symbol; bộ xếp hạng; thang kiểm tra; nhánh Z, D trên 74 Move của Pilot rồi cả 431 | S(Z), S(D), Recall@k |
| **25–26/11 – Báo cáo lần 2** | Kết quả Z, D; nhánh A, B, C trên phần Move của Pilot | Bảng hoán đổi đầu tiên |
| 27/11–10/12 | Đường dự phòng LLM cho Extract/Inline; E3 trên toàn Pilot; E4 (M1, Full); CFL, BoN-V | Bảng kết quả chính |
| 11–14/12 | E5 (S1); E6; chi phí; 50 ca bất đồng; phân loại thủ công | Hoàn chỉnh RQ2–RQ5 |
| 15–25/12 | Báo cáo môn học, slide, bản nháp paper, đóng gói artifact | Bộ sản phẩm môn học |
| 26/12–07/01 | Engine Extract nếu kịp; chạy lặp; E7; lấp chỗ trống | Bản nháp đủ số |
| **08/01/2027** | **Chốt hội nghị theo kịch bản (mục 13.3)** | — |
| 09–22/01 hoặc 09–31/01 | Viết và nộp | Paper |

---

## 13. Chiến lược hội nghị: hạng B, C và "D"

### 13.1. Về hạng D

ICORE2026 chỉ có A*, A, B, C (và các nhóm không xếp hạng). **Không có hạng D.** Nếu đơn vị của bạn dùng thang khác (ví dụ danh mục riêng của trường hay hội đồng), cần đối chiếu theo thang đó.

### 13.2. Hội nghị và hạn nộp

| Hội nghị | Hạng ICORE2026 | Hạn nộp | Thông báo | Địa điểm, thời gian | Tin cậy |
|---|---|---|---|---|---|
| ENASE 2027 | B | 21/12/2026 (đợt 2, position/regular) | 15/02/2027 | 20–22/04/2027 | ĐKC |
| **EASE 2027** – Research | A | abstract 15/01/2027; paper 22/01/2027 | 12/03/2027 | **Hà Nội**, 15–18/06/2027 | ĐKC |
| EASE 2027 – Short Papers and Emerging Results; Reproducibility and Negative Results | A (track phụ) | abstract 22/02/2027; paper 01/03/2027 | 05/04 và 12/04/2027 | như trên | ĐKC |
| **COMPSAC 2027** | B | 31/01/2027 | 07/04/2027 | Tokyo, 13–16/07/2027 | ĐKC |
| SEAA 2027 | B | thường khoảng tháng 3–4 | — | — | CXM |
| SEKE 2027 | C | chu kỳ trước khoảng đầu tháng 5 | — | — | CXM |
| QRS 2027 | C | chu kỳ trước khoảng giữa tháng 4 | — | — | CXM |
| APSEC 2027 | C | chu kỳ trước khoảng giữa tháng 7 | — | — | CXM |
| ICSME 2027, SANER 2028 | A | — | — | — | CXM |

Chủ đề COMPSAC 2027 là hệ sinh thái agent đáng tin cậy, khớp với thông điệp "đúng theo cấu trúc nhờ engine tất định".

### 13.3. Cần gì cho từng hạng

| Hạng | Điều kiện tối thiểu về nội dung | Nhận định (chủ quan) |
|---|---|---|
| **C** | C0 + C3 đầy đủ; ReStep + M1 vượt 579 có ý nghĩa thống kê **hoặc** phép đo hoán đổi cho kết luận rõ; ablation trên Pilot; artifact công khai | Khả năng cao nếu hoàn thành mức "bắt buộc" |
| **B** | Như trên, cộng: hoán đổi 2×2 trọn vẹn cho nhóm Move; baseline CFL và BoN-V cùng ngân sách; kết quả model nhỏ kèm baseline công bằng; chi phí; định vị rõ so với RefactoringMirror, MM-assist, CodeTaste | Khả thi ở kịch bản A, B, E; phụ thuộc chất lượng viết và tính chặt của so sánh |
| **A** | Như trên, cộng: nhánh A/B trên Full; phân loại thủ công có κ; ít nhất hai model mỗi nhóm; một agent thế hệ hiện tại trên Pilot; lập luận tổng quát hóa (ví dụ Recall@k của bộ xếp hạng trên dataset của MM-assist) | Có cửa ở kịch bản A. EASE hợp vì trọng tâm paper là phương pháp đánh giá thực nghiệm |

### 13.4. Quy tắc chọn ngày 08/01/2027

Không nộp cùng một paper cho hai nơi cùng lúc. EASE (22/01 → 12/03) và COMPSAC (31/01 → 07/04) chồng thời gian phản biện, nên phải chọn một.

| Tình trạng ngày 08/01 | Nộp | Nếu bị từ chối |
|---|---|---|
| Kịch bản A, đã xong mức "nên có" | EASE Research (A), 22/01 | Sửa theo review, nộp QRS hoặc SEKE (C) hoặc ICSME (A) tùy hạn `[CXM]` |
| Kịch bản B, C hoặc E; hoặc A nhưng thiếu phần "nên có" | COMPSAC (B), 31/01 | QRS nếu hạn sau 07/04 `[CXM]`; nếu không thì APSEC (C) |
| Kịch bản D chiếm ưu thế | EASE track Reproducibility and Negative Results hoặc Short Papers, 01/03 | SEKE, QRS |

**ENASE đợt 21/12:** không khuyến nghị. Số liệu lúc đó chưa đủ, và một paper ngắn đăng sớm sẽ làm giảm tính mới của bản đầy đủ. Chỉ cân nhắc nếu môn học yêu cầu có bài nộp trước cuối năm.

**Tách hai paper** (một paper kiểm toán + metric, một paper hệ thống) chỉ nên làm nếu mỗi bài tự đứng được và không dùng chung bảng kết quả; nếu không sẽ bị coi là chia nhỏ công trình.

---

## 14. Threats to Validity

| Mối đe dọa | Cách xử lý |
|---|---|
| **Engine "khai thác" metric:** chuyển method sang lớp bất kỳ miễn compile vẫn được tính thành công | Báo cáo AS bên cạnh success chính thức; nhánh Z cho thấy mức thành công không cần quyết định tốt; nêu thẳng đây là giới hạn của metric |
| **Nhánh B, D dùng đáp án** | Chỉ là nhánh chẩn đoán; tách khỏi bảng so sánh phương pháp |
| **Engine có lỗi** làm đổi hành vi | Toàn bộ test ở FINAL; kiểm tra thủ công 50 ca; fuzzing vi sai trên mẫu nhỏ nếu kịp |
| **Metric đồng thuận** phạt lựa chọn thay thế hợp lý | Gọi là "đồng thuận với developer"; phân tích 50 ca bất đồng; thêm TargetMatch@package |
| **Model thuộc dữ liệu** thổi phồng AS | Tách theo ngày commit; đối chiếu với nhánh Z |
| **Thiên lệch oracle** (RefactoringMiner) | P1, P2; báo cáo lớp O riêng |
| **Baseline trôi:** Zenodo đổi phiên bản, model API ngừng phục vụ | Khóa DOI phiên bản; ghi ngày chạy; nếu M1 không còn, tự chạy lại mốc so |
| **Harness khác nhau** | P4: chấm lại 50 đầu ra baseline, phải khớp 100% |
| **Mất cân bằng dự án** (guava 27%) | Trung bình vĩ mô theo dự án; bảng bỏ guava |
| **Chỉnh tham số trên tập test** | Bộ xếp hạng chỉnh trên Dev-Rank ngoài benchmark; báo cáo "Full trừ Dev-Prompt" |
| **So sánh khác lớp phương pháp** | Thiết kế giai thừa tách từng yếu tố; có đường "LLM sinh mã + sửa symbol + kiểm tra theo bước" cùng lớp với baseline |
| **Phụ thuộc giao ước của benchmark** (static-delegate) | Nêu rõ; báo cáo chế độ TM nếu harness cho phép |
| **Benchmark còn là preprint** | Ghi rõ phiên bản; C0 góp phần kiểm định chính benchmark |
| **Tổng quát hóa** | Chỉ Java, mức method; RefactorBench (Python) và refactoring mức lớp là hướng mở rộng |

---

## 15. Khung paper

**Tiêu đề (chọn theo kịch bản):**

- A, B: *Decide, Then Execute: Counterfactual Evidence That Execution, Not Decision, Limits LLM Refactoring on SWE-Refactor*
- C, D, E: *What Does SWE-Refactor Measure? Disentangling Decision, Execution, and Oracle Effects in LLM-Based Refactoring*

**Abstract (nháp cho kịch bản A, để trống kết quả):**
LLM-based approaches solve about half of SWE-Refactor, and failures concentrate on Move Method. Rather than classifying failures by hand, we measure their origin with a counterfactual swap: on the same instances we exchange who decides (the LLM or the original developer) and who executes (the LLM or a deterministic transformation engine). Replacing the executor raises success from [TBD]% to [TBD]%, whereas supplying the developer's decisions to the LLM changes it by only [TBD] points; a baseline that uses no LLM at all already solves [TBD]% of Move Method instances. Building on this, ReStep asks the LLM only for structured decisions among statically validated candidates, executes them deterministically under the benchmark's output contract, and verifies every step. With tests kept out of the loop and a matched call budget, ReStep raises GPT-4o-mini from 52.7% to [TBD]% and a 14B open-weight model from 0.6% to [TBD]%. Because execution is no longer the bottleneck, we introduce decision-alignment metrics, apply them to all published outputs, and find that agreement with developers' choices is only [TBD]%. We also report an audit of the benchmark's oracle, including [TBD]% of Move instances that are infeasible under the original prompt contract.

**Cấu trúc:**
1. Introduction
2. Background: SWE-Refactor, RefactoringMiner, giao ước prompt
3. **Auditing the Oracle** (RQ1)
4. **Counterfactual Swap Design** (RQ2)
5. **ReStep: Decide – Execute – Verify**
6. **Decision-Alignment Metrics**
7. Experimental Setup
8. Results (RQ2–RQ5)
9. Discussion: metric chính thức đo gì; hàm ý cho benchmark refactoring
10. Threats to Validity
11. Related Work
12. Conclusion

**Bảng hoán đổi (mẫu):**

| Nhóm | N | A: LLM–LLM | B: Dev–LLM | C: LLM–Engine | D: Dev–Engine | Z: 0-LLM |
|---|---|---|---|---|---|---|
| Move | 410 | [TBD] | [TBD] | [TBD] | [TBD] | [TBD] |
| Move & Rename | 21 | … | … | … | … | … |
| Extract | 441 | … | … | (P2) | (P2) | (P2) |
| Extract & Move | 142 | … | … | (P2) | (P2) | (P2) |

**Bảng kết quả chính (mẫu):**

| Approach | Model | Success | Atomic | Compound | Move | Aligned Success | LLM calls/inst. | $/success |
|---|---|---|---|---|---|---|---|---|
| Simple prompt | GPT-4o-mini | 438 | 404 | 34 | 92 | [E1] | 1 | [đo] |
| RAG | GPT-4o-mini | 451 | [Zenodo] | 36 | 107 | [E1] | [đo] | [đo] |
| Multi-agent | GPT-4o-mini | 579 | 463 `[SR]` | 116 | 109 | [E1] | [đo] | [đo] |
| CFL (cùng B) | GPT-4o-mini | [TBD] | … | … | … | … | ≤ B | … |
| BoN-V (cùng B) | GPT-4o-mini | [TBD] | … | … | … | … | B | … |
| 0-LLM (nhánh Z) | — | [TBD] | … | … | … | … | 0 | 0 |
| **ReStep** | GPT-4o-mini | [TBD] | … | … | … | … | ≤ B | … |
| Simple prompt | Qwen2.5-Coder 14B | 7 | 7 | 0 | 0 | [E1] | 1 | … |
| Small + FR + CFL | Qwen2.5-Coder 14B | [TBD] | … | … | … | … | ≤ B | … |
| **ReStep** | Qwen2.5-Coder 14B | [TBD] | … | … | … | … | ≤ B | … |

---

## 16. Checklist trước khi nộp

- [ ] Tra lại "cited by" của SWE-Refactor và RefactorPlatform ngay trước khi nộp; tìm paper mới có số trên benchmark
- [ ] Khóa phiên bản Zenodo; mọi số baseline đối chiếu với file từng instance
- [ ] P1–P7 hoàn tất và có bảng kết quả
- [ ] Xác nhận multi-agent gốc có hay không chạy compile/test trong vòng lặp; đo B
- [ ] Xác nhận cổng chấm của RefactorPlatform từ mã nguồn trước khi so
- [ ] Chấm lại 50 đầu ra baseline, khớp 100%
- [ ] Bảng hoán đổi có đủ bảng 2×2 cặp bất đồng và McNemar
- [ ] Có nhánh Z; có baseline CFL, BoN-V, Small + FR + CFL cùng ngân sách
- [ ] Có AS cho mọi phương pháp, tương quan với CodeBLEU, phân tích 50 ca bất đồng
- [ ] Có trung bình vĩ mô theo dự án và bảng bỏ guava
- [ ] Bộ xếp hạng chỉnh ngoài benchmark; có báo cáo "Full trừ Dev-Prompt"
- [ ] Related work có RefactoringMirror, CoRenameAgent, EM-Assist, MM-assist, MANTRA, CodeTaste
- [ ] Artifact: engine, prompt, schema, log, kết quả từng instance, script chấm

---

## 17. Tài liệu tham khảo

1. Xu, Yang, Chen. *SWE-Refactor: A Repository-Level Benchmark for Real-World LLM-Based Code Refactoring.* arXiv:2602.03712, 2026. Dữ liệu: Zenodo 10.5281/zenodo.23194601 (v4, 06/10/2026).
2. Ben Amor, Mali, Acharya, Iyer, Bratières. *RefactorPlatform: An Open-Source Harness for Controlled Evaluation of Repository-Scale Refactoring Agents.* EMNLP 2026 System Demonstrations, arXiv:2609.04898. Mã nguồn: github.com/PiSchool/refactor-platform.
3. Xu, Lin, Yang, Chen, Tsantalis. *MANTRA: Enhancing Automated Method-Level Refactoring with Contextual RAG and Multi-Agent LLM Collaboration.* arXiv:2503.14340, 2025.
4. Thillen, Mündler, Raychev, Vechev. *CodeTaste: Can LLMs Generate Human-Level Code Refactorings?* ICML 2026, arXiv:2603.04177.
5. Liu, Jiang, Zhang, Niu, Li, Liu. *An Empirical Study on the Potential of LLMs in Automated Software Refactoring* (RefactoringMirror). arXiv:2411.04444, 2024.
6. *Multi-Agent Coordinated Rename Refactoring* (CoRenameAgent). arXiv:2601.00482, 2026.
7. Pomian et al. *Next-Generation Refactoring: Combining LLM Insights and IDE Capabilities for Extract Method* (EM-Assist). ICSME 2024.
8. Batole, Bellur et al. *Leveraging LLMs, IDEs, and Semantic Embeddings for Automated Move Method Refactoring* (MM-assist). ICSME 2025, arXiv:2503.20934.
9. Gautam et al. *RefactorBench: Evaluating Stateful Reasoning in Language Agents Through Code.* ICLR 2025, arXiv:2503.07832.
10. Tsantalis, Ketkar, Dig. *RefactoringMiner 2.0.* IEEE TSE 48(3), 2022.
11. Nouri. *PurityChecker: A Tool for Detecting Purity of Method-Level Refactoring Operations.* Concordia University, 2023.
12. Hui et al. *Qwen2.5-Coder Technical Report.* arXiv:2409.12186, 2024.
13. Oueslati, Lamothe, Khomh. *RefAgent: A Multi-agent LLM-based Framework for Automatic Software Refactoring.* arXiv:2511.03153, 2025.
14. Waseem, Ahmad, Abrahamsson. *REFINE: A Multi-Agent LLM Approach for Evidence-Guided Code Refactoring.* arXiv:2608.23611, 2026.
15. Dinu, Mihăescu, Rebedea. *SmellBench: Evaluating LLM Agents on Architectural Code Smell Repair.* arXiv:2605.07001, 2026.
16. *SmellBench: Towards Fine-Grained Evaluation of Code Agents on Refactoring Tasks.* arXiv:2606.05574, 2026.
17. Shi, Xu, Fu et al. *SWE-Bench ProMax: Benchmarking Agents on Large-Scale Multilingual Code Refactoring.* arXiv:2608.09802, 2026.
18. *A Differential Fuzzing-Based Evaluation of Functional Equivalence in LLM-Generated Code Refactorings.* arXiv:2602.15761, 2026.
19. *When LLM-Generated Refactorings Ripple: An Empirical Study of Repository Adoption Readiness.* arXiv:2610.24790, 2026.
20. Xia, Deng, Dunn, Zhang. *Agentless: Demystifying LLM-based Software Engineering Agents.* PACMSE 2025.

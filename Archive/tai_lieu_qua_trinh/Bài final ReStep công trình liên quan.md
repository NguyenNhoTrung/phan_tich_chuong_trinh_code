# Quyết định hay thực thi? Thí nghiệm hoán đổi nhân quả và kiểm toán oracle cho refactoring bằng LLM trên SWE-Refactor

*Decision or Execution? A Counterfactual Swap Study and Oracle Audit of LLM-Based Refactoring on SWE-Refactor*

Nguyễn Nho Trung · Nguyễn Nho Dũng · Lê Đình Quân · Dương Tiến Đạt · Nguyễn Thu Tươi · Nguyễn Phúc Nguyên · Phạm Duy Khánh · Báo cáo cuối kỳ học phần **IT5440** · Ngày 18/11/2026

Mã nguồn, dữ liệu chạy và kế hoạch đăng ký trước: `restep_pilot/`, `restep_work/`, `PREREGISTRATION.md` (xem Phụ lục A, B).

---

## Tóm tắt

Các benchmark refactoring bằng LLM thường coi một lời giải là "thành công" khi công cụ phát hiện refactoring nhận ra đúng loại thao tác và dự án vẫn build, vẫn qua test. Bài này kiểm tra giả định ngầm phía sau cách chấm đó trên SWE-Refactor [1], benchmark 1.099 refactoring mức method lấy từ 18 dự án Java. Chúng tôi xây dựng lại harness chấm theo đúng mô tả của paper gốc (RefactoringMiner phát hiện đúng loại refactoring, build và chạy test của dự án), rồi đặt ba câu hỏi: oracle chấp nhận điều gì, LLM thất bại ở khâu *quyết định* hay khâu *thực thi*, và các lời giải "thành công" có đúng với quyết định của developer không. Mọi số trong bài là số đo bằng harness của chúng tôi trên đầu ra do chính chúng tôi sinh; kế hoạch thí nghiệm được đăng ký trước và mọi thay đổi sau ngày chốt được ghi kèm lý do và chiều thiên lệch.

**(1) Kiểm toán oracle.** Simple prompt GPT-4o-mini chạy lại với nguyên văn prompt đã lưu đạt **116/1.099 (10,6%)** dưới cổng build + test của benchmark. Giao ước đầu ra của benchmark không biểu diễn được quyết định của developer ở 75% bài Move. Chạy chính commit của developer qua cổng trên mẫu 100 bài: chỉ **47,3%** qua (trên 93 bài xác định được), tức khoảng một nửa benchmark không giải được "đúng như developer".

**(2) Thí nghiệm hoán đổi** (đổi người quyết định giữa LLM và developer, người thực thi giữa LLM và engine tất định). Thay bên thực thi bằng engine nâng tỷ lệ thành công trên Move từ 4,7% lên 41,6%. Đưa đúng quyết định của developer cho LLM nhưng để LLM tự viết mã không cải thiện Move (4,4%) dưới giao ước gốc. Khi giao ước cho phép biểu diễn quyết định đó, cùng nhánh này tăng lên 31,9% (mục 9.4): một phần của "lỗi thực thi" là do giao ước.

**(3) ReStep** (LLM chỉ quyết định, engine thực thi, kiểm tra theo bước) đạt **276/1.099**, hơn simple prompt **+14,6 điểm %** (McNemar p < 1e-4), hơn vòng phản hồi compiler **+10,9 điểm %** và hơn Best-of-N (≈ 2 lời gọi/bài) **+10,2 điểm %**, cùng model, cùng cổng. ReStep chỉ dùng khoảng 1 lời gọi LLM mỗi bài. Trên pilot 200 bài chạy 3 lần, ReStep hơn A và CFL ở cả 3 lần (mục 9.7).

**(4) Lách oracle.** 142/169 bài ReStep thắng thuộc nhóm Move mà developer chuyển method **trong cùng file**, điều giao ước của benchmark không biểu diễn được. Ở nhóm này oracle chấp nhận *bất kỳ* lớp đích nào ở file khác, nên Aligned Success (thành công **và** khớp quyết định developer) bằng 0. Trên mọi phương pháp chúng tôi chạy, Aligned Success chỉ bằng **10–16%** số thành công.

**(5) Nới giao ước.** Khi cho phép đích là kiểu lồng hoặc kiểu cùng file, việc thực thi chính quyết định của developer tăng từ 6,3% lên **50,0%**. Khi đó ReStep và heuristic ngang nhau về thành công chính thức (212 so với 201, p = 0,24), nhưng Aligned Success của ReStep cao gấp ba lần (146 so với 42, p < 1e-20): giá trị của LLM chỉ lộ ra khi oracle cho phép làm đúng.

Chúng tôi kết luận metric chính thức của SWE-Refactor chủ yếu đo khả năng *thực thi*, và đo cả *khả năng lách giao ước*; nó không đo việc đưa ra *đúng* refactoring. Chúng tôi đề xuất ba sửa đổi cụ thể cho benchmark và một quy trình đánh giá (kiểm tra lời giải developer, giao ước biểu diễn được quyết định thật, báo cáo Aligned Success) có thể áp dụng cho các benchmark refactoring khác.

**Từ khóa:** refactoring tự động, mô hình ngôn ngữ lớn, Move Method, tính hợp lệ của oracle, quy kết lỗi phản thực tế, đánh giá benchmark, đăng ký trước.

---

## 1. Giới thiệu

### 1.1. Động lực: refactoring bằng LLM và cách chúng ta chấm nó

Refactoring, tức thay đổi cấu trúc mã mà không đổi hành vi, là một trong những việc mà mô hình ngôn ngữ lớn (LLM) và các coding agent được giao nhiều nhất. Một nghiên cứu thực nghiệm trên tập AIDev ghi nhận **51.412 refactoring** trong 12.256 pull request do agent tạo, với khoảng 26,1% commit nhắm thẳng vào refactoring; tuy nhiên phần lớn là thao tác cấp thấp như đổi tên biến hay đổi kiểu, chứ không phải các refactoring thiết kế như Move Method [38]. Một nghiên cứu khác trên năm agent thương mại (Claude Code, GitHub Copilot, Cursor, Devin, OpenAI Codex) cũng thấy các loại refactoring phổ biến nhất của agent xoay quanh annotation [39]. Những refactoring cấu trúc, nơi cần chọn *đặt method ở đâu* và *viết lại các lời gọi ra sao*, vẫn là vùng khó.

Để đo tiến bộ, cộng đồng đã xây các benchmark có oracle thực thi: RefactorBench cho Python đa file [12], CodeTaste cho refactoring lớn nhiều ngôn ngữ [11], và SWE-Refactor cho Java mức method [1]. SWE-Refactor gồm 1.099 refactoring "thuần" lấy từ 18 dự án Java, 922 atomic và 177 compound, và coi một đầu ra là thành công khi nó compile, qua test, **và** được RefactoringMiner xác nhận là đúng loại refactoring yêu cầu [1]. Theo báo cáo gốc, simple prompt với gpt-4o-mini đạt 438/1.099 và kiến trúc multi-agent đạt 579/1.099 [1]. Move Method là điểm yếu nhất quán của LLM: trên tập 703 refactoring của MANTRA, prompt thô với gpt-4o-mini giải được **0** bài Move Method [2].

Cách chấm "phát hiện đúng loại ∧ build ∧ test" ngầm giả định rằng *qua cổng* nghĩa là *refactoring đúng*. Giả định này đáng nghi vì ba lý do đã có bằng chứng độc lập.

Thứ nhất, **oracle dựa trên test đếm thừa thành công**. Trên SWE-bench Verified, 7,8% bản vá được coi là đúng nhưng trượt bộ test đầy đủ của developer, 29,6% bản vá "hợp lý" hành xử khác bản vá chuẩn, và tỷ lệ giải được bị thổi phồng khoảng 6,2 điểm % [14]. Làm mạnh test theo kiểu đối kháng khiến agent đứng đầu SWE-bench Verified tụt từ 78,80% xuống 62,20%, và 19,71% bản vá từng qua bị bác bỏ [15]. Trong sửa lỗi tự động cổ điển, hiện tượng "bản vá hợp lý nhưng sai", thậm chí tương đương xóa chức năng, đã được ghi nhận từ lâu [19, 20].

Thứ hai, **test là thước đo yếu cho việc bảo toàn hành vi khi refactoring**. Fuzzing vi sai trên refactoring do sáu LLM sinh ra cho thấy 19–35% không tương đương về chức năng, và 202/933 (21,65%) bản không tương đương vẫn qua bộ test có sẵn [10]. Trên các dự án thật, chỉ khoảng 22% method và field bị refactor được bộ test hồi quy chạm tới [44].

Thứ ba, và ít được để ý hơn, **oracle có thể từ chối lời giải đúng**. Khi xây SWE-bench Verified, OpenAI đưa vào tiêu chí loại các bài có test FAIL_TO_PASS "lọc bỏ lời giải hợp lệ", và chỉ giữ 500 trên 1.699 mẫu đã được chú thích [18]. Một báo cáo kỹ thuật chưa bình duyệt cho thấy chính bản vá chuẩn của SWE-bench Verified chỉ qua harness ở 90,8% bài trong lần dựng đầu và khoảng 96–98% sau khi sửa môi trường [21]. Với refactoring, cổng chấm còn kèm một *giao ước đầu ra* (định dạng mà LLM phải trả về để harness ghép vào repository), và theo khảo sát của chúng tôi, chưa có công trình nào hỏi liệu giao ước đó có *biểu diễn được* lời giải của developer hay không.

### 1.2. Câu hỏi: LLM chọn sai hay viết sai?

Giả sử một LLM thất bại ở bài Move Method. Có hai cách giải thích rất khác nhau: LLM *chọn sai* lớp đích, hoặc LLM chọn đúng nhưng *viết sai mã* (quên cập nhật lời gọi, quên import, truy cập thành viên `private`…). Hai cách giải thích dẫn tới hai hướng cải tiến khác nhau: cải thiện khả năng ra quyết định (RAG, ranking, nhiều agent), hay thay khâu thực thi bằng công cụ tất định.

Các công trình trước trả lời câu hỏi này theo hai cách, và cả hai đều có điểm yếu. Cách thứ nhất là **phân loại lỗi thủ công** hoặc bằng LLM-as-judge, vốn chủ quan; trên benchmark Who&When, phương pháp tự động tốt nhất chỉ xác định đúng bước gây lỗi ở 14,2% trường hợp [30]. Cách thứ hai là **giả định kiến trúc**: chuỗi công cụ EM-Assist, MM-assist và RefactoringMirror để LLM đề xuất và IDE thực thi [4, 6, 3], nhưng không đo xem tách như vậy đóng góp bao nhiêu so với để LLM tự viết mã. Trong sửa lỗi, kỹ thuật gần nhất là *thay oracle cho một khâu*: cho Claude 2 đúng các file cần sửa nâng tỷ lệ giải SWE-bench từ 1,96% lên 4,80% [24], và ngay cả với định vị hoàn hảo, các hệ RAG-APR vẫn dưới 50% [29]. Các thí nghiệm này chỉ thay một khâu, theo một chiều.

Chúng tôi **đo trực tiếp** bằng một thí nghiệm hoán đổi phản thực tế: trên cùng một instance, lần lượt thay người quyết định (LLM ↔ developer) và người thực thi (LLM ↔ engine tất định), cộng thêm một nhánh heuristic không dùng LLM. Thiết kế giai thừa này cho phép quy phần chênh lệch thành công về quyết định, về thực thi, và về chính oracle.

### 1.3. Hai hiện tượng làm đổi cách đọc benchmark

Trong lúc dựng harness, chúng tôi gặp hai hiện tượng làm thay đổi cách đọc mọi con số trên benchmark:

1. Giao ước đầu ra của prompt không biểu diễn được quyết định của developer ở 75% bài Move, nhưng oracle vẫn chấm "thành công" cho lời giải khác hoàn toàn.
2. Lời giải của chính developer không phải lúc nào cũng qua được cổng.

Hai hiện tượng này biến câu hỏi "LLM chọn sai hay viết sai?" thành một câu hỏi rộng hơn: *benchmark đang thưởng cho điều gì?* Chúng tôi trả lời bằng năm câu hỏi nghiên cứu: RQ1 (oracle chấp nhận và từ chối điều gì), RQ2 (quy kết lỗi quyết định/thực thi), RQ3 (hiệu quả của ReStep so với các baseline cùng ngân sách), RQ4 (bao nhiêu "thành công" khớp với developer) và RQ5 (chi phí).

### 1.4. Đóng góp

- **C0: kiểm toán oracle.** Đo giới hạn của giao ước đầu ra và trần khả thi của lời giải developer dưới chính cổng của benchmark (mục 4, RQ1). Theo khảo sát của chúng tôi, đây là lần đầu tỷ lệ qua cổng của lời giải developer và tính "biểu diễn được" của giao ước được đo cho một benchmark refactoring.
- **C1: quy kết lỗi bằng hoán đổi** với năm nhánh A/B/C/D/Z trên cùng instance (mục 5, RQ2). Theo khảo sát của chúng tôi (không đầy đủ), chưa có công trình nào hoán đổi cả bên quyết định lẫn bên thực thi theo hai chiều cho refactoring.
- **C2: ReStep**, LLM chỉ quyết định, engine thực thi, cùng các baseline công bằng: ứng viên giống hệt (Acand), vòng phản hồi compiler (CFL) và Best-of-N (BoN), có ngân sách lời gọi và lần kiểm tra ngang nhau (mục 6, RQ3, RQ5).
- **C3: Aligned Success**, metric kết hợp cổng chính thức với độ khớp quyết định của developer, áp lên mọi nhánh chúng tôi chạy (mục 7, RQ4).

Về phương pháp luận, nghiên cứu được **đăng ký trước** (giả thuyết H1–H5, tiêu chí bác bỏ, metric, quy tắc loại trừ được chốt và băm sha256 trước khi chạy nhánh LLM nào ở cổng chính thức), mọi thay đổi sau ngày chốt được ghi trong nhật ký kèm lý do và **chiều thiên lệch**, mọi so sánh dùng **kiểm định ghép cặp** McNemar chính xác với hiệu chỉnh Holm, và toàn bộ bản ghi từng instance cùng log build được lưu để tái lập.

### 1.5. Cấu trúc bài

Mục 2 trình bày bối cảnh SWE-Refactor. Mục 3 tổng quan công trình liên quan theo sáu chủ đề. Mục 4–7 lần lượt trình bày kiểm toán oracle, thiết kế hoán đổi, ReStep và Aligned Success. Mục 8 mô tả thiết lập thực nghiệm, mục 9 báo cáo kết quả. Mục 10 thảo luận và đối chiếu với các công trình liên quan, mục 11 phân tích các đe dọa tính hợp lệ, mục 12 nêu phạm vi và hướng phát triển, mục 13 kết luận.

---

## 2. Bối cảnh

**SWE-Refactor.** Benchmark được xây bằng cách khai thác commit refactoring bằng RefactoringMiner, lọc bằng PurityChecker để chỉ giữ refactoring thuần mức method, bổ sung ngữ cảnh repository bằng Eclipse JDT, rồi compile với nhiều JDK và chạy test dưới JaCoCo; commit có mã refactoring không được test nào chạm tới bị loại [1]. Kết quả là 1.099 instance gồm Extract Method 441, Move Method 410, Extract And Move 142, Inline 71, Move And Rename 21, Move And Inline 14. Mỗi instance có mã trước refactoring, mã của developer sau refactoring, lệnh build và JDK. Các loại có yếu tố Move chiếm hơn một nửa benchmark.

**Tiêu chí thành công.** Một đầu ra thành công khi được compile và qua test, **và** RefactoringMiner phát hiện đúng loại refactoring yêu cầu; CodeBLEU so với mã developer được báo cáo nhưng không nằm trong tiêu chí [1]. RefactoringMiner là công cụ phát hiện refactoring có độ chính xác cao (precision 99,6%, recall 94% trên 7.226 refactoring đã được chuyên gia kiểm tra ở bản 2.0 [8]), nên nó là oracle tốt cho câu hỏi "refactoring *có xảy ra* không". Nó không trả lời câu hỏi "refactoring có *đúng ý developer* không".

**Giao ước đầu ra cho Move.** Với Move, prompt bắt buộc đầu ra gồm ba khối: đường dẫn file đích, method chuyển đi dưới dạng `public static`, và method gốc gọi sang lớp đích (giao ước *static-delegate*) [1]. Harness chèn method vào trước dấu `}` cuối của file đích và **từ chối file đích trùng file nguồn**. Chính paper gốc ghi nhận một số "thành công" của multi-agent là quá khớp với test, chẳng hạn method rỗng vẫn compile [1]; phần Hạn chế của paper không bàn tới tính hợp lệ của oracle.

---

## 3. Công trình liên quan

Chúng tôi tổ chức công trình liên quan theo sáu chủ đề. Mỗi chủ đề kết thúc bằng một đoạn chỉ rõ bài này khác ở đâu. Việc khảo sát dựa trên tìm kiếm có chủ đích (vài chục truy vấn), không phải tổng quan hệ thống, nên các khẳng định "chưa có công trình nào" đều phải hiểu là "theo khảo sát của chúng tôi".

### 3.1. Benchmark refactoring và tính hợp lệ của oracle

Các benchmark refactoring hiện có chấm theo ba kiểu. Kiểu thứ nhất là *test + kiểm tra AST về loại refactoring*: RefactorBench gồm 100 tác vụ refactoring đa file viết tay trên các repository Python, chấm bằng unit test dựa trên AST, mỗi tác vụ có ba mức cụ thể của chỉ dẫn [12]; RefactorPlatform dựng harness có kiểm soát trên chính 100 tác vụ này và cho thấy chia khối theo AST hơn chia theo cửa sổ token 25–30 điểm %, còn một agent RAG gọn đạt 86% so với 66% của cách ủy thác cho sub-agent [13]; SWE-Refactor thuộc kiểu này [1]. Kiểu thứ hai là *test + luật tĩnh về mẫu mong muốn*: CodeTaste gồm 100 instance từ 87 repository ở 6 ngôn ngữ, đo Alignment = Pass × tỷ lệ tuân thủ chỉ dẫn [11]. Kiểu thứ ba là *phát hiện rồi áp lại* bằng engine (RefactoringMirror [3], xem 3.3).

Song song, có một dòng nghiên cứu ngày càng dày về tính hợp lệ của oracle trên các benchmark kiểu SWE-bench. PatchDiff so sánh vi sai bản vá với bản vá chuẩn và thấy 29,6% bản vá hợp lý hành xử khác bản vá chuẩn, trong đó 28,6% chắc chắn sai khi kiểm tra thủ công [14]. SWE-ABS làm mạnh test cho 50,2% bài của SWE-bench Verified và khiến agent dẫn đầu tụt hạng [15]. SWE-Bench+ và UTBoost cũng báo cáo các vấn đề về test yếu và rò rỉ lời giải [16, 17]. Trong sửa lỗi tự động, Qi và cộng sự cùng Smith và cộng sự đã chỉ ra từ 2015 rằng bản vá qua test thường quá khớp với test [19, 20]. Về phía khả năng dựng lại, các nghiên cứu về snapshot Java lịch sử cho thấy phần lớn lịch sử thay đổi không compile được nguyên trạng, chủ yếu vì phụ thuộc biến mất [22], và các benchmark kiểu SWE-bench mới hơn coi việc chạy bản vá chuẩn qua harness là bước xây dựng bắt buộc [21]. Ở phía định dạng, ràng buộc định dạng đầu ra được ghi nhận là làm giảm chất lượng suy luận của LLM [23].

**Khác biệt của bài này.** Gần như toàn bộ tài liệu về oracle đo *dương tính giả* (lời giải sai được chấp nhận). Chúng tôi đo thêm hai chiều mà, theo khảo sát của chúng tôi, chưa được đo cho benchmark refactoring: *âm tính giả* (lời giải của developer bị cổng từ chối, mục 4.3) và *tính biểu diễn được của giao ước* (giao ước đầu ra không chứa được quyết định của developer, mục 4.2). Gần nhất với điểm thứ hai là tiêu chí "test lọc bỏ lời giải hợp lệ" của SWE-bench Verified [18] và thừa nhận của CodeTaste rằng một lựa chọn của con người không bao phủ mọi quyết định hợp lệ [11].

### 3.2. Phương pháp refactoring bằng LLM

Các phương pháp refactoring bằng LLM có thể xếp theo mức độ "LLM tự viết mã". Ở một đầu là prompt đơn: Shirafuji và cộng sự dùng few-shot với GPT-3.5 để đơn giản hóa chương trình Python, sinh nhiều ứng viên rồi lọc, một dạng sớm của Best-of-N [36]; Cordeiro và cộng sự đánh giá StarCoder2 trên 30 dự án Java và so mức giảm code smell với developer [37]. Ở giữa là các hệ dùng công cụ để *hướng dẫn* LLM: iSMELL ghép nhiều bộ phát hiện smell chuyên gia (gồm Feature Envy, động cơ của Move Method) vào prompt để LLM refactor [35]. Ở đầu kia là các hệ đa agent có vòng sửa: RefAgent dùng bốn agent (lập kế hoạch, sinh mã, compiler, tester) với vòng phản hồi compile và test kéo dài tới 20 lượt [34].

MANTRA là phương pháp gần nhất với bài này về thiết lập: cùng model gpt-4o-mini-2024-07-18, cùng Java, cùng sáu loại refactoring mức method, cùng tiêu chí compile ∧ test ∧ RefactoringMiner [2]. MANTRA kết hợp RAG theo ngữ cảnh, ba agent Developer/Reviewer/Repair và học tăng cường bằng lời, đạt **582/703 (82,8%)** so với 61/703 (8,7%) của prompt thô. Ablation cho thấy bỏ agent Reviewer (agent chạy RefactoringMiner và gửi phản hồi) làm số thành công giảm 61,9%, bỏ agent Repair (tối đa 20 lần sửa) giảm 50,7% [2]. Nói cách khác, sức mạnh của MANTRA đến chủ yếu từ vòng kiểm tra và sửa, trong khi LLM vẫn tự viết toàn bộ mã.

Về chi phí của vòng sửa, Self-Debugging báo cáo mức tăng tới 12% và hiệu quả mẫu tương đương sinh nhiều hơn 10 lần ứng viên [33], nhưng Olausson và cộng sự chỉ ra rằng khi tính cả chi phí, self-repair nhiều khi không hơn lấy mẫu độc lập, nhất là khi ngân sách nhỏ, và bị giới hạn bởi chất lượng phản hồi [32].

**Khác biệt của bài này.** Các phương pháp trên đều để LLM viết mã refactoring rồi tìm cách sửa mã đó. ReStep không cho LLM viết mã cho bước đã có engine: đầu ra của LLM chỉ là một JSON xếp hạng ứng viên. Vì MANTRA và RefAgent dùng vòng sửa tới 20 lượt, chúng tôi đặt hai baseline ở cùng ngân sách nhỏ với ReStep (CFL ≤ 3 vòng phản hồi compiler, BoN ≤ 3 mẫu) và báo cáo chi phí theo số lời gọi, đúng tinh thần đánh giá có tính chi phí của [32].

### 3.3. LLM đề xuất, công cụ thực thi

Ý tưởng tách "LLM quyết định" khỏi "công cụ tất định thực thi" đã xuất hiện ở nhiều nơi. Trong refactoring, nhóm của Dig, Tsantalis và cộng sự xây một chuỗi trợ lý IntelliJ theo cùng công thức. EM-Assist để LLM sinh ứng viên Extract Method, dùng phân tích tĩnh của IDE loại ứng viên không hợp lệ, xếp hạng phần còn lại và để IntelliJ thực thi; nghiên cứu hình thành cho thấy 57,4% gợi ý thô của LLM chứa đoạn không hợp lệ để extract, và trên 1.752 Extract Method thật, recall top-5 đạt 53,4% so với 39,4% của công cụ tĩnh tốt nhất [4, 5]. **MM-assist** làm điều tương tự cho Move Method: trong 2.016 gợi ý của LLM, tới 80% là ảo giác; công cụ lọc lớp đích ảo giác bằng precondition của IntelliJ, dùng embedding và RAG nhận biết refactoring, để LLM xếp hạng, rồi để IDE thực thi; recall cải thiện 1,7 lần trên benchmark phổ biến và ít nhất 2,4 lần trên 210 refactoring nguồn mở gần đây, 82,8% gợi ý được 30 người dùng đánh giá tích cực [6]. CoRenameAgent mở rộng sang rename phối hợp, để agent suy ra phạm vi và gọi API refactoring của IntelliJ, đạt F1 cao hơn RENAS 2,3–3,1 lần [7].

RefactoringMirror đi theo hướng ngược lại: để LLM refactor tự do, phát hiện các refactoring LLM đã làm rồi *áp lại* chúng bằng engine IntelliJ đã được kiểm thử. Trong cùng nghiên cứu, 13/176 lời giải của ChatGPT là không an toàn (đổi chức năng hoặc lỗi cú pháp), còn RefactoringMirror nhận diện và áp lại chính xác **94,3%** refactoring của LLM và tránh được mọi lời giải lỗi [3]. Ngoài refactoring, MELT và PyCraft dùng LLM để sinh ví dụ, từ đó suy ra luật biến đổi Comby để công cụ tất định thực thi [41, 42]; AutoClean của Uber giao các phép viết lại tất định cho PolyglotPiranha với nguyên tắc "công cụ tĩnh xử lý tốt các phép viết lại tất định; AI hữu ích nhất cho quyết định lan truyền" [40]. Ở chiều ngược lại, hệ di trú mã của Google để công cụ tất định tìm vị trí cần sửa và LLM sinh chỉnh sửa, với 74,45% thay đổi do LLM tạo [43]; CodePlan dùng phân tích phụ thuộc tất định để lập kế hoạch cho các chỉnh sửa của LLM [27].

**Khác biệt của bài này.** Chúng tôi ghi nhận rõ **MM-assist [6] là tiền lệ trực tiếp cho công thức "ứng viên đã lọc precondition + LLM xếp hạng" mà ReStep dùng.** Điểm khác của ReStep nằm ở ba chỗ. (a) Engine của ReStep là engine static-delegate tất định viết riêng cho giao ước của benchmark, không phải thao tác move của IDE. (b) ReStep được đánh giá đầu-cuối trên SWE-Refactor dưới cổng compile ∧ test ∧ RefactoringMiner, còn MM-assist báo cáo recall của lớp đích. (c) Quan trọng nhất, các hệ trên *giả định* phép tách quyết định/thực thi là có lợi; chúng tôi *đo* phép tách đó bằng cách hoán đổi cả hai bên trên cùng instance, với các nhánh đối chứng có cùng thông tin (Acand) và cùng ngân sách (CFL, BoN). Khác với RefactoringMirror, ReStep dùng engine từ đầu chứ không áp lại sau khi LLM đã viết mã.

### 3.4. Quy kết lỗi và thay thế oracle

Bằng chứng rằng lỗi chỉnh sửa mã của LLM có phần lớn nằm ở khâu thực thi đến từ nhiều nguồn. Trong SWE-agent, chỉ riêng giao diện chỉnh sửa đáng giá 7,7 điểm trên SWE-bench Lite (18,0% xuống 10,3% khi bỏ lệnh edit); 51,7% quỹ đạo có ít nhất một lần chỉnh sửa thất bại, xác suất cuối cùng thành công giảm từ 90,5% xuống 57,2% sau một lần chỉnh sửa hỏng, và 23,4% bài không giải được là do chuỗi chỉnh sửa hỏng [25]. Trên benchmark refactoring 89 bài của Aider, chỉ đổi định dạng chỉnh sửa sang unified diff đã nâng GPT-4 Turbo từ 20% lên 61% [28]. Agentless cho thấy một pipeline cố định định vị → sửa → kiểm tra đạt 32,00% trên SWE-bench Lite với chi phí $0,70 mỗi bài [26].

Về phương pháp quy kết, cách phổ biến trong kỹ thuật phần mềm là *thay oracle cho một khâu*: SWE-bench dùng oracle retrieval làm cận trên (1,96% → 4,80% với Claude 2) [24]; Zhao và cộng sự cho các hệ RAG-APR định vị hoàn hảo và thấy thành công vẫn dưới 50% [29]. Trong hệ đa agent, Who&When chú thích agent và bước gây lỗi trên log của 127 hệ, và cho thấy quy kết tự động rất kém tin cậy (53,5% đúng agent, 14,2% đúng bước) [30]; AgenTracer dán nhãn bước gây lỗi bằng *phát lại phản thực tế* (thay một bước bằng hành động đã sửa rồi mô phỏng lại) [31].

**Khác biệt của bài này.** Thí nghiệm hoán đổi của chúng tôi là phiên bản *can thiệp, giai thừa* của ý tưởng oracle retrieval và phát lại phản thực tế: thay ở mức khâu chứ không ở mức bước, thay cả hai khâu theo cả hai chiều (quyết định ∈ {LLM, developer} × thực thi ∈ {LLM, engine}), và mỗi yếu tố có oracle tất định (lớp đích thật của developer, engine thực thi). Cách này tránh hẳn sự kém tin cậy của quy kết bằng LLM-as-judge [30]. Theo khảo sát của chúng tôi (không đầy đủ), chưa có công trình SE nào chạy đủ thiết kế 2×2 này.

### 3.5. Bảo toàn hành vi và metric đồng thuận với developer

Tính đúng của refactoring có hai mặt: bảo toàn hành vi và chất lượng thiết kế. Về bảo toàn hành vi, như đã nêu, test bỏ sót khoảng một phần năm refactoring không tương đương [10] và chỉ phủ khoảng 22% mã bị refactor trong dự án thật [44]. Bản thân engine refactoring của IDE cũng có lỗi: kiểm thử tự động engine của Eclipse, NetBeans và JastAdd tìm thấy 57 lỗi gây lỗi compile và 63 lỗi đổi hành vi [45]; nghiên cứu hệ thống đầu tiên trên 518 lỗi engine của Eclipse, IntelliJ IDEA và NetBeans cho thấy Extract (28,76%), Inline (16,99%) và Move (15,44%) là ba loại dễ lỗi nhất, với 66 lỗi đổi hành vi [46]. RefactoringMiner rất chính xác ở các loại đơn (precision và recall khoảng 0,98–0,99 cho Move Method và Extract Method) nhưng recall cho Extract And Move Method chỉ 0,701 trên benchmark của chính công cụ [8, 9].

Về đồng thuận với developer, các công trình khuyến nghị refactoring chấm bằng việc khớp với *một* lựa chọn của developer. EM-Assist coi một gợi ý Extract Method là khớp khi dòng đầu và dòng cuối lệch trong khoảng 1–3% độ dài method [4]; GEMS đối chiếu với tập câu lệnh chuẩn [54]. MANTRA báo cáo hai mức: thành công, rồi *giống hệt* refactoring của developer, và chỉ **105/582 (18%)** thành công của MANTRA giống hệt developer [2]. CodeTaste định nghĩa thành công là khớp lựa chọn của con người và cho thấy con số sụp từ 69,6% (khi được chỉ dẫn cụ thể) xuống 7,9% (chế độ trực tiếp, chỉ biết vùng cần refactor), 15,1% khi lập kế hoạch và 20,6% khi chọn kế hoạch bằng oracle; chính các tác giả thừa nhận Alignment "không bắt được mọi quyết định refactoring hợp lệ", và bộ luật của họ đồng thuận với chuyên gia 80% (κ = 0,60) [11].

**Khác biệt của bài này.** Aligned Success gần với cách báo cáo hai mức của MANTRA, nhưng (i) đòi *cả* cổng chính thức *lẫn* khớp quyết định cấu trúc (Move: khớp file và kiểu đích; Extract: Jaccard tập câu lệnh ≥ 0,8, một dạng tương tự theo tập của dung sai dòng ở EM-Assist), (ii) được tính trên *mọi* nhánh, kể cả baseline không dùng LLM, và (iii) được đặt cạnh phép đo tính biểu diễn được của giao ước, nên có thể tách "không khớp vì chọn khác" khỏi "không khớp vì không được phép khớp". Theo khảo sát của chúng tôi, chưa có công trình nào kết hợp một cổng đúng đắn với một cổng đồng thuận theo cách này trên toàn bộ một benchmark.

### 3.6. Khuyến nghị Move Method

Khuyến nghị Move Method có lịch sử dài. JDeodorant dùng khoảng cách Jaccard giữa method và các lớp [48]; JMove dùng tập phụ thuộc, và trên 195 cơ hội Move Method tổng hợp, precision của JMove nằm trong khoảng 21–32% còn JDeodorant tối đa 15% [47]; MethodBook dùng mô hình chủ đề quan hệ và cho 80 developer đánh giá gợi ý [49]; PathMove dùng biểu diễn đường đi kiểu code2vec, đạt precision trung bình 0,376 trên tập JMove và lập luận rằng precision quan trọng hơn recall trong thực tế [50]. Các phương pháp học sâu phát hiện Feature Envy và gợi ý lớp đích [51], trong đó feTruth huấn luyện trên các Move thật do RefactoringMiner khai thác nhưng phải lọc dương tính giả bằng heuristic và cây quyết định [52]; HMove dùng mạng nơ-ron siêu đồ thị kết hợp LLM kiểm tra precondition [53]. MM-assist [6] là đại diện mới nhất, kết hợp LLM, IDE và embedding. Một quan sát xuyên suốt là kết quả trên tập *tổng hợp* (chuyển method về lớp gốc) cao hơn hẳn trên Move *thật* của developer.

**Khác biệt của bài này.** Bộ xếp hạng heuristic của ReStep không phải đóng góp chính; nó là baseline Z và là nguồn ứng viên. Điều chúng tôi bổ sung là đo xem recall của bộ xếp hạng phụ thuộc vào giao ước đến mức nào (Recall@5 từ 0,17 lên 0,66 khi nới giao ước, mục 9.4), và chỉ ra rằng trên SWE-Refactor, một heuristic có thể thắng LLM theo metric chính thức nhưng thua xa về đồng thuận với developer.

---

## 4. Kiểm toán oracle (RQ1)

### 4.1. Harness tái lập

Harness của chúng tôi làm đúng như mô tả trong mục 3.2 của paper gốc [1]:
- Ghép đầu ra vào repository ở commit trước refactoring.
- RefactoringMiner phải phát hiện đúng loại.
- Chạy `compileCommand` của benchmark (build + test) với đúng JDK.

Lỗi hạ tầng (mạng, khóa cache, timeout do quá tải) được nhận diện từ log và chạy lại tối đa 3 lần. Sau 3 lần mà vẫn lỗi hạ tầng thì loại khỏi so sánh: dưới 1% mỗi nhánh. Quy tắc phân loại lỗi hạ tầng được áp dụng như nhau cho mọi nhánh; hai lần chỉnh quy tắc này trong lúc chạy (mục 8.4) đều nhằm *không* xếp nhầm thất bại thật (lỗi compile, test đỏ, vi phạm Checkstyle) thành lỗi hạ tầng, vì xếp nhầm như vậy sẽ thiên vị các nhánh hay sinh mã sai.

### 4.2. Giao ước không biểu diễn được quyết định của developer

- **308/410 bài Move (75%)** là developer chuyển method sang một kiểu nằm **trong cùng file** (lớp lồng hoặc lớp bao ngoài). Giao ước static-delegate cấm file đích trùng file nguồn, nên không phương pháp nào làm đúng ý developer được.
- Kiểm tra precondition của engine trên lớp đích của developer: 313/431 khả thi về mặt cơ học. Tuy vậy, lớp đó chỉ nằm trong tập ứng viên hợp lệ theo giao ước ở **67/431** bài.

Hệ quả là trên phần lớn bài Move, "thành công" theo benchmark *bắt buộc* phải là một lời giải khác với developer. Đây là một dạng âm tính giả mang tính cấu trúc: oracle không chỉ có thể chấp nhận lời giải sai, mà còn không có chỗ cho lời giải đúng.

### 4.3. Lời giải của developer qua cổng (P1)

Chạy chính commit của developer qua cổng strict trên mẫu 100 bài: **44/100 qua**; 7 bài lỗi hạ tầng ở mọi lần chạy, nên trên 93 bài xác định được tỷ lệ là **47,3% (Wilson 95%: 37,5–57,4%)**. Như vậy khoảng một nửa benchmark không thể giải "đúng như developer" dưới chính cổng của nó.

Paper gốc kiểm tra commit của developer ở bước khai thác (compile và chạy test) nhưng, theo chúng tôi đọc, không cho lời giải developer đi qua toàn bộ cổng chấm đầu ra của LLM (giao ước + RefactoringMiner + build + test) [1]. P1 chính là phép kiểm tra đó.

### 4.4. Vì sao số tái lập không so trực tiếp với số đã công bố

Simple prompt tái lập của chúng tôi đạt 116/1.099, trong khi paper gốc báo cáo 438/1.099 cho cùng model [1]. Chúng tôi **không** coi đây là một phép so sánh cùng điều kiện, và cũng không dùng số công bố làm baseline. Theo mã chấm đã công bố, các dự án Gradle được build với `-x test`, tức bỏ qua bước chạy test, còn cổng strict của chúng tôi chạy đúng `compileCommand` của benchmark gồm cả test; ngoài ra chúng tôi gọi model qua OpenRouter và phải dựng lại prompt cho khoảng 28% instance không có prompt lưu (mục 8.4). Vì vậy toàn bộ so sánh trong bài là so sánh **ghép cặp, cùng cổng, cùng model** giữa các nhánh do chính chúng tôi chạy. Phép chấm lại đầu ra đã công bố dưới cổng của chúng tôi (P4b) chưa hoàn tất trên đủ tập nên theo nguyên tắc số liệu (mục 8.1) không được báo cáo.

**Trả lời RQ1.** Oracle chấp nhận lời giải khác quyết định của developer, và giao ước đầu ra chặn lời giải đúng ở phần lớn bài Move. Trần của benchmark dưới giao ước gốc thấp hơn nhiều so với 100%.

---

## 5. Thiết kế hoán đổi (RQ2)

Ý tưởng cốt lõi: một lời giải refactoring được tạo bởi hai vai trò, *người quyết định* (chọn lớp đích, chọn đoạn mã cần extract) và *người thực thi* (viết mã hiện thực quyết định đó). Bằng cách hoán đổi từng vai trò giữa LLM, developer, heuristic và engine tất định trên **cùng một instance**, chúng tôi đo được đóng góp của từng vai trò mà không cần phân loại lỗi thủ công.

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

Từ các nhánh này, chúng tôi định nghĩa trước (trong `PREREGISTRATION.md`) các đại lượng quy kết: *lợi ích engine* S(C) − S(A); *lợi ích quyết định hoàn hảo khi LLM tự viết mã* S(B) − S(A); *lỗi thực thi thuần của LLM* 1 − S(B); *chi phí quyết định của LLM* S(D) − S(C); và *giá trị LLM so với heuristic* S(C) − S(Z). Nhánh Acand là đối chứng quan trọng cho tính công bằng: nó nhận **đúng** danh sách ứng viên mà C nhận, nên chênh lệch C − Acand cô lập tác dụng của việc đổi người thực thi khỏi tác dụng của thông tin ứng viên. CFL và BoN là hai cách phổ biến nhất để "cứu" mã do LLM viết (vòng sửa kiểu MANTRA/RefAgent [2, 34] và lấy mẫu kiểu [36]), được giới hạn cùng ngân sách với ReStep.

Năm giả thuyết được đăng ký trước kèm tiêu chí bác bỏ: H1 (thay bên thực thi tăng thành công khi giữ nguyên thông tin, C vs Acand), H2 (thông tin ứng viên tự nó không giải thích phần lớn lợi ích), H3 (quyết định hoàn hảo giúp ít khi LLM vẫn tự viết mã), H4 (engine không thua vòng phản hồi lỗi cùng ngân sách) và H5 (LLM có giá trị so với heuristic không dùng LLM).

---

## 6. ReStep

**Nguyên lý:** LLM chỉ chọn trong tập ứng viên đã kiểm tra precondition và trả về JSON (`ranking`, `new_name`). Engine tất định thực thi. Mỗi bước qua thang kiểm tra: parse → cấu trúc → RefactoringMiner → build + test. Công thức "ứng viên đã lọc precondition + LLM xếp hạng" kế thừa trực tiếp từ MM-assist [6]; điểm mới của ReStep nằm ở engine tất định cho giao ước của benchmark, ở thang kiểm tra theo bước và ở việc được đánh giá đầu-cuối trong một thiết kế hoán đổi có đối chứng.

- **Ứng viên:** lớp xuất hiện trong kiểu tham số, kiểu field, kiểu được truy cập trong thân method, kiểu trả về, lớp cùng package. Lọc bằng precondition của engine, xếp hạng bằng heuristic.
- **Engine static-delegate:** sao chép method vào lớp đích thành `public static`; nếu dùng thành viên instance thì thêm tham số `self` và viết lại `this`; nâng truy cập chỉ-đọc tới thành viên `private` thành tham số; bổ sung import; thay thân method gốc bằng lời gọi delegate.
- **Dự phòng:** khi engine không áp dụng được, hoặc với các loại refactoring chưa có engine (Extract, Inline), ReStep dùng đầu ra của LLM, đi qua cùng thang kiểm tra.
- **Giao ước mở rộng:** cho phép đích là kiểu lồng hoặc kiểu bao ngoài trong cùng file. Tên kiểu đọc từ vỏ `class X { … }` của khối mã.

Tỷ lệ đường đi (1.099 bài): engine 346, dự phòng 85, không có engine cho loại đó 668.

Thiết kế này có hai hệ quả đáng chú ý. Thứ nhất, LLM không bao giờ phải sinh mã cho phép Move, nên các lỗi thực thi kiểu "chỉnh sửa hỏng" [25] bị loại khỏi đường engine theo cấu trúc chứ không phải bằng vòng sửa. Thứ hai, vì ReStep đi đường dự phòng ở các loại chưa có engine, mọi lợi thế của ReStep trên Extract hay Inline (nếu có) không thể đến từ engine; điều này giúp đọc kết quả theo loại một cách minh bạch.

---

## 7. Aligned Success

| Loại | Điều kiện "khớp developer" |
|---|---|
| Move, Move And Rename | Cùng file **và** cùng kiểu đích (kể cả kiểu lồng) |
| Extract | Jaccard giữa tập câu lệnh bị extract và tập developer extract ≥ 0,8 |
| Extract And Move | Cùng lớp đích **và** Jaccard ≥ 0,8 |
| Inline | Chưa cài (SiteMatch), tính AS = 0. **AS là cận dưới** |

**Aligned Success (AS)** = thành công chính thức **và** khớp developer. Metric tính được trên mọi đầu ra mà không cần gọi LLM.

Chúng tôi gọi AS là "đồng thuận với developer", không gọi là "độ đúng". Một lớp đích khác developer vẫn có thể là một thiết kế hợp lý; các công trình trước cũng thừa nhận điều này và bổ sung bằng nghiên cứu người dùng [6, 11, 49]. Vì vậy AS nên được đọc như một **cận dưới** của số lời giải chấp nhận được, và là thước đo bổ sung, không thay thế cho thành công chính thức. Ngưỡng Jaccard 0,8 trên tập câu lệnh là lựa chọn của chúng tôi; nó đóng vai trò tương tự dung sai 1–3% độ dài method của EM-Assist [4], và theo khảo sát của chúng tôi chưa có quy ước chung cho ngưỡng này.

---

## 8. Thiết lập thực nghiệm

### 8.1. Dữ liệu, model và nguyên tắc số liệu

- **Dữ liệu:** toàn bộ 1.099 instance (Zenodo v4) cho mọi kết quả chính. Riêng phần phương sai (mục 9.7) dùng pilot 200 bài phân tầng theo loại (37 bài mỗi tầng) và 85 bài Move cho giao ước mở rộng.
- **Model:** `gpt-4o-mini-2024-07-18` qua OpenRouter, temperature 0. Full chạy một lần; pilot chạy 3 lần (rep 0–2). Chúng tôi chọn đúng model mà SWE-Refactor và MANTRA dùng cho thí nghiệm chính [1, 2].
  - 4 instance hibernate-orm có prompt khoảng 130k token theo ước tính của OpenRouter (113k token thật), vượt giới hạn 128k của OpenRouter. Với các bài này, chúng tôi cắt khối "Project Structure", giữ các file gần file nguồn nhất.

> **Nguyên tắc số liệu.** Bài chỉ giữ những kết quả chúng tôi tự chạy **trọn vẹn từ đầu đến cuối** (tự sinh đầu ra và tự chấm trên đủ tập dữ liệu đã định), liệt kê ở Phụ lục A. Không dùng số tự báo cáo của paper gốc làm kết quả, không dùng đầu ra đã công bố trên Zenodo, và không dùng các lượt chạy chưa xong. Số liệu của công trình khác chỉ xuất hiện ở mục 1, 3 và 10 để đặt bối cảnh, không được trộn vào bảng kết quả.

### 8.2. Ngân sách và tính công bằng giữa các nhánh

- **Ngân sách:** ReStep ≤ 3 lần xác minh; CFL ≤ 3 vòng phản hồi; BoN ≤ 3 mẫu. Số lời gọi LLM trung bình mỗi instance (Full, giao ước gốc): A 1,00; C 1,04; CFL 1,96; BoN 1,99; D, Z 0.
- **Thông tin ngang bằng:** Acand nhận đúng danh sách ứng viên của C; ở giao ước mở rộng, các nhánh LLM tự viết mã được thêm đúng một câu chỉ dẫn để có cùng khả năng biểu diễn như engine.
- **Cổng chấm cuối giống nhau cho mọi nhánh:** RefactoringMiner ∧ build ∧ test của benchmark. Kiểm tra *trong vòng* của các nhánh có vòng lặp chỉ gồm parse, cấu trúc và RefactoringMiner, không compile, không test.
- **Chạy lại baseline:** nhánh A được chạy lại, không dùng số đã công bố làm nhánh so sánh.
- **Loại trừ:** không loại instance nào dựa trên kết quả của một nhánh cụ thể; lỗi hạ tầng được xử lý giống nhau cho mọi nhánh.

### 8.3. Thống kê

- **Thống kê:** McNemar chính xác trên cặp, hiệu chỉnh Holm, khoảng tin cậy Wilson 95%. Mọi so sánh phương pháp đều ghép cặp trên các instance mà cả hai nhánh có kết quả xác định, và báo cáo số cặp bất đồng (thắng / thua) chứ không chỉ tỷ lệ gộp.
- **Chi phí:** tổng chi phí API cho toàn bộ thực nghiệm khoảng **$26,6**.
- **Kiểm tra tuần tự = song song (Cổng 0):** chạy D và Z (không gọi LLM) trên 20 bài theo hai chế độ. **Không đạt:** 35/40 cặp khớp, 5 cặp khác (mục 11.1).

### 8.4. Đăng ký trước và nhật ký thay đổi

Kế hoạch thí nghiệm (câu hỏi, giả thuyết H1–H5 và tiêu chí bác bỏ, các nhánh và điều kiện ngang bằng, metric, quy tắc loại trừ, thống kê, thứ tự các cổng) được chốt ngày 15/11/2026, **trước** khi chạy bất kỳ nhánh LLM nào ở cổng chấm chính thức, và được khóa bằng mã băm sha256 của file. Mọi thay đổi sau ngày chốt được ghi ở mục 9 của `PREREGISTRATION.md` với bốn trường: ngày, thay đổi, lý do, và ảnh hưởng tới nhánh nào. Điểm chúng tôi muốn nhấn mạnh là nhật ký **ghi rõ chiều thiên lệch** của từng sửa đổi. Ba ví dụ tiêu biểu:

- **Sửa cách dựng prompt** cho khoảng 28% instance không có prompt lưu (dùng dạng đa số của prompt đã lưu). Bản cũ làm nhánh A trượt 19/19 bài prompt dựng lại; lỗi này làm yếu mọi nhánh dùng prompt gốc nhưng không ảnh hưởng đường engine, tức **thiên lệch có lợi cho ReStep**. Mọi kết quả LLM trước đó bị lưu trữ riêng và chạy lại từ đầu.
- **Sửa bộ phân loại lỗi hạ tầng**: thất bại thật (spotless, compile, test đỏ, vi phạm Checkstyle) từng bị xếp nhầm là lỗi mạng, khiến chúng bị chạy lại rồi loại khỏi so sánh, **thiên lệch có lợi cho các nhánh hay sinh mã sai**. Sau khi sửa, các instance này quay lại mẫu số cho mọi nhánh.
- **Sửa prompt nhánh B cho Extract Method**: 338/440 bản ghi B cũ trượt RefactoringMiner vì LLM đặt method mới làm khối cuối, một lỗi cài đặt của nhánh chứ không phải tác dụng của quyết định. Chúng tôi chạy lại riêng B và **báo cáo cả B cũ lẫn B mới** (Bảng 2).

Các thu hẹp kế hoạch vì ngân sách và thời hạn (bỏ BoN ở giao ước mở rộng trên Full, P1 trên mẫu 100 bài thay vì 1.099) cũng được ghi trước khi có kết quả liên quan, và được phản ánh trong mục 11–12.

---

## 9. Kết quả

### 9.1. RQ2: Quy kết lỗi bằng hoán đổi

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
| Chi phí quyết định của LLM, S(D) − S(C) | −0,352 | +0,008 | Gốc: âm vì giao ước không biểu diễn được quyết định của developer (mục 4.2). Mở rộng: LLM chọn gần bằng developer |
| Giá trị LLM so với heuristic, S(C) − S(Z) | −0,044 (p = 0,013) | +0,026 (p = 0,24) | Theo metric chính thức, LLM không hơn heuristic |

**Với Extract Method**, nhánh B đã sửa prompt (xem PREREGISTRATION, mục 9) đạt **145/436 = 33,3% (Wilson 95%: 29,0–37,8%)**, so với A 83/436 = 19,0% trên cùng các bài (McNemar B thắng 78 / thua 16, p < 1e-10; 5 bài bị loại vì lỗi hạ tầng sau 3 lần chạy). AS của B trên Extract là 45 (B cũ: 6). Khác với Move, ở Extract việc *biết đoạn cần extract* giúp LLM rõ rệt.

**Trả lời RQ2.**
- Với Move: thất bại chủ yếu do thực thi (S(C) ≫ S(A) ở cả hai giao ước). Dưới giao ước gốc, S(B) ≈ S(A) khiến lỗi trông như *hoàn toàn* do thực thi; giao ước mở rộng cho thấy khi quyết định đúng được phép biểu diễn, chỉ riêng việc biết quyết định đó đã lấp gần một nửa khoảng cách A → C (S(B) − S(A) = +0,148 so với S(C) − S(A) = +0,325). Đây vẫn là kịch bản A trong đề xuất, nhưng ở mức yếu hơn.
- Với Extract: quyết định đóng góp đáng kể (S(B) ≈ 2 × S(A)).

Điểm đáng chú ý về phương pháp là kết luận "thực thi là nút thắt" chỉ có thể phát biểu đúng mức nhờ có *cả hai* giao ước. Nếu chỉ chạy giao ước gốc, thiết kế hoán đổi sẽ quy toàn bộ lỗi cho thực thi; chính việc nới giao ước làm lộ ra phần đóng góp của quyết định.

### 9.2. RQ3: Hiệu quả của ReStep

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

Với nhánh B, ký hiệu "x → y" ghi kết quả trước → sau khi sửa prompt Extract (mục 8.4).

**Bảng 3.** So sánh ghép cặp (McNemar, Holm).

| So sánh | n | Thắng / thua | Δ (điểm %) | p |
|---|---|---|---|---|
| C vs A | 1.095 | +169 / −9 | **+14,6** | < 1e-4 |
| C vs CFL | 1.095 | +136 / −17 | **+10,9** | < 1e-4 |
| C vs BoN | 1.090 | +178 / −67 | **+10,2** | < 1e-4 |
| BoN vs A | 1.092 | +79 / −29 | +4,6 | < 1e-4 |
| CFL vs A | 1.098 | +44 / −3 | +3,7 | < 1e-4 |
| C vs Acand (Move) | 429 | +116 / −16 | **+23,3** | < 1e-4 |
| Acand vs A (Move) | 430 | +70 / −12 | +13,5 | < 1e-4 |
| C vs Z (Move) | 429 | +17 / −36 | −4,4 | 0,013 |

ReStep hơn A, CFL và BoN rõ rệt khi chỉ dùng thêm 0,04 lời gọi LLM mỗi instance (CFL và BoN dùng gần gấp đôi). BoN mạnh nhất ở Extract (123 so với 86 của C, vì ReStep chưa có engine cho Extract và đi đường dự phòng ≈ A), nhưng gần như không giúp Move (22 so với 20 của A, 174 của C): lấy thêm mẫu không sửa được lỗi thực thi của LLM ở Move. Lợi thế của ReStep so với Acand cho thấy phần cải thiện **không** đến từ thông tin ứng viên: cùng danh sách ứng viên, LLM tự viết mã chỉ đạt 18%, còn engine đạt 42%.

**Trả lời RQ3.** Dưới cùng cổng và cùng model, ReStep gấp 2,4 lần simple prompt, 1,8 lần vòng phản hồi compiler và 1,7 lần Best-of-N. Phần lớn cải thiện tập trung ở Move (mục 9.3).

### 9.3. RQ4: Lách oracle và Aligned Success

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

**Bảng 5.** AS trên 1.099 bài, cổng strict.

| Phương pháp | Thành công | AS | AS / thành công |
|---|---|---|---|
| A: simple prompt (tái lập) | 116 | 19 | 16% |
| CFL | 157 | 20 | 13% |
| BoN | 166 | 24 | 14% |
| **C: ReStep** | **276** | **28** | 10% |

Extract And Move có AS = 0 ở mọi phương pháp. Tỷ lệ AS / thành công của ReStep (10%) tương đương các phương pháp khác. Tính trên số lần thử thì AS của ReStep cao nhất (28 so với 19–24), nhưng chênh lệch nhỏ: chỉ C vs A có p < 0,05 (+12/−3, p = 0,035; sau Holm không còn ý nghĩa).

**Trả lời RQ4.** Chỉ 10–16% số thành công của bất kỳ phương pháp nào khớp với quyết định của developer. Metric chính thức thưởng cho việc lách giao ước.

### 9.4. Nới giao ước: khi oracle cho phép làm đúng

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

Mẫu số giao ước mở rộng sau khi loại lỗi hạ tầng: D 430, Z 429, C 428, Acand 430, B 430, CFL 428, A 429. BoN không chạy ở giao ước mở rộng trên Full.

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

### 9.5. RQ5: Chi phí

| Nhánh | Lời gọi LLM / instance | Thành công | Lời gọi / thành công |
|---|---|---|---|
| A | 1,00 | 116 | 9,4 |
| CFL | 1,96 | 157 | 13,6 |
| BoN | 1,99 | 166 | 13,1 |
| **C** | **1,04** | **276** | **4,1** |
| Z, D | 0 | – | 0 |

Toàn bộ thực nghiệm tốn khoảng **$26,6** API: 8 nhánh × 1.099 bài ở giao ước gốc (gồm BoN), 7 nhánh × 431 bài ở giao ước mở rộng, các lượt chẩn đoán, và pilot 200 bài × 3 lần × 2 giao ước. Chi phí chính là thời gian build + test (3–25 phút mỗi lần chấm, tùy dự án).

**Trả lời RQ5.** Tính theo lời gọi LLM trên mỗi lời giải thành công, ReStep rẻ nhất trong các nhánh dùng LLM (4,1 so với 9,4–13,6). Hai baseline "cứu" mã do LLM viết tốn gần gấp đôi số lời gọi của A nhưng chỉ thêm 41–50 lời giải.

### 9.6. Đối chiếu với giả thuyết đã đăng ký và mục tiêu đề xuất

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
| ReStep + GPT-4o-mini ≥ 620/1.099 | 276 | **Không** |
| ReStep riêng Move ≥ 218/410 | 174 | **Không** |
| Z (0 LLM) trên Move ≥ 109/410 | 197 | Đạt về số, nhưng 153 bài thuộc nhóm Move cùng file (AS = 0) |

Các mục tiêu này được đặt trước khi kiểm toán oracle, dựa trên số công bố của benchmark. Dưới cổng strict, chính simple prompt chỉ đạt 116 và lời giải của developer chỉ qua khoảng một nửa số bài (mục 4.3), nên so sánh có ý nghĩa là so sánh ghép cặp dưới cùng cổng (Bảng 3). Chúng tôi giữ nguyên bảng này vì nó minh họa chính luận điểm của bài: mục tiêu đặt theo số công bố trở nên không còn ý nghĩa khi cổng chấm thay đổi.

### 9.7. Phương sai qua các lần chạy (pilot 200 × 3)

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

## 10. Thảo luận

### 10.1. Metric chính thức đo thực thi, không đo quyết định

Với Move dưới giao ước gốc, thay bên thực thi tạo ra gần như toàn bộ cải thiện; thay bên quyết định không tạo ra gì. Khi giao ước cho phép biểu diễn quyết định của developer, quyết định đúng mới bắt đầu có giá trị (B − A = +14,8 điểm %), nhưng lợi ích engine vẫn lớn gấp đôi (+32,5). Một engine tất định đơn giản cộng heuristic, không dùng LLM, đã vượt mọi nhánh dùng LLM tự viết mã trên Move, kể cả Best-of-N.

Kết quả này có một hệ quả trực tiếp cho người xây công cụ: với các refactoring có cơ chế được định nghĩa rõ như Move Method, phần *cơ khí* nên giao cho engine, và LLM nên được dùng ở chỗ nó thật sự có lợi thế, tức chọn lớp đích đúng ý developer (C hơn Z về AS: 146 so với 42 ở giao ước mở rộng).

### 10.2. Giao ước đầu ra là một phần của oracle

75% bài Move không thể làm đúng ý developer dưới giao ước static-delegate khác file, nhưng vẫn được chấm "thành công" nếu chuyển đi đâu đó. Mọi so sánh trên Move cần báo cáo tách "cùng file / khác file", hoặc dùng giao ước mở rộng. Rộng hơn, bất kỳ benchmark nào buộc LLM trả lời theo một định dạng cố định để harness ghép vào repository đều ngầm định nghĩa *không gian lời giải được phép*; nếu không gian đó không chứa lời giải của developer, mọi số "thành công" đo một thứ khác với cái tên của nó. Bằng chứng rằng định dạng đầu ra ảnh hưởng mạnh tới kết quả đã có ở mức suy luận [23] và mức chỉnh sửa mã [28]; bài này bổ sung mức *tính biểu diễn được của đáp án*.

### 10.3. Khuyến nghị cho benchmark

- (i) chạy lời giải developer qua cổng và loại các bài không qua;
- (ii) dùng giao ước biểu diễn được mọi quyết định của developer;
- (iii) báo cáo Aligned Success cạnh success chính thức.

Khuyến nghị (i) đã là thực hành chuẩn ở các benchmark sửa lỗi kiểu SWE-bench, nơi bản vá chuẩn được chạy lại (thường nhiều lần) để loại bài không tất định [21]; nó chưa phổ biến ở benchmark refactoring. Khuyến nghị (ii) có thể thực hiện bằng giao ước mở rộng như của chúng tôi, hoặc cho phép đầu ra là một bản vá tự do rồi dùng RefactoringMiner kiểm tra loại. Khuyến nghị (iii) chi phí gần như bằng 0 vì AS tính được từ đầu ra đã có.

### 10.4. Đối chiếu với các công trình liên quan

**MM-assist coi quyết định là phần khó; chúng tôi thấy thực thi là nút thắt.** Hai kết luận này thoạt nhìn trái ngược nhưng thực ra bổ sung cho nhau. MM-assist ghi nhận tới 80% gợi ý Move Method thô của LLM là ảo giác [6], tức quyết định không được lọc là không đáng tin; vì thế họ lọc bằng precondition của IDE rồi giao thực thi cho IDE, và không đánh giá việc LLM tự thực thi. ReStep áp dụng đúng phép lọc đó, nên khi đã lọc, quyết định của LLM gần bằng developer (S(D) − S(C) = +0,008 ở giao ước mở rộng), còn thực thi trở thành phần còn lại của khoảng cách. Nói cách khác, phép lọc của MM-assist giải quyết phần lớn vấn đề quyết định, và thiết kế hoán đổi của chúng tôi cho thấy phần còn lại nằm ở thực thi.

**RefactoringMirror ủng hộ việc để engine thực thi.** RefactoringMirror áp lại được 94,3% refactoring mà LLM định làm bằng engine IntelliJ và tránh được mọi lời giải lỗi [3]: *ý định* của LLM thường khôi phục được kể cả khi *bản chỉnh sửa* của nó không an toàn. Kết quả C ≫ Acand của chúng tôi (cùng danh sách ứng viên, engine đạt 42% so với 18% khi LLM tự viết mã) là một phép đo có đối chứng của cùng hiện tượng.

**Bằng chứng từ coding agent tổng quát.** Trong SWE-agent, chỉ riêng giao diện chỉnh sửa đáng giá 7,7 điểm, và 23,4% bài không giải được do chuỗi chỉnh sửa hỏng [25]; trên benchmark refactoring của Aider, chỉ đổi định dạng chỉnh sửa đã nhân ba điểm số [28]. Các con số này nhất quán với việc BoN gần như không giúp Move (22 so với 20 của A): nếu lỗi nằm ở cơ chế chỉnh sửa, lấy thêm mẫu từ cùng cơ chế không sửa được nó.

**Một phản chứng quan trọng: kết luận của chúng tôi mang tính đặc thù tác vụ.** Cũng trong SWE-agent, khoảng 52,0% bài không giải được là do cài đặt sai hoặc quá đặc thù, tức lỗi suy luận chứ không phải lỗi chỉnh sửa [25]. Chính dữ liệu của chúng tôi cũng cho thấy điều tương tự ở Extract Method, nơi đưa đúng quyết định cho LLM gần như nhân đôi thành công (B 33,3% so với A 19,0%). Vì vậy chúng tôi không khẳng định "thực thi là nút thắt" cho refactoring nói chung, mà chỉ cho Move Method, một refactoring có cơ chế được định nghĩa rõ và đã có engine.

**Thay oracle cho một khâu cho mẫu hình tương tự.** Trên SWE-bench, cho đúng các file cần sửa chỉ nâng thành công từ 1,96% lên 4,80% [24], và ngay cả với định vị hoàn hảo, các hệ RAG-APR vẫn dưới 50% [29]. Nhánh B của chúng tôi (quyết định hoàn hảo, LLM thực thi) cho cùng mẫu hình ở Move: 0,044 dưới giao ước gốc, 0,319 dưới giao ước mở rộng, vẫn thấp xa C. Điểm khác là chúng tôi thay cả bên thực thi, nên đo được phần còn lại đó thuộc về đâu.

**Lời giải chuẩn qua cổng: 47,3% so với 90–98%.** Theo một báo cáo kỹ thuật chưa bình duyệt, bản vá chuẩn của SWE-bench Verified qua harness ở 90,8% bài trong lần dựng đầu và khoảng 96–98% sau khi sửa môi trường [21]. Tỷ lệ 47,3% của commit developer trên SWE-Refactor thấp hơn rất xa. Một phần chắc chắn do môi trường (dự án Java lịch sử vốn khó dựng lại [22], và 7/100 bài lỗi hạ tầng ở mọi lần chạy), nhưng khoảng cách lớn tới vậy gợi ý rằng phần còn lại đến từ chính cổng và giao ước. Hai thiết lập khác nhau về ngôn ngữ, hệ build và định nghĩa cổng, nên đây là đối chiếu định hướng chứ không phải so sánh trực tiếp.

**Đồng thuận với developer: AS 10–16% so với 18% của MANTRA và 7,9–20,6% của CodeTaste.** MANTRA báo cáo 18% thành công giống hệt refactoring của developer [2]; CodeTaste thấy Alignment ở chế độ mở chỉ 7,9–20,6% [11]. Tỷ lệ AS / thành công 10–16% của chúng tôi nằm cùng vùng, và ba nghiên cứu độc lập cùng chỉ ra một điều: phần lớn "thành công" của LLM không phải là refactoring mà developer đã làm. Tuy vậy các con số không cùng định nghĩa: MANTRA đo giống hệt mã, CodeTaste đo bằng luật tĩnh, còn AS đo khớp quyết định cấu trúc và đòi cả cổng chính thức. Tương tự, **82,8% của MANTRA** không thể đặt cạnh 25,1% của ReStep: MANTRA dùng tập 703 refactoring từ 10 dự án, cho phép tới 20 lần sửa, và có phân bố loại khác [2]; còn số 438 của SWE-Refactor được chấm bằng cổng không chạy test cho dự án Gradle (mục 4.4).

**Chi phí của vòng sửa.** Olausson và cộng sự cho thấy khi tính chi phí, self-repair thường không hơn lấy mẫu độc lập ở ngân sách nhỏ [32]. Kết quả của chúng tôi khớp với nhận định này: CFL và BoN dùng số lời gọi gần như bằng nhau (1,96 và 1,99) và đạt kết quả gần nhau (157 và 166), cả hai tốn 13,1–13,6 lời gọi cho mỗi lời giải thành công. Điều này củng cố lựa chọn báo cáo chi phí cạnh độ chính xác. Chúng tôi cũng không kết luận rằng vòng sửa vô dụng: ablation của MANTRA cho thấy agent Repair đóng góp lớn [2]. Luận điểm hẹp hơn là *thực thi tất định loại bỏ nhu cầu dùng vòng sửa cho phần biến đổi mã*, nên ngân sách vòng sửa có thể dành cho những phần chưa có engine.

**Heuristic so với LLM trong chọn lớp đích.** Các bộ khuyến nghị Move Method cổ điển có precision thấp trên dữ liệu thật [47, 50], và MM-assist cho thấy LLM có ích ở khâu xếp hạng [6]. Kết quả của chúng tôi thêm một sắc thái: theo metric chính thức, heuristic Z thắng hoặc hòa LLM, nhưng theo AS thì LLM thắng rõ. Một benchmark chỉ báo cáo metric chính thức sẽ kết luận sai rằng LLM không mang lại giá trị cho quyết định.

### 10.5. Ý nghĩa

Với **người xây công cụ**, bài này cung cấp bằng chứng có đối chứng rằng kiến trúc "LLM quyết định, engine thực thi" (đã được MM-assist, EM-Assist, RefactoringMirror áp dụng) thực sự đóng góp phần lớn hiệu quả ở Move Method, với chi phí LLM thấp nhất. Với **người thiết kế benchmark**, bài cho thấy giao ước đầu ra và tỷ lệ qua cổng của lời giải chuẩn phải được kiểm toán và báo cáo như một phần của benchmark. Với **người nghiên cứu**, thiết kế hoán đổi giai thừa là một công cụ quy kết rẻ, không cần chú thích thủ công, có thể áp dụng cho bất kỳ pipeline nào tách được thành khâu quyết định và khâu thực thi.

---

## 11. Đe dọa tính hợp lệ

### 11.1. Tính hợp lệ nội tại

- **Harness tái lập.** Harness của chúng tôi được xây theo mô tả của paper gốc, nhưng có thể khác bản gốc ở chi tiết (phiên bản RefactoringMiner, quy tắc khớp loại). Mọi nhánh dùng cùng harness, nên điều này ảnh hưởng tới mức tuyệt đối nhiều hơn tới so sánh ghép cặp.
- **Cổng 0 (tuần tự = song song) không đạt.** Trên 20 bài × 2 nhánh không dùng LLM có 5/40 cặp khác nhau: 3 cặp build đỏ khi chạy tuần tự nhưng xanh khi chạy song song (commons-io, hibernate-search), 2 cặp chỉ khác cách ghi nhãn lỗi parse. Như vậy cổng build có nhiễu phụ thuộc môi trường (3/40 = 7,5% số cặp trong mẫu này). Nhiễu này áp lên mọi nhánh như nhau nên không đổi chiều các so sánh ghép cặp lớn, nhưng các chênh lệch nhỏ (cỡ vài điểm %) cần đọc thận trọng.
- **Lỗi hạ tầng còn sót:** junit5 (lỗi mạng Maven khi tải thư viện) và hibernate-search (timeout) để lại 1–7 bài INFRA mỗi nhánh sau 3 lần thử; các bài này bị loại khỏi so sánh ghép cặp. Quy tắc loại không phụ thuộc kết quả của nhánh nào.
- **Sửa đổi sau ngày chốt.** Các sửa đổi (dựng lại prompt, phân loại INFRA, prompt nhánh B, cắt prompt 4 bài hibernate-orm) đều được ghi kèm chiều thiên lệch (mục 8.4). Sửa đổi có thiên lệch rõ nhất từng *có lợi cho ReStep* (prompt dựng sai làm yếu các nhánh dùng prompt gốc) và đã được sửa trước khi có kết quả chính thức, nên kết quả cuối không hưởng lợi từ nó.
- **Tính đúng của engine.** Engine refactoring có thể có lỗi, kể cả lỗi đổi hành vi [45, 46]. Engine của ReStep đi qua cùng cổng RefactoringMiner ∧ build ∧ test như mọi nhánh, nên lỗi của engine bị tính là thất bại chứ không được bỏ qua; tuy vậy, lỗi đổi hành vi mà test không bắt được (xem 11.3) áp lên engine cũng như lên LLM.

### 11.2. Tính hợp lệ bên ngoài

- **Một model** (gpt-4o-mini). Model mạnh hơn hoặc agent có công cụ có thể thu hẹp khoảng cách thực thi. Chúng tôi chọn gpt-4o-mini để trùng với thiết lập chính của SWE-Refactor và MANTRA [1, 2].
- **Một benchmark, một ngôn ngữ.** Mọi kết luận là về SWE-Refactor (Java, mức method). Kết luận "thực thi là nút thắt" được giới hạn ở Move Method (mục 10.4).
- **Engine chỉ cho Move.** Extract và Inline của ReStep đi theo đường dự phòng (≈ A).
- **OpenRouter thay vì OpenAI trực tiếp.** 4 bài hibernate-orm bị cắt khối project structure.
- **guava (300 bài):** chính lệnh của benchmark đã có `-DskipTests`, nên với dự án này cổng strict không chạy test.

### 11.3. Tính hợp lệ cấu trúc

- **Thành công chính thức không bằng bảo toàn hành vi.** Test bỏ sót khoảng 21,65% refactoring không tương đương trong một nghiên cứu fuzzing (trên Python, nên chỉ là tương tự) [10] và chỉ phủ khoảng 22% mã bị refactor ở dự án thật [44]. Vì vậy mọi tỷ lệ "thành công" trong bài (của mọi nhánh) có thể là cận trên của số refactoring thực sự bảo toàn hành vi.
- **AS là cận dưới** (Inline chưa có metric) và đo *đồng thuận với developer*, không phải *độ đúng*. Một lớp đích khác developer có thể vẫn hợp lý; ngưỡng Jaccard 0,8 cho Extract là lựa chọn của chúng tôi.
- **Đáp án khai thác tự động.** RefactoringMiner có recall chỉ 0,701 cho Extract And Move Method trên benchmark của công cụ [9], nên cả việc phát hiện ở cổng chấm lẫn đáp án của loại này có thể bị ảnh hưởng; đây có thể là một phần lý do Extract And Move có AS = 0 ở mọi phương pháp.
- **P1 trộn hai nguồn thất bại.** Commit developer trượt cổng có thể do môi trường (phụ thuộc, test cần dịch vụ cục bộ hoặc lịch sử git) hoặc do giao ước. Chúng tôi tách lỗi hạ tầng ra khỏi mẫu số (7/100), nhưng chưa tách được hết hai nguồn còn lại.

### 11.4. Tính hợp lệ của kết luận thống kê

- **Full chỉ chạy một lần.** Phương sai qua các lần chạy chỉ đo trên pilot 200 bài × 3 lần (mục 9.7); trên pilot, phương sai nhỏ so với các hiệu ứng chính và hướng mọi so sánh trùng với Full.
- **Nhiều phép so sánh.** Các giả thuyết H1–H5 được hiệu chỉnh Holm. Một số kết quả phụ chỉ có ý nghĩa *trước* hiệu chỉnh và được ghi rõ là bằng chứng yếu: AS của C so với Z trên Move (+8/−1, p = 0,039, chưa hiệu chỉnh) và AS của C so với A (p = 0,035, không còn ý nghĩa sau Holm).
- **Nhóm con nhỏ.** So sánh trên Move khác file (113 bài) và pilot mở rộng (85 bài) có cỡ mẫu hạn chế; kết quả không có ý nghĩa ở đó chủ yếu phản ánh thiếu lực thống kê.
- **Trần khả thi ước lượng từ mẫu.** Tỷ lệ 47,3% của P1 có khoảng tin cậy Wilson 95% rộng (37,5–57,4%).

---

## 12. Phạm vi và hướng phát triển

Các giới hạn dưới đây là phạm vi có chủ đích hoặc do ngân sách (tổng chi phí API khoảng $26,6) và thời hạn; mỗi giới hạn đi kèm một hướng phát triển cụ thể.

- **Một model; Full chạy một lần.** Hướng tiếp: chạy lại thiết kế hoán đổi với model nhỏ (Qwen2.5-Coder 14B, cổng 4 trong kế hoạch đăng ký trước) và model mạnh hơn, và chạy Full 3 lần.
- **Nhiễu môi trường (Cổng 0 không đạt) và lỗi hạ tầng còn sót.** Hướng tiếp: cô lập build trong container riêng cho mỗi lần chấm, build lặp nhiều lần và chỉ giữ instance tất định, như các benchmark sửa lỗi gần đây [21].
- **P1 trên mẫu 100 bài.** Hướng tiếp: chạy commit developer qua cổng trên đủ 1.099 bài, 3 lần, để công bố một tập con "developer qua cổng" làm tập đánh giá chính.
- **Chưa chấm lại đầu ra đã công bố dưới cùng cổng (P4b).** Hướng tiếp: hoàn tất P4b ở hai cổng (strict và lenient) để đặt các số công bố cạnh số của chúng tôi một cách công bằng.
- **Engine chỉ cho Move.** Hướng tiếp: engine cho Extract Method (dựa trên API refactoring của IDE như EM-Assist [4]) và Inline, để kiểm tra kết luận quyết định/thực thi ở các loại mà quyết định có vai trò lớn hơn.
- **AS là cận dưới.** Hướng tiếp: cài SiteMatch cho Inline, phân tích độ nhạy theo ngưỡng Jaccard và theo dung sai dòng kiểu EM-Assist, và một nghiên cứu người dùng nhỏ để đánh giá các lớp đích khác developer.
- **Bảo toàn hành vi.** Hướng tiếp: bổ sung kiểm thử vi sai hoặc fuzzing [10] cho các lời giải qua cổng.
- **BoN chỉ chạy ở giao ước gốc trên Full**; ở giao ước mở rộng, BoN chỉ có trên pilot 85 bài. Hướng tiếp: BoN mở rộng trên Full, và một baseline vòng sửa dài (tới 20 lượt) kiểu MANTRA/RefAgent [2, 34] để đo đường cong chi phí–hiệu quả.
- **Không đạt mục tiêu đề xuất** (Bảng 8). Các mục tiêu được đặt theo số công bố trước khi kiểm toán oracle; chúng tôi giữ chúng trong bài để minh bạch.

---

## 13. Kết luận

Trên SWE-Refactor, LLM thất bại ở Move chủ yếu vì thực thi, và một engine tất định gỡ được nút thắt đó: ReStep đạt 276 so với 116 của simple prompt, cùng model, cùng cổng, với khoảng 1 lời gọi LLM mỗi bài. Tuy vậy, phần lớn mức tăng nằm ở nhóm bài mà oracle chấp nhận lời giải lệch quyết định của developer, và chỉ 10–16% số "thành công" khớp với developer. Khi giao ước được nới để lời giải đúng có thể biểu diễn, bức tranh đảo lại theo cách đáng chú ý: heuristic và LLM ngang nhau về metric chính thức, nhưng LLM khớp developer gấp ba lần. Giá trị thật của LLM nằm ở quyết định, và chỉ lộ ra khi oracle cho phép làm đúng.

Bài học rộng hơn là một con số "thành công" trên benchmark refactoring chỉ có nghĩa khi đi kèm ba thông tin: lời giải chuẩn có qua được cổng hay không, giao ước có biểu diễn được lời giải chuẩn hay không, và bao nhiêu thành công khớp với quyết định thật. Chúng tôi đề nghị đánh giá refactoring bằng LLM luôn báo cáo cả ba, và đề xuất thiết kế hoán đổi quyết định/thực thi như một công cụ quy kết lỗi rẻ, có đối chứng, có thể dùng lại cho các pipeline khác.

---

## Tài liệu tham khảo

1. Yisen Xu, Jinqiu Yang, Tse-Hsun (Peter) Chen. *SWE-Refactor: A Repository-Level Benchmark for Real-World LLM-Based Code Refactoring.* arXiv:2602.03712, 2026. Dữ liệu: Zenodo 10.5281/zenodo.23194601 (v4). https://arxiv.org/abs/2602.03712
2. Yisen Xu, Feng Lin, Jinqiu Yang, Tse-Hsun (Peter) Chen, Nikolaos Tsantalis. *MANTRA: Enhancing Automated Method-Level Refactoring with Contextual RAG and Multi-Agent LLM Collaboration.* arXiv:2503.14340, 2025. https://arxiv.org/abs/2503.14340
3. Bo Liu, Yanjie Jiang, Yuxia Zhang, Nan Niu, Guangjie Li, Hui Liu. *An Empirical Study on the Potential of LLMs in Automated Software Refactoring* (RefactoringMirror). Automated Software Engineering 32(1), 2025; arXiv:2411.04444. https://arxiv.org/abs/2411.04444
4. Dorin Pomian, Abhiram Bellur, Malinda Dilhara, Zarina Kurbatova, Egor Bogomolov, Timofey Bryksin, Danny Dig. *Together We Go Further: LLMs and IDE Static Analysis for Extract Method Refactoring.* arXiv:2401.15298, 2024. https://arxiv.org/abs/2401.15298
5. Dorin Pomian et al. *EM-Assist: Safe Automated ExtractMethod Refactoring with LLMs.* FSE Companion (Demonstrations) 2024, DOI 10.1145/3663529.3663803; arXiv:2405.20551. https://arxiv.org/abs/2405.20551
6. Abhiram Bellur, Fraol Batole, Mohammed Raihan Ullah, Malinda Dilhara, Yaroslav Zharov, Timofey Bryksin, Kai Ishikawa, Haifeng Chen, Masaharu Morimoto, Shota Motoura, Takeo Hosomi, Tien N. Nguyen, Hridesh Rajan, Nikolaos Tsantalis, Danny Dig. *Leveraging LLMs, IDEs, and Semantic Embeddings for Automated Move Method Refactoring* (MM-assist; bản v2: *Together We Are Better: LLM, IDE and Semantic Embedding to Assist Move Method Refactoring*). ICSME 2025; arXiv:2503.20934. https://arxiv.org/abs/2503.20934
7. Abhiram Bellur, Mohammed Raihan Ullah, Dima Golubenko, Fraol Batole, Mohit Kansara, Masaharu Morimoto, Kai Ishikawa, Haifeng Chen, Yaroslav Zharov, Timofey Bryksin, Tien N. Nguyen, Hridesh Rajan, Danny Dig. *Multi-Agent Coordinated Rename Refactoring* (CoRenameAgent). arXiv:2601.00482, 2026. https://arxiv.org/abs/2601.00482
8. Nikolaos Tsantalis, Ameya Ketkar, Danny Dig. *RefactoringMiner 2.0.* IEEE Transactions on Software Engineering 48(3), 2022, DOI 10.1109/TSE.2020.3007722.
9. Nikolaos Tsantalis, Matin Mansouri, Laleh Eshkevari, Davood Mazinanian, Danny Dig. *Accurate and Efficient Refactoring Detection in Commit History.* ICSE 2018. Số liệu độ chính xác hiện hành: RefactoringMiner, `documentation/accuracy.md`. https://github.com/tsantalis/RefactoringMiner/blob/master/documentation/accuracy.md
10. Dristi, Dwyer. *A Differential Fuzzing-Based Evaluation of Functional Equivalence in LLM-Generated Code Refactorings.* arXiv:2602.15761, 2026. https://arxiv.org/abs/2602.15761
11. Alex Thillen, Niels Mündler, Veselin Raychev, Martin Vechev. *CodeTaste: Can LLMs Generate Human-Level Code Refactorings?* arXiv:2603.04177, 2026. https://arxiv.org/abs/2603.04177
12. Dhruv Gautam, Spandan Garg, Jinu Jang, Neel Sundaresan, Roshanak Zilouchian Moghaddam. *RefactorBench: Evaluating Stateful Reasoning in Language Agents Through Code.* ICLR 2025; arXiv:2503.07832. https://arxiv.org/abs/2503.07832
13. Aziz Ben Amor, Drish Mali, Mann Acharya, Vijayasri Iyer, Sébastien Bratières. *RefactorPlatform: An Open-Source Harness for Controlled Evaluation of Repository-Scale Refactoring Agents.* EMNLP 2026 System Demonstrations; arXiv:2609.04898. https://arxiv.org/abs/2609.04898
14. Wang, Pradel, Liu. *Are "Solved Issues" in SWE-bench Really Solved Correctly? An Empirical Study.* ICSE 2026; arXiv:2503.15223. https://arxiv.org/abs/2503.15223
15. Boxi Yu, Yang Cao, et al., Pinjia He, Lionel Briand. *SWE-ABS: Adversarial Benchmark Strengthening Exposes Inflated Success Rates on Test-based Benchmark.* arXiv:2603.00520, 2026. https://arxiv.org/abs/2603.00520
16. Reem Aleithan et al. *SWE-Bench+: Enhanced Coding Benchmark for LLMs.* arXiv:2410.06992, 2024. https://arxiv.org/abs/2410.06992
17. Boxi Yu et al. *UTBoost: Rigorous Evaluation of Coding Agents on SWE-Bench.* ACL 2025; arXiv:2506.09289. https://arxiv.org/abs/2506.09289
18. OpenAI. *Introducing SWE-bench Verified.* 2024. https://openai.com/index/introducing-swe-bench-verified/
19. Zichao Qi, Fan Long, Sara Achour, Martin Rinard. *An Analysis of Patch Plausibility and Correctness for Generate-and-Validate Patch Generation Systems.* ISSTA 2015.
20. Edward K. Smith, Earl T. Barr, Claire Le Goues, Yuriy Brun. *Is the Cure Worse Than the Disease? Overfitting in Automated Program Repair.* ESEC/FSE 2015, pp. 532–543.
21. Shayanfar, Gallaba. *Before You Score the Model, Score the Benchmark.* Centre for Software Excellence (blog, chưa bình duyệt), 2026. https://centre-for-software-excellence.github.io/docs/blog/before-you-score-the-model-score-the-benchmark/
22. Michele Tufano et al. *There and Back Again: Can You Compile That Snapshot?* Journal of Software: Evolution and Process, 2017, DOI 10.1002/smr.1838.
23. Tam et al. *Let Me Speak Freely? A Study on the Impact of Format Restrictions on Performance of Large Language Models.* EMNLP 2024 Industry Track; arXiv:2408.02442. https://arxiv.org/abs/2408.02442
24. Carlos E. Jimenez et al. *SWE-bench: Can Language Models Resolve Real-World GitHub Issues?* ICLR 2024; arXiv:2310.06770. https://arxiv.org/abs/2310.06770
25. John Yang et al. *SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering.* NeurIPS 2024; arXiv:2405.15793. https://arxiv.org/abs/2405.15793
26. Chunqiu Steven Xia, Yinlin Deng, Soren Dunn, Lingming Zhang. *Agentless: Demystifying LLM-based Software Engineering Agents.* FSE 2025; arXiv:2407.01489. https://arxiv.org/abs/2407.01489
27. Ramakrishna Bairi et al. *CodePlan: Repository-level Coding using LLMs and Planning.* FSE 2024; arXiv:2309.12499. https://arxiv.org/abs/2309.12499
28. Aider. *Unified diffs make GPT-4 Turbo 3X less lazy* (blog kỹ thuật). https://aider.chat/docs/unified-diffs.html
29. Zhao et al. *Beyond Localization: Recoverable Headroom and Residual Frontier in Repository-Level RAG-APR.* arXiv:2603.29067, 2026. https://arxiv.org/abs/2603.29067
30. Zhang et al. *Which Agent Causes Task Failures and When? On Automated Failure Attribution of LLM Multi-Agent Systems* (Who&When). ICML 2025; arXiv:2505.00212. https://arxiv.org/abs/2505.00212
31. Zhang et al. *AgenTracer: Who Is Inducing Failure in the LLM Agentic Systems?* ICLR 2026; arXiv:2509.03312. https://arxiv.org/abs/2509.03312
32. Theo X. Olausson, Jeevana Priya Inala, Chenglong Wang, Jianfeng Gao, Armando Solar-Lezama. *Is Self-Repair a Silver Bullet for Code Generation?* ICLR 2024; arXiv:2306.09896. https://arxiv.org/abs/2306.09896
33. Xinyun Chen, Maxwell Lin, Nathanael Schärli, Denny Zhou. *Teaching Large Language Models to Self-Debug.* arXiv:2304.05128, 2023. https://arxiv.org/abs/2304.05128
34. Khouloud Oueslati, Maxime Lamothe, Foutse Khomh. *RefAgent: A Multi-agent LLM-based Framework for Automatic Software Refactoring.* ICSE 2026; arXiv:2511.03153. https://arxiv.org/abs/2511.03153
35. Di Wu, Fangwen Mu, Lin Shi, et al. *iSMELL: Assembling LLMs with Expert Toolsets for Code Smell Detection and Refactoring.* ASE 2024, DOI 10.1145/3691620.3695508.
36. Atsushi Shirafuji, Yusuke Oda, Jun Suzuki, Makoto Morishita, Yutaka Watanobe. *Refactoring Programs Using Large Language Models with Few-Shot Examples.* APSEC 2023, pp. 151–160; arXiv:2311.11690. https://arxiv.org/abs/2311.11690
37. Jonathan Cordeiro, Shayan Noei, Ying Zou. *An Empirical Study on the Code Refactoring Capability of Large Language Models.* arXiv:2411.02320, 2024. https://arxiv.org/abs/2411.02320
38. Kosei Horikawa, Hao Li, Yutaro Kashiwa, Bram Adams, Hajimu Iida, Ahmed E. Hassan. *Agentic Refactoring: An Empirical Study of AI Coding Agents.* ACM TOSEM (đã nhận đăng); arXiv:2511.04824. https://arxiv.org/abs/2511.04824
39. Lukas Ottenhof, Daniel Penner, Abram Hindle, Thibaud Lutellier. *How do Agents Refactor: An Empirical Study.* MSR 2026; arXiv:2601.20160. https://arxiv.org/abs/2601.20160
40. Uber Engineering. *AI code cleanup* (AutoClean, blog kỹ thuật). https://www.uber.com/ph/en/blog/ai-code-cleanup/
41. Daniel Ramos et al. *MELT: Mining Effective Lightweight Transformations from Pull Requests.* ASE 2023; arXiv:2308.14687. https://arxiv.org/abs/2308.14687
42. Malinda Dilhara et al. *Unprecedented Code Change Automation: The Fusion of LLMs and Transformation by Example* (PyCraft). FSE 2024; arXiv:2402.07138. https://arxiv.org/abs/2402.07138
43. Celal Ziftci et al. *Migrating Code At Scale With LLMs At Google.* FSE 2025 Industry; arXiv:2504.09691. https://arxiv.org/abs/2504.09691
44. Napol Rachatasumrit, Miryung Kim. *An Empirical Investigation into the Impact of Refactoring on Regression Testing.* ICSM 2012.
45. Gustavo Soares, Rohit Gheyi, Tiago Massoni. *Automated Behavioral Testing of Refactoring Engines.* IEEE TSE 39(2):147–162, 2013, DOI 10.1109/TSE.2012.19.
46. Wang, Xu, Zhang, Tsantalis, Tan. *An Empirical Study of Refactoring Engine Bugs.* arXiv:2409.14610, 2024. https://arxiv.org/abs/2409.14610
47. Ricardo Terra, Marco Tulio Valente, Sergio Miranda, Vitor Sales. *JMove: A Novel Heuristic and Tool to Detect Move Method Refactoring Opportunities.* Software: Practice and Experience, 2018, DOI 10.1002/spe.2591.
48. Nikolaos Tsantalis, Alexander Chatzigeorgiou. *Identification of Move Method Refactoring Opportunities.* IEEE TSE 35(3), 2009.
49. Gabriele Bavota, Rocco Oliveto, Malcom Gethers, Denys Poshyvanyk, Andrea De Lucia. *Methodbook: Recommending Move Method Refactorings via Relational Topic Models.* IEEE TSE, 2014.
50. Zarina Kurbatova et al. *Recommendation of Move Method Refactoring Using Path-Based Representation of Code* (PathMove). arXiv:2002.06392, 2020. https://arxiv.org/abs/2002.06392
51. Hui Liu, Zhifeng Xu, Yanzhen Zou. *Deep Learning Based Feature Envy Detection.* ASE 2018, pp. 385–396, DOI 10.1145/3238147.3238166.
52. Liu et al. *Deep Learning Based Feature Envy Detection Boosted by Real-World Examples* (feTruth). ESEC/FSE 2023, DOI 10.1145/3611643.3616353.
53. Di Cui et al. *Three Heads Are Better Than One: Suggesting Move Method Refactoring Opportunities with Inter-class Code Entity Dependency Enhanced Hybrid Hypergraph Neural Network* (HMove). ASE 2024.
54. Xu et al. *GEMS: An Extract Method Refactoring Recommender.* ISSRE 2017.

---

## Phụ lục A. Nguồn của từng con số

| Kết quả | File chạy |
|---|---|
| Bảng 1–5, mục 9.1–9.3 (giao ước gốc) | `runs/full_original`, `runs/full_original_Bfix` (B Extract), `runs/gate1_DZ_original` |
| Bảng 6, mục 9.4 (giao ước mở rộng) | `runs/full_extended`, `runs/gate1_DZ_extended` |
| Mục 4.2 (precondition, ứng viên), Recall@k mục 9.4 | `ranker_move431.log`, `ranker_move431_extended.log`, `reports/full_original_official.txt` |
| Mục 4.3 (P1, mẫu 100) | `p1/results.jsonl` |
| Mục 9.7 (pilot 3 lần) | `runs/pilot_original`, `runs/pilot_extended` |
| Cổng 0 (mục 8.3, 11.1) | `runs/equiv_seq`, `runs/equiv_par` → `reports/equiv_compare.txt` |

Các thư mục trên nằm trong `restep_work/`. Đây là toàn bộ các lượt chạy được dùng trong bài: `restep_work/runs/{full_original, full_original_Bfix, full_extended, gate1_DZ_original, gate1_DZ_extended, pilot_original, pilot_extended, equiv_seq, equiv_par}`, `restep_work/p1` (mẫu 100) và log bộ xếp hạng `restep_work/ranker_move431*.log`.

## Phụ lục B. Tái lập

- Code: `restep_pilot/`. Script: `restep_work/{e1_aligned,summarize}.py`.
- Bản ghi từng instance: `restep_work/runs/*/results.jsonl`.
- Log build: `restep_work/build_logs/`.
- Kế hoạch và nhật ký thay đổi: `PREREGISTRATION.md`.

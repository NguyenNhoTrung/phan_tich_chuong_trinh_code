# Quyết định hay thực thi? Thí nghiệm hoán đổi có đối chứng và kiểm toán oracle cho refactoring bằng LLM trên SWE-Refactor

*Decision or Execution? A Counterfactual Swap Study and Oracle Audit of LLM-Based Refactoring on SWE-Refactor*

Nguyễn Nho Trung · Nguyễn Nho Dũng · Lê Đình Quân · Dương Tiến Đạt · Nguyễn Thu Tươi · Nguyễn Phúc Nguyên · Phạm Duy Khánh · Nhóm **KHMT01** · Báo cáo cuối kỳ học phần **IT5440**, kỳ 2026.1 · Bản cuối, ngày 25/11/2026

*Giảng viên hướng dẫn và mã số học viên (MSHV) của 7 thành viên: xem trang bìa bản tiểu luận (`Paper/TieuLuan_ReStep_KHMT01_IT5440.pdf`).*

Mã nguồn, dữ liệu chạy và kế hoạch đăng ký trước: `Code/restep_pilot/`, `Code/restep_work/`, `PREREGISTRATION.md` (xem Phụ lục A, B).

---

## Tóm tắt

Các benchmark refactoring bằng LLM thường coi một lời giải là "thành công" khi công cụ phát hiện refactoring nhận ra đúng loại thao tác và dự án vẫn build, vẫn qua test. Bài này kiểm tra giả định ngầm phía sau cách chấm đó trên SWE-Refactor [1], benchmark 1.099 refactoring mức method lấy từ 18 dự án Java. Chúng tôi xây dựng lại harness chấm theo đúng mô tả của paper gốc (RefactoringMiner phát hiện đúng loại refactoring, build và chạy test của dự án), rồi đặt ba câu hỏi: oracle chấp nhận điều gì, LLM thất bại ở khâu *quyết định* hay khâu *thực thi*, và các lời giải "thành công" có đúng với quyết định của developer không. Mọi số trong bài là số đo bằng harness của chúng tôi trên đầu ra do chính chúng tôi sinh; kế hoạch thí nghiệm được đăng ký trước và mọi thay đổi sau ngày chốt được ghi kèm lý do và chiều thiên lệch.

**(1) Kiểm toán oracle, đóng góp chính.** Simple prompt GPT-4o-mini chạy lại đạt **116/1.099 (10,6%)** dưới cổng build + test của benchmark. Ba khiếm khuyết của oracle: (a) giao ước đầu ra không biểu diễn được quyết định của developer ở **317/431 bài Move (74%)**, vì developer chuyển method sang một kiểu trong cùng file; (b) chạy chính commit của developer qua cổng (đủ 1.099 bài, 3 lần build) chỉ **535/1.088 = 49,2%** qua (Wilson 95%: 46,2–52,1%); (c) lệnh build của dự án guava (300 bài, gồm 250 bài Move) có `-DskipTests`, nên với 27% benchmark, "qua test" thực chất chỉ là "compile được". Chỉ **271 bài** vừa có lời giải developer qua cổng vừa thật sự chạy test, và trong số đó chỉ 25 bài là Move.

**(2) Thí nghiệm hoán đổi** (đổi người quyết định giữa LLM và developer, người thực thi giữa LLM và engine tất định). Trên Move, cùng một danh sách ứng viên, để engine viết mã thay cho LLM nâng thành công từ 18,1% lên 41,5% (C so với Acand, +116/−16, p < 1e-4). Kết quả này vẫn đứng khi bỏ RefactoringMiner khỏi vòng kiểm tra của ReStep (+22,1 điểm %). Tuy vậy, thất bại của simple prompt trên Move phần lớn **không** phải lỗi viết mã: 189/431 bài trượt vì LLM chọn đích trong cùng file (đúng như developer, nhưng giao ước cấm) và 89 bài vì LLM bịa ra file đích không tồn tại. Với Extract Method, đưa đúng đoạn cần extract cho LLM gần như nhân đôi thành công (B 33,1% so với A 19,1%), còn engine Extract cùng quyết định (gần đúng) của developer lại kém LLM (111 so với 136 trên 418 cặp, p = 0,005): ở Extract, quyết định mới là nút thắt.

**(3) ReStep** (LLM chỉ quyết định, engine thực thi, kiểm tra theo bước) đạt **276/1.099**, hơn simple prompt +14,6 điểm %, hơn vòng phản hồi compiler +10,8 và hơn Best-of-N +10,2 (cả ba p < 1e-4 theo McNemar), với khoảng 1 lời gọi LLM mỗi bài. Khi tính tương quan theo cụm dự án (bootstrap, mục 9.8), ưu thế so với simple prompt và CFL vẫn còn (kể cả ngoài guava), nhưng khoảng tin cậy 95% của C − Best-of-N trên **toàn tập** chứa 0 ([−7,2; +27,7]): lợi thế toàn tập so với Best-of-N đến gần như hoàn toàn từ một dự án. Nhưng **151/169 bài ReStep thắng simple prompt thuộc guava**. Bỏ guava, ReStep chỉ hơn simple prompt +1,9 điểm % (+18/−3, p = 0,0015), và **Best-of-N hơn ReStep** (+62/−29, p = 0,0007). Vì vậy chúng tôi dùng ReStep như một công cụ đo cho thí nghiệm hoán đổi, không trình bày nó như phương pháp tốt nhất nói chung.

**(4) Lách oracle.** 142/169 bài ReStep thắng thuộc nhóm Move cùng file, nơi Aligned Success (thành công **và** khớp quyết định developer) bằng 0 với mọi phương pháp. Với metric AS (Extract so câu lệnh bị lấy khỏi method gốc, Inline so vị trí inline), AS chỉ bằng **20–39%** số thành công của các nhánh dùng LLM. ReStep có tỷ lệ thấp nhất (54/276 = 19,6%), simple prompt cao nhất (45/116 = 38,8%). Hai người đọc tay độc lập (Cohen's κ = 0,87 trên 47 ca) đánh giá 6/10 lời giải ReStep qua oracle nhưng khác developer là không hợp lý; nhiều nhất 3/10 là hợp lý.

**(5) Nới giao ước.** Khi cho phép đích là kiểu lồng hoặc kiểu cùng file, việc thực thi chính quyết định của developer tăng từ 6,3% lên **50,0%**. Khi đó ReStep và heuristic ngang nhau về thành công chính thức (212 so với 201, p = 0,24), nhưng Aligned Success của ReStep cao gấp ba lần (146 so với 42, p < 1e-20): giá trị của LLM nằm ở quyết định, và chỉ lộ ra khi oracle cho phép làm đúng. Khi mỗi nhánh chỉ được thử 1 lần, ReStep hơn heuristic cả về thành công chính thức (+42/−12, p = 0,0001); thế ngang bằng ở ngân sách 3 lần đến từ việc heuristic được thử thêm ứng viên (mục 9.11).

Chúng tôi kết luận metric chính thức của SWE-Refactor đo khả năng *khớp giao ước và compile* nhiều hơn đo việc đưa ra *đúng* refactoring. Chúng tôi đề xuất bốn sửa đổi cụ thể cho benchmark (chạy lời giải developer qua cổng, giao ước biểu diễn được quyết định thật, bỏ `-DskipTests`, báo cáo Aligned Success), một tập con kiểm chứng được gồm 271 bài, và thiết kế hoán đổi quyết định/thực thi như một công cụ quy kết lỗi có đối chứng.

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

Trong lúc dựng harness, chúng tôi gặp ba hiện tượng làm thay đổi cách đọc mọi con số trên benchmark:

1. Giao ước đầu ra của prompt không biểu diễn được quyết định của developer ở 74% bài Move, nhưng oracle vẫn chấm "thành công" cho lời giải khác hoàn toàn.
2. Lời giải của chính developer chỉ qua được cổng ở khoảng một nửa số bài.
3. Với dự án lớn nhất của benchmark (guava, 300 bài), chính lệnh build của benchmark bỏ qua test.

Ba hiện tượng này biến câu hỏi "LLM chọn sai hay viết sai?" thành một câu hỏi rộng hơn: *benchmark đang thưởng cho điều gì?* Chúng tôi trả lời bằng bốn câu hỏi nghiên cứu: RQ1 (gồm RQ1a về tái lập kết quả và RQ1b về tính hợp lệ cấu trúc của oracle), RQ2 (quy kết lỗi quyết định/thực thi), RQ3 (hiệu quả và chi phí của ReStep so với các baseline cùng ngân sách) và RQ4 (bao nhiêu "thành công" khớp với developer).

### 1.4. Đóng góp

- **C0: kiểm toán oracle (đóng góp chính).** Giao ước đầu ra cấm đúng lựa chọn của developer ở 317/431 bài Move (74%). Chỉ 535/1.088 lời giải của developer (49,2%) qua được cổng, và 27% benchmark (guava) không chạy test. Chỉ 271 bài thuộc tập con kiểm chứng được (mục 4, RQ1). Theo khảo sát của chúng tôi, đây là lần đầu tỷ lệ qua cổng của lời giải developer và tính "biểu diễn được" của giao ước được đo cho một benchmark refactoring.
- **C1: quy kết lỗi bằng hoán đổi.** Nút thắt khác nhau theo loại refactoring. Trên Move, với cùng danh sách ứng viên, thay LLM bằng engine ở khâu viết mã tăng 23,3 điểm % (giao ước gốc) và 11,2 điểm % (giao ước mở rộng). Trên Extract Method, cho LLM biết đoạn cần tách tăng 14,1 điểm %, còn engine kém LLM khi cùng quyết định (111 so với 136 trên 418 bài) (mục 5, RQ2). Trên mẫu 198 bài Move, lợi ích của engine lặp lại với GPT-4o và Llama 3.3 70B (mục 9.12). Theo khảo sát của chúng tôi (không đầy đủ), chưa có công trình nào hoán đổi cả bên quyết định lẫn bên thực thi theo hai chiều cho refactoring.
- **C2: ReStep như một công cụ đo.** Để LLM chỉ quyết định và engine thực thi cho 276/1.095 bài thành công với 4,1 lời gọi LLM mỗi thành công; simple prompt đạt 116 bài với 9,5 lời gọi. Lợi thế này tập trung ở guava (151/169 bài ReStep thắng simple prompt). Ngoài guava, Best-of-N hơn ReStep 4,2 điểm % (p = 0,0007). ReStep được so với ba baseline tự chạy: cùng danh sách ứng viên (Acand), vòng phản hồi compiler (CFL) và Best-of-N (BoN) (mục 6, RQ3).
- **C3: Aligned Success.** Metric kết hợp cổng chính thức với độ khớp quyết định của developer. Chỉ 20–39% số thành công của các nhánh dùng LLM khớp với developer; ReStep thấp nhất (54/276 = 19,6%). Khi giao ước được nới, ReStep và heuristic ngang nhau về thành công chính thức (212 so với 201, p = 0,24), nhưng ReStep có Aligned Success cao gấp 3,5 lần (146 so với 42) (mục 7, RQ4).

Về phương pháp luận, nghiên cứu được **đăng ký trước** (giả thuyết H1–H5, tiêu chí bác bỏ, metric, quy tắc loại trừ được chốt và băm sha256 trước khi chạy nhánh LLM nào ở cổng chính thức), mọi thay đổi sau ngày chốt được ghi trong nhật ký kèm lý do và **chiều thiên lệch**, mọi so sánh dùng **kiểm định ghép cặp** McNemar chính xác với hiệu chỉnh Holm, và toàn bộ bản ghi từng instance cùng log build được lưu để tái lập.

### 1.5. Cấu trúc bài

Mục 2 trình bày bối cảnh SWE-Refactor. Mục 3 tổng quan công trình liên quan theo sáu chủ đề. Mục 4–7 lần lượt trình bày kiểm toán oracle, thiết kế hoán đổi, ReStep và Aligned Success. Mục 8 mô tả thiết lập thực nghiệm, mục 9 báo cáo kết quả (9.8–9.10 là các lượt chạy bổ sung về guava, tập kiểm chứng được và độ vững; 9.11 tính lại kết quả ở ngân sách 1, 2 và 3 lần). Mục 8.5 liệt kê mười kịch bản thí nghiệm và chỉ ra mục báo cáo của từng kịch bản. Mục 10 thảo luận và đối chiếu với các công trình liên quan, mục 11 phân tích các đe dọa tính hợp lệ, mục 12 nêu phạm vi và hướng phát triển, mục 13 kết luận.

---

## 2. Bối cảnh

**SWE-Refactor.** Benchmark được xây bằng cách khai thác commit refactoring bằng RefactoringMiner, lọc bằng PurityChecker để chỉ giữ refactoring thuần mức method, bổ sung ngữ cảnh repository bằng Eclipse JDT, rồi compile với nhiều JDK và chạy test dưới JaCoCo; commit có mã refactoring không được test nào chạm tới bị loại [1]. Kết quả là 1.099 instance gồm Extract Method 441, Move Method 410, Extract And Move 142, Inline 71, Move And Rename 21, Move And Inline 14. Mỗi instance có mã trước refactoring, mã của developer sau refactoring, lệnh build (`compileCommand`) và JDK. Các loại có yếu tố Move chiếm hơn một nửa benchmark. Phân bố theo dự án không đều: guava chiếm 300 bài, gồm 250/410 bài Move Method và 220/317 bài Move cùng file, và lệnh build mà benchmark ghi cho cả 300 bài này đều có `-DskipTests`.

**Tiêu chí thành công.** Một đầu ra thành công khi được compile và qua test, **và** RefactoringMiner phát hiện đúng loại refactoring yêu cầu; CodeBLEU so với mã developer được báo cáo nhưng không nằm trong tiêu chí [1]. RefactoringMiner là công cụ phát hiện refactoring có độ chính xác cao (precision 99,6%, recall 94% trên 7.226 refactoring đã được chuyên gia kiểm tra ở bản 2.0 [8]), nên nó là oracle tốt cho câu hỏi "refactoring *có xảy ra* không". Nó không trả lời câu hỏi "refactoring có *đúng ý developer* không".

**Giao ước đầu ra cho Move.** Với Move, prompt bắt buộc đầu ra gồm ba khối: đường dẫn file đích, method chuyển đi dưới dạng `public static`, và method gốc gọi sang lớp đích (giao ước *static-delegate*) [1]. Harness chèn method vào trước dấu `}` cuối của file đích và **từ chối file đích trùng file nguồn**. Chính paper gốc ghi nhận một số "thành công" của multi-agent là quá khớp với test, chẳng hạn method rỗng vẫn compile [1]; phần Hạn chế của paper không bàn tới tính hợp lệ của oracle.

---

## 3. Công trình liên quan

Chúng tôi tổ chức công trình liên quan theo sáu chủ đề. Mỗi chủ đề kết thúc bằng một đoạn chỉ rõ bài này khác ở đâu. Việc khảo sát dựa trên tìm kiếm có chủ đích (vài chục truy vấn), không phải tổng quan hệ thống, nên các khẳng định "chưa có công trình nào" đều phải hiểu là "theo khảo sát của chúng tôi".

### 3.1. Benchmark refactoring và tính hợp lệ của oracle

Các benchmark refactoring hiện có chấm theo ba kiểu. Kiểu thứ nhất là *test + kiểm tra AST về loại refactoring*: RefactorBench gồm 100 tác vụ refactoring đa file viết tay trên các repository Python, chấm bằng unit test dựa trên AST, mỗi tác vụ có ba mức cụ thể của chỉ dẫn [12]; RefactorPlatform dựng harness có kiểm soát trên chính 100 tác vụ này và cho thấy chia khối theo AST hơn chia theo cửa sổ token 25–30 điểm %, còn một agent RAG gọn đạt 86% so với 66% của cách ủy thác cho sub-agent [13]; SWE-Refactor thuộc kiểu này [1]. Kiểu thứ hai là *test + luật tĩnh về mẫu mong muốn*: CodeTaste gồm 100 instance từ 87 repository ở 6 ngôn ngữ, đo Alignment = Pass × tỷ lệ tuân thủ chỉ dẫn [11]. Kiểu thứ ba là *phát hiện rồi áp lại* bằng engine (RefactoringMirror [3], xem 3.3).

Song song, có một dòng nghiên cứu ngày càng dày về tính hợp lệ của oracle trên các benchmark kiểu SWE-bench. PatchDiff so sánh vi sai bản vá với bản vá chuẩn và thấy 29,6% bản vá hợp lý hành xử khác bản vá chuẩn, trong đó 28,6% chắc chắn sai khi kiểm tra thủ công [14]. SWE-ABS làm mạnh test cho 50,2% bài của SWE-bench Verified và khiến agent dẫn đầu tụt hạng [15]. SWE-Bench+ và UTBoost cũng báo cáo các vấn đề về test yếu và rò rỉ lời giải [16, 17]. Trong sửa lỗi tự động, Qi và cộng sự cùng Smith và cộng sự đã chỉ ra từ 2015 rằng bản vá qua test thường quá khớp với test [19, 20]. Về phía khả năng dựng lại, các nghiên cứu về snapshot Java lịch sử cho thấy phần lớn lịch sử thay đổi không compile được nguyên trạng, chủ yếu vì phụ thuộc biến mất [22], và các benchmark kiểu SWE-bench mới hơn coi việc chạy bản vá chuẩn qua harness là bước xây dựng bắt buộc [21]. Ở phía định dạng, ràng buộc định dạng đầu ra được ghi nhận là làm giảm chất lượng suy luận của LLM [23].

Từ năm 2026, mối quan tâm về chất lượng oracle bắt đầu chuyển sang chính bài toán refactoring. SWE-Bench ProMax gồm 170 instance refactoring đa file lấy từ commit thật ở bảy ngôn ngữ; nhóm tác giả viết lại mô tả tác vụ và rà tay bộ test để loại test quá hẹp (từ chối lời giải đúng) lẫn test quá rộng (kiểm yêu cầu không được nêu), xuất phát từ một kiểm toán cho thấy gần 60% instance chưa giải được của SWE-bench Verified có test lỗi; model tốt nhất chỉ đạt 41,2% [55]. FrontierRefactor xét refactoring hướng hiệu năng ở bốn quy mô, từ kernel tính toán tới cả repository, kiểm tương đương chức năng bằng test ẩn và bộ thăm dò vi sai; 41,2% bài nộp tương đương chức năng nhưng không cải thiện được hiệu năng đã xác minh [56]. Gheyi và cộng sự dùng foundation model làm oracle phát hiện lỗi của công cụ refactoring trên 226 lỗi thật của IntelliJ IDEA, Eclipse và NetBeans thuộc 47 loại refactoring; ở lượt chạy đầu, GPT-OSS-20B đạt độ chính xác 80,5% và GPT-5.4 đạt 93,8% [57]. Ở mức phương pháp luận chung, BetterBench chấm 24 benchmark AI theo 46 thực hành tốt và thấy phần lớn không báo cáo ý nghĩa thống kê cũng như không dễ tái lập [58]; checklist ABC chỉ ra rằng lỗi ở thiết lập tác vụ hoặc cách chấm của benchmark agent, chẳng hạn SWE-bench Verified dùng test không đủ, có thể làm hiệu năng bị đánh giá sai tới 100% tương đối [59].

**Khác biệt của bài này.** Gần như toàn bộ tài liệu về oracle đo *dương tính giả* (lời giải sai được chấp nhận). Chúng tôi đo thêm hai chiều mà, theo khảo sát của chúng tôi, chưa được đo cho benchmark refactoring: *âm tính giả* (lời giải của developer bị cổng từ chối, mục 4.3) và *tính biểu diễn được của giao ước* (giao ước đầu ra không chứa được quyết định của developer, mục 4.2). Gần nhất với điểm thứ hai là tiêu chí "test lọc bỏ lời giải hợp lệ" của SWE-bench Verified [18] và thừa nhận của CodeTaste rằng một lựa chọn của con người không bao phủ mọi quyết định hợp lệ [11]. SWE-Bench ProMax [55] loại test quá hẹp bằng cách rà tay trước khi phát hành benchmark; chúng tôi đo âm tính giả của cổng trên một benchmark đã phát hành.

### 3.2. Phương pháp refactoring bằng LLM

Các phương pháp refactoring bằng LLM có thể xếp theo mức độ "LLM tự viết mã". Ở một đầu là prompt đơn: Shirafuji và cộng sự dùng few-shot với GPT-3.5 để đơn giản hóa chương trình Python, sinh nhiều ứng viên rồi lọc, một dạng sớm của Best-of-N [36]; Cordeiro và cộng sự đánh giá StarCoder2 trên 30 dự án Java và so mức giảm code smell với developer [37]. Ở giữa là các hệ dùng công cụ để *hướng dẫn* LLM: iSMELL ghép nhiều bộ phát hiện smell chuyên gia (gồm Feature Envy, động cơ của Move Method) vào prompt để LLM refactor [35]. Ở đầu kia là các hệ đa agent có vòng sửa: RefAgent dùng bốn agent (lập kế hoạch, sinh mã, compiler, tester) với vòng phản hồi compile và test kéo dài tới 20 lượt [34]. Hai công trình năm 2026 tiếp tục hướng LLM tự viết mã rồi sửa. RefactorAssist, cùng nhóm tác giả với [37], phân tích vì sao refactoring do LLM sinh trên 10 dự án Java làm hỏng unit test (nguyên nhân hàng đầu là hiểu sai ngữ cảnh hoặc ảo giác, 24,3%, và đổi tên sai hoặc không nhất quán, 15,3%), rồi sửa bằng một bước sửa tĩnh không dùng LLM cho lỗi import, ngoặc và biên dịch, tiếp theo là vòng sửa của agent dựa trên log test và diff; cấu hình tốt nhất sửa được tới 70,8% số lỗi còn lại [60]. REFINE là quy trình đa agent dựa trên bằng chứng phân tích tĩnh cho refactoring Java mức file; trên 450 file của 15 hệ thống, nó giảm 68–73% code smell phát hiện được, nhưng bước kiểm tra bảo toàn vẫn thấy rủi ro như thay đổi lời gọi assert/fail và xóa method public, nên tác giả coi đầu ra chỉ là ứng viên cần compile, test và người rà trước khi dùng [61].

MANTRA là phương pháp gần nhất với bài này về thiết lập: cùng model gpt-4o-mini-2024-07-18, cùng Java, cùng sáu loại refactoring mức method, cùng tiêu chí compile ∧ test ∧ RefactoringMiner [2]. MANTRA kết hợp RAG theo ngữ cảnh, ba agent Developer/Reviewer/Repair và học tăng cường bằng lời, đạt **582/703 (82,8%)** so với 61/703 (8,7%) của prompt thô. Ablation cho thấy bỏ agent Reviewer (agent chạy RefactoringMiner và gửi phản hồi) làm số thành công giảm 61,9%, bỏ agent Repair (tối đa 20 lần sửa) giảm 50,7% [2]. Nói cách khác, sức mạnh của MANTRA đến chủ yếu từ vòng kiểm tra và sửa, trong khi LLM vẫn tự viết toàn bộ mã.

Về chi phí của vòng sửa, Self-Debugging báo cáo mức tăng tới 12% và hiệu quả mẫu tương đương sinh nhiều hơn 10 lần ứng viên [33], nhưng Olausson và cộng sự chỉ ra rằng khi tính cả chi phí, self-repair nhiều khi không hơn lấy mẫu độc lập, nhất là khi ngân sách nhỏ, và bị giới hạn bởi chất lượng phản hồi [32].

**Khác biệt của bài này.** Các phương pháp trên đều để LLM viết mã refactoring rồi tìm cách sửa mã đó. ReStep không cho LLM viết mã cho bước đã có engine: đầu ra của LLM chỉ là một JSON xếp hạng ứng viên. Vì MANTRA và RefAgent dùng vòng sửa tới 20 lượt, chúng tôi đặt hai baseline ở cùng ngân sách nhỏ với ReStep (CFL ≤ 3 vòng phản hồi compiler, BoN ≤ 3 mẫu) và báo cáo chi phí theo số lời gọi, đúng tinh thần đánh giá có tính chi phí của [32].

### 3.3. LLM đề xuất, công cụ thực thi

Ý tưởng tách "LLM quyết định" khỏi "công cụ tất định thực thi" đã xuất hiện ở nhiều nơi. Trong refactoring, nhóm của Dig, Tsantalis và cộng sự xây một chuỗi trợ lý IntelliJ theo cùng công thức. EM-Assist để LLM sinh ứng viên Extract Method, dùng phân tích tĩnh của IDE loại ứng viên không hợp lệ, xếp hạng phần còn lại và để IntelliJ thực thi; nghiên cứu hình thành cho thấy 57,4% gợi ý thô của LLM chứa đoạn không hợp lệ để extract, và trên 1.752 Extract Method thật, recall top-5 đạt 53,4% so với 39,4% của công cụ tĩnh tốt nhất [4, 5]. **MM-assist** làm điều tương tự cho Move Method: trong 2.016 gợi ý của LLM, tới 80% là ảo giác; công cụ lọc lớp đích ảo giác bằng precondition của IntelliJ, dùng embedding và RAG nhận biết refactoring, để LLM xếp hạng, rồi để IDE thực thi; recall cải thiện 1,7 lần trên benchmark phổ biến và ít nhất 2,4 lần trên 210 refactoring nguồn mở gần đây, 82,8% gợi ý được 30 người dùng đánh giá tích cực [6]. CoRenameAgent mở rộng sang rename phối hợp, để agent suy ra phạm vi và gọi API refactoring của IntelliJ, đạt F1 cao hơn RENAS 2,3–3,1 lần [7].

RefactoringMirror đi theo hướng ngược lại: để LLM refactor tự do, phát hiện các refactoring LLM đã làm rồi *áp lại* chúng bằng engine IntelliJ đã được kiểm thử. Trong cùng nghiên cứu, 13/176 lời giải của ChatGPT là không an toàn (đổi chức năng hoặc lỗi cú pháp), còn RefactoringMirror nhận diện và áp lại chính xác **94,3%** refactoring của LLM và tránh được mọi lời giải lỗi [3]. Ngoài refactoring, MELT và PyCraft dùng LLM để sinh ví dụ, từ đó suy ra luật biến đổi Comby để công cụ tất định thực thi [41, 42]; AutoClean của Uber giao các phép viết lại tất định cho PolyglotPiranha với nguyên tắc "công cụ tĩnh xử lý tốt các phép viết lại tất định; AI hữu ích nhất cho quyết định lan truyền" [40]. Ở chiều ngược lại, hệ di trú mã của Google để công cụ tất định tìm vị trí cần sửa và LLM sinh chỉnh sửa, với 74,45% thay đổi do LLM tạo [43]; CodePlan dùng phân tích phụ thuộc tất định để lập kế hoạch cho các chỉnh sửa của LLM [27].

**Khác biệt của bài này.** Chúng tôi ghi nhận rõ **MM-assist [6] là tiền lệ trực tiếp cho công thức "ứng viên đã lọc precondition + LLM xếp hạng" mà ReStep dùng.** Điểm khác của ReStep nằm ở ba chỗ. (a) Engine của ReStep là engine tất định viết riêng cho giao ước của benchmark (static-delegate cho Move, tách đoạn câu lệnh cho Extract), không phải thao tác refactoring của IDE. (b) ReStep được đánh giá đầu-cuối trên SWE-Refactor dưới cổng compile ∧ test ∧ RefactoringMiner, còn MM-assist báo cáo recall của lớp đích. (c) Quan trọng nhất, các hệ trên *giả định* phép tách quyết định/thực thi là có lợi; chúng tôi *đo* phép tách đó bằng cách hoán đổi cả hai bên trên cùng instance, với các nhánh đối chứng có cùng thông tin (Acand) và cùng ngân sách (CFL, BoN). Khác với RefactoringMirror, ReStep dùng engine từ đầu chứ không áp lại sau khi LLM đã viết mã.

### 3.4. Quy kết lỗi và thay thế oracle

Bằng chứng rằng lỗi chỉnh sửa mã của LLM có phần lớn nằm ở khâu thực thi đến từ nhiều nguồn. Trong SWE-agent, chỉ riêng giao diện chỉnh sửa đáng giá 7,7 điểm trên SWE-bench Lite (18,0% xuống 10,3% khi bỏ lệnh edit); 51,7% quỹ đạo có ít nhất một lần chỉnh sửa thất bại, xác suất cuối cùng thành công giảm từ 90,5% xuống 57,2% sau một lần chỉnh sửa hỏng, và 23,4% bài không giải được là do chuỗi chỉnh sửa hỏng [25]. Trên benchmark refactoring 89 bài của Aider, chỉ đổi định dạng chỉnh sửa sang unified diff đã nâng GPT-4 Turbo từ 20% lên 61% [28]. Agentless cho thấy một pipeline cố định định vị → sửa → kiểm tra đạt 32,00% trên SWE-bench Lite với chi phí $0,70 mỗi bài [26].

Về phương pháp quy kết, cách phổ biến trong kỹ thuật phần mềm là *thay oracle cho một khâu*: SWE-bench dùng oracle retrieval làm cận trên (1,96% → 4,80% với Claude 2) [24]; Zhao và cộng sự cho các hệ RAG-APR định vị hoàn hảo và thấy thành công vẫn dưới 50% [29]. Trong hệ đa agent, Who&When chú thích agent và bước gây lỗi trên log của 127 hệ, và cho thấy quy kết tự động rất kém tin cậy (53,5% đúng agent, 14,2% đúng bước) [30]; AgenTracer dán nhãn bước gây lỗi bằng *phát lại phản thực tế* (thay một bước bằng hành động đã sửa rồi mô phỏng lại) [31].

**Khác biệt của bài này.** Thí nghiệm hoán đổi của chúng tôi là phiên bản *can thiệp, giai thừa* của ý tưởng oracle retrieval và phát lại phản thực tế: thay ở mức khâu chứ không ở mức bước, thay cả hai khâu theo cả hai chiều (quyết định ∈ {LLM, developer} × thực thi ∈ {LLM, engine}), và mỗi yếu tố có oracle tất định (lớp đích thật của developer, engine thực thi). Cách này tránh hẳn sự kém tin cậy của quy kết bằng LLM-as-judge [30]. Theo khảo sát của chúng tôi (không đầy đủ), chưa có công trình SE nào chạy đủ thiết kế 2×2 này.

### 3.5. Bảo toàn hành vi và metric đồng thuận với developer

Tính đúng của refactoring có hai mặt: bảo toàn hành vi và chất lượng thiết kế. Về bảo toàn hành vi, như đã nêu, test bỏ sót khoảng một phần năm refactoring không tương đương [10] và chỉ phủ khoảng 22% mã bị refactor trong dự án thật [44]. Bản thân engine refactoring của IDE cũng có lỗi: kiểm thử tự động engine của Eclipse, NetBeans và JastAdd tìm thấy 57 lỗi gây lỗi compile và 63 lỗi đổi hành vi [45]; nghiên cứu hệ thống đầu tiên trên 518 lỗi engine của Eclipse, IntelliJ IDEA và NetBeans cho thấy Extract (28,76%), Inline (16,99%) và Move (15,44%) là ba loại dễ lỗi nhất, với 66 lỗi đổi hành vi [46]. RefactoringMiner rất chính xác ở các loại đơn (precision và recall khoảng 0,98–0,99 cho Move Method và Extract Method) nhưng recall cho Extract And Move Method chỉ 0,701 trên benchmark của chính công cụ [8, 9].

Về đồng thuận với developer, các công trình khuyến nghị refactoring chấm bằng việc khớp với *một* lựa chọn của developer. EM-Assist coi một gợi ý Extract Method là khớp khi dòng đầu và dòng cuối lệch trong khoảng 1–3% độ dài method [4]; GEMS đối chiếu với tập câu lệnh chuẩn [54]. MANTRA báo cáo hai mức: thành công, rồi *giống hệt* refactoring của developer, và chỉ **105/582 (18%)** thành công của MANTRA giống hệt developer [2]. CodeTaste định nghĩa thành công là khớp lựa chọn của con người và cho thấy con số sụp từ 69,6% (khi được chỉ dẫn cụ thể) xuống 7,9% (chế độ trực tiếp, chỉ biết vùng cần refactor), 15,1% khi lập kế hoạch và 20,6% khi chọn kế hoạch bằng oracle; chính các tác giả thừa nhận Alignment "không bắt được mọi quyết định refactoring hợp lệ", và bộ luật của họ đồng thuận với chuyên gia 80% (κ = 0,60) [11].

**Khác biệt của bài này.** Aligned Success gần với cách báo cáo hai mức của MANTRA, nhưng (i) đòi *cả* cổng chính thức *lẫn* khớp quyết định cấu trúc (Move: khớp file và kiểu đích; Extract: Jaccard ≥ 0,8 giữa tập câu lệnh bị lấy khỏi method gốc ở hai phía, một dạng tương tự theo tập của dung sai dòng ở EM-Assist; Inline: khớp tập method nhận phần inline), (ii) được tính trên *mọi* nhánh, kể cả baseline không dùng LLM, và (iii) được đặt cạnh phép đo tính biểu diễn được của giao ước, nên có thể tách "không khớp vì chọn khác" khỏi "không khớp vì không được phép khớp". Theo khảo sát của chúng tôi, chưa có công trình nào kết hợp một cổng đúng đắn với một cổng đồng thuận theo cách này trên toàn bộ một benchmark.

### 3.6. Khuyến nghị Move Method

Khuyến nghị Move Method có lịch sử dài. JDeodorant dùng khoảng cách Jaccard giữa method và các lớp [48]; JMove dùng tập phụ thuộc, và trên 195 cơ hội Move Method tổng hợp, precision của JMove nằm trong khoảng 21–32% còn JDeodorant tối đa 15% [47]; MethodBook dùng mô hình chủ đề quan hệ và cho 80 developer đánh giá gợi ý [49]; PathMove dùng biểu diễn đường đi kiểu code2vec, đạt precision trung bình 0,376 trên tập JMove và lập luận rằng precision quan trọng hơn recall trong thực tế [50]. Các phương pháp học sâu phát hiện Feature Envy và gợi ý lớp đích [51], trong đó feTruth huấn luyện trên các Move thật do RefactoringMiner khai thác nhưng phải lọc dương tính giả bằng heuristic và cây quyết định [52]; HMove dùng mạng nơ-ron siêu đồ thị kết hợp LLM kiểm tra precondition [53]. MM-assist [6] là đại diện mới nhất, kết hợp LLM, IDE và embedding. Một quan sát xuyên suốt là kết quả trên tập *tổng hợp* (chuyển method về lớp gốc) cao hơn hẳn trên Move *thật* của developer.

**Khác biệt của bài này.** Bộ xếp hạng heuristic của ReStep không phải đóng góp chính; nó là baseline Z và là nguồn ứng viên. Điều chúng tôi bổ sung là đo xem recall của bộ xếp hạng phụ thuộc vào giao ước đến mức nào (Recall@5 từ 0,17 lên 0,66 khi nới giao ước, mục 9.4), và chỉ ra rằng trên SWE-Refactor, một heuristic có thể thắng LLM theo metric chính thức nhưng thua xa về đồng thuận với developer.

---

## 4. Tái lập và kiểm toán tính hợp lệ cấu trúc của oracle (RQ1)

RQ1 gồm hai câu hỏi con:

- **RQ1a — Tái lập:** Khi chạy lại simple prompt của SWE-Refactor bằng harness của chúng tôi, kết quả thu được là gì và có những khác biệt điều kiện nào so với nghiên cứu gốc?
- **RQ1b — Tính hợp lệ cấu trúc:** Cổng đánh giá phản ánh đến đâu khái niệm "refactoring thành công", xét khả năng biểu diễn quyết định của developer, khả năng chấp nhận lời giải developer và việc thực sự chạy test?

Phần tái lập mô tả harness (mục 4.1) và giới hạn so sánh với số đã công bố (mục 4.5). Phần kiểm toán tính hợp lệ cấu trúc xem xét oracle chấp nhận và từ chối điều gì, qua giao ước đầu ra, lời giải developer và phạm vi chạy test (mục 4.2–4.4).

### 4.1. Harness tái lập

Harness của chúng tôi làm đúng như mô tả trong mục 3.2 của paper gốc [1], và phần ghép mã được chuyển từ mã chấm đã công bố (`llm_refactoring.py`):

- **Ghép đầu ra** vào repository ở commit trước refactoring. Đầu ra của LLM gồm các khối ngăn bởi một dòng 26 ký tự `#`. Với Move, ba khối cuối là đường dẫn file đích, method chuyển đi và method gốc sau sửa. Với Extract và Inline, chỉ khối cuối được dùng.
- **RefactoringMiner 3.0.10** (JDK 21, timeout 300 giây) phải phát hiện đúng loại, ở chế độ một file (`-scr`) hoặc hai file (`-spr`). Với Move, RefactoringMiner thấy file nguồn đã *xóa* method, còn bước build dùng bản có method delegate; tức RefactoringMiner kiểm tra việc "di chuyển", còn build kiểm tra bản static-delegate.
- **Build + test** bằng `compileCommand` của benchmark với đúng JDK (timeout 3.600 giây). Gradle được thêm `--no-daemon --no-build-cache --max-workers=4` để tránh cạn tài nguyên. 93 lệnh của commons-io thiếu dấu nháy đóng và được vá đúng chỗ đó.

Kết quả được ghi theo thang bốn tầng parse → cấu trúc → RefactoringMiner → build, dừng ở tầng đầu tiên trượt. `official = RefactoringMiner ∧ build`. Lời giải trượt ở parse, cấu trúc hay RefactoringMiner được tính là thất bại (không bị loại khỏi mẫu số).

**Lỗi hạ tầng** được nhận diện từ log build theo sáu nhóm mẫu (khóa, mạng, cache, JVM con chết, thiếu tài nguyên, workspace) và chạy lại tối đa 3 lần. Sau 3 lần mà vẫn lỗi hạ tầng thì loại khỏi so sánh: dưới 1% mỗi nhánh trong các lượt chính. Log có lỗi compile thật hoặc vi phạm Checkstyle/Spotless thì luôn được tính là thất bại thật, kể cả khi trong log còn dòng lỗi mạng. Quy tắc phân loại áp dụng như nhau cho mọi nhánh, và các lần chỉnh quy tắc trong lúc chạy (mục 8.4) đều nhằm *không* xếp nhầm thất bại thật thành lỗi hạ tầng, vì xếp nhầm như vậy sẽ thiên vị các nhánh hay sinh mã sai.

### 4.2. Giao ước không biểu diễn được quyết định của developer

Việc tái lập cho biết kết quả thu được khi áp dụng cổng đánh giá trong điều kiện của nghiên cứu này. Tuy nhiên, tỷ lệ qua cổng chưa tự nó cho biết một lời giải có khớp với quyết định của developer hay đã được kiểm tra hành vi đầy đủ. Vì vậy, chúng tôi tiếp tục xem xét tính hợp lệ cấu trúc của oracle: cổng đang đo những khía cạnh nào của một refactoring thành công và còn giới hạn nào khi diễn giải kết quả.

- **317/431 bài Move (74%)**, gồm 308/410 Move Method và 9/21 Move And Rename, là developer chuyển method sang một kiểu nằm **trong cùng file** (lớp lồng hoặc lớp bao ngoài). Giao ước static-delegate cấm file đích trùng file nguồn, nên với giao ước gốc, không phương pháp nào làm đúng ý developer được ở các bài này.
- **LLM thường muốn làm đúng như developer.** Trên 317 bài Move cùng file, simple prompt chọn chính file nguồn làm đích ở 173 bài và bị harness từ chối ngay ở tầng cấu trúc.
- Kiểm tra precondition của engine trên lớp đích của developer: 313/431 khả thi về mặt cơ học. Tuy vậy, lớp đó chỉ nằm trong tập ứng viên hợp lệ theo giao ước ở **67/431** bài (15,5%), và đó là trần của mọi nhánh chọn trong tập ứng viên.

Hệ quả là trên phần lớn bài Move, "thành công" theo benchmark *bắt buộc* phải là một lời giải khác với developer. Đây là giới hạn về khả năng biểu diễn của giao ước: quyết định của developer bị loại khỏi không gian lời giải được phép. Một quyết định khác developer vẫn có thể hợp lý; việc khác developer tự nó chưa chứng minh lời giải sai hoặc không bảo toàn hành vi.

### 4.3. Lời giải của developer qua cổng (P1)

Chúng tôi chạy chính commit của developer qua cổng (RefactoringMiner + build + test), mỗi bài build 3 lần. Một bài "qua" khi RefactoringMiner phát hiện đúng loại và mọi lần build không lỗi hạ tầng đều xanh. 11 bài lỗi hạ tầng ở cả 3 lần nên bị loại; 22 bài có test chập chờn (kết quả khác nhau giữa các lần).

**Bảng 0.** Lời giải của developer qua cổng, theo loại (1.088 bài xác định được).

| Nhóm | n | Developer qua | % |
|---|---|---|---|
| Extract Method | 438 | 229 | 52% |
| Move Method, cùng file | 306 | 228 | 75% |
| Move Method, khác file | 101 | 12 | 12% |
| Extract And Move Method | 142 | 5 | 4% |
| Inline Method | 70 | 54 | 77% |
| Move And Rename Method | 17 | 7 | 41% |
| Move And Inline Method | 14 | 0 | 0% |
| **Tổng** | **1.088** | **535** | **49,2% (Wilson 95%: 46,2–52,1%)** |

Trong thiết lập của chúng tôi, khoảng một nửa số commit developer xác định được kết quả không qua cổng. Một mẫu 100 bài chạy riêng (47,3%, khoảng tin cậy 37,5–57,4%) khớp với lượt đủ tập ở 97/100 bài. Hai điểm đáng chú ý: Move *khác file*, nhóm duy nhất trong Move mà giao ước gốc biểu diễn được, lại có tỷ lệ developer qua cổng thấp nhất (12%); còn Move cùng file qua 75% khi chạy commit thật, nhưng giao ước gốc không cho phép lời giải đó. Thất bại của commit developer có thể liên quan đến môi trường dựng lại hoặc cơ chế chấm; phép kiểm tra này chưa tách được hết các nguyên nhân đó (mục 11.3).

Paper gốc kiểm tra commit của developer ở bước khai thác (compile và chạy test) nhưng, theo chúng tôi đọc, không cho lời giải developer đi qua toàn bộ cổng chấm đầu ra của LLM [1]. P1 chính là phép kiểm tra đó.

### 4.4. Cổng test không chạy test ở guava

Cả 300 bài của guava có `compileCommand` chứa `-DskipTests`. Với các bài này, cổng "build + test" của benchmark thực chất là "RefactoringMiner + compile". guava chiếm 27% benchmark, 61% bài Move Method và 69% bài Move cùng file, nên mọi kết quả Move phụ thuộc nặng vào dự án này. Chúng tôi giữ nguyên lệnh của benchmark ở bảng chính để trung thành với cổng gốc, và báo cáo riêng phần guava và phần không guava ở mục 9.8.

Gộp mục 4.3 và 4.4, **tập kiểm chứng được** (developer qua cổng và dự án thật sự chạy test) chỉ có **271 bài**: 222 Extract, 19 Inline, 21 Move Method, 4 Move And Rename, 5 Extract And Move. Phần Move của benchmark gần như không kiểm chứng được bằng test.

### 4.5. Vì sao số tái lập không so trực tiếp với số đã công bố

Simple prompt tái lập của chúng tôi đạt 116/1.099, trong khi paper gốc báo cáo 438/1.099 cho cùng model [1]. Chúng tôi **không** coi đây là một phép so sánh cùng điều kiện, và cũng không dùng số công bố làm baseline. Theo mã chấm đã công bố, các dự án Gradle được build với `-x test`, tức bỏ qua bước chạy test, còn cổng strict của chúng tôi chạy đúng `compileCommand` của benchmark gồm cả test; ngoài ra chúng tôi gọi model qua OpenRouter và phải dựng lại prompt cho 415/1.099 instance (37,8%) không có prompt lưu (mục 8.4). Vì vậy toàn bộ so sánh trong bài là so sánh **ghép cặp, cùng cổng, cùng model** giữa các nhánh do chính chúng tôi chạy. Phép chấm lại đầu ra đã công bố dưới cổng của chúng tôi (P4b) chưa hoàn tất trên đủ tập nên theo nguyên tắc số liệu (mục 8.1) không được báo cáo.

**Trả lời RQ1a — Tái lập.** Simple prompt đạt 116/1.099 bài trong thiết lập của chúng tôi. Khác biệt về việc chạy test, kênh gọi model và prompt được dựng lại khiến kết quả này chưa thể so trực tiếp với 438/1.099 của paper gốc hoặc quy chênh lệch cho chất lượng phương pháp. Vì vậy, các so sánh phương pháp trong bài dùng các nhánh do chúng tôi chạy dưới cùng cổng và cùng model.

**Trả lời RQ1b — Tính hợp lệ cấu trúc.** Oracle có thể chấp nhận lời giải khác quyết định của developer, trong khi giao ước đầu ra không biểu diễn được quyết định đó ở 74% bài Move. Trong thiết lập kiểm tra commit developer, 49,2% lời giải xác định được kết quả qua cổng; ngoài ra, 27% benchmark không chạy test theo lệnh được lưu. Tập 271 bài thỏa cả hai điều kiện developer qua cổng và dự án thực sự chạy test cung cấp phạm vi đánh giá có kiểm chứng rõ hơn. Những phát hiện này giới hạn cách diễn giải nhãn "thành công": qua cổng chưa bảo đảm khớp developer hoặc bảo toàn hành vi đầy đủ, còn developer trượt cổng chưa đủ để quy lỗi hoàn toàn cho oracle.

---

## 5. Thiết kế hoán đổi (RQ2)

Ý tưởng cốt lõi: một lời giải refactoring được tạo bởi hai vai trò, *người quyết định* (chọn lớp đích, chọn đoạn mã cần extract) và *người thực thi* (viết mã hiện thực quyết định đó). Bằng cách hoán đổi từng vai trò giữa LLM, developer, heuristic và engine tất định trên **cùng một instance**, chúng tôi đo được đóng góp của từng vai trò mà không cần phân loại lỗi thủ công.

| Nhánh | Ai quyết định | Ai thực thi | Lời gọi LLM | Kiểm tra trong vòng | Vai trò |
|---|---|---|---|---|---|
| **A** | LLM | LLM | 1 | không | Simple prompt của paper (prompt đã lưu hoặc dựng lại, mục 8.1) |
| Acand | LLM (có danh sách ứng viên của C) | LLM | 1 | không | Cân bằng thông tin với C |
| **B** | Developer | LLM | 1 | không | LLM có thực thi được khi quyết định đã đúng? |
| **C** | LLM xếp hạng ứng viên | Engine | 1, thêm 1 nếu dự phòng | ≤ 3, tới RefactoringMiner | **ReStep** |
| **D** | Developer | Engine | 0 | không | Trần engine (chẩn đoán) |
| **Z** | Heuristic (thứ tự của bộ xếp hạng) | Engine | 0 | ≤ 3, tới RefactoringMiner | Baseline không dùng LLM |
| CFL | LLM | LLM + phản hồi lỗi | ≤ 3 | ≤ 3, tới RefactoringMiner | Baseline vòng sửa |
| BoN | LLM (nhiều mẫu, T = 0,8) | LLM | ≤ 3 | ≤ 3, tới RefactoringMiner | Baseline lấy mẫu: giữ mẫu đầu tiên qua thang kiểm tra |

B và D dùng đáp án nên **chỉ để chẩn đoán**, không phải phương pháp cạnh tranh.

Từ các nhánh này, chúng tôi định nghĩa trước (trong `PREREGISTRATION.md`) các đại lượng quy kết: *lợi ích engine khi cùng thông tin* S(C) − S(Acand); *lợi ích của thông tin ứng viên* S(Acand) − S(A); *lợi ích quyết định hoàn hảo khi LLM tự viết mã* S(B) − S(A); *lỗi thực thi thuần của LLM* 1 − S(B); *chi phí quyết định của LLM* S(D) − S(C); và *giá trị LLM so với heuristic* S(C) − S(Z). Nhánh Acand là đối chứng quan trọng cho tính công bằng: nó nhận **đúng** danh sách ứng viên mà C nhận, nên C − Acand cô lập tác dụng của việc đổi người thực thi khỏi tác dụng của thông tin ứng viên. Lưu ý C − Acand đổi cùng lúc hai thứ: người viết mã và việc được thử lại tới 3 ứng viên; mục 9.10 tách hai yếu tố này bằng cách bỏ RefactoringMiner khỏi vòng lặp của C. CFL và BoN là hai cách phổ biến nhất để "cứu" mã do LLM viết (vòng sửa kiểu MANTRA/RefAgent [2, 34] và lấy mẫu kiểu [36]), được giới hạn cùng ngân sách với ReStep.

Năm giả thuyết được đăng ký trước kèm tiêu chí bác bỏ: H1 (thay bên thực thi tăng thành công khi giữ nguyên thông tin, C vs Acand), H2 (thông tin ứng viên tự nó không giải thích phần lớn lợi ích), H3 (quyết định hoàn hảo giúp ít khi LLM vẫn tự viết mã), H4 (engine không thua vòng phản hồi lỗi cùng ngân sách) và H5 (LLM có giá trị so với heuristic không dùng LLM).

---

## 6. ReStep

**Nguyên lý:** LLM chỉ chọn trong tập ứng viên đã kiểm tra precondition và trả về JSON (`ranking`, `new_name`, `rationale`). Engine tất định thực thi. Mỗi bước qua thang kiểm tra: parse → cấu trúc → RefactoringMiner → build + test. Công thức "ứng viên đã lọc precondition + LLM xếp hạng" kế thừa trực tiếp từ MM-assist [6]; điểm mới của ReStep nằm ở engine tất định cho giao ước của benchmark, ở thang kiểm tra theo bước và ở việc được đánh giá đầu-cuối trong một thiết kế hoán đổi có đối chứng.

**Engine Move (static-delegate).**

- **Ứng viên:** các file Java cùng module, khác file nguồn (không chuyển mã chính sang mã test), có ít nhất một dấu hiệu liên quan. Điểm là tổng có trọng số của 11 dấu hiệu: lời gọi sang lớp đó 2,5; kiểu tham số 2,0; lớp cha 2,0; kiểu field được dùng 1,5; lớp con 1,5; số lần nhắc tên trong thân method (tối đa 5) 1,0; kiểu trả về 0,8; cùng package 0,7; tên kiểu tiện ích 0,6; cặp test 0,5; lớp test của lớp được nhắc tới 3,0. Trọng số đặt tiên nghiệm, không chỉnh trên benchmark.
- **Lọc precondition:** chạy thử engine trên 15 ứng viên điểm cao nhất, giữ tối đa k = 5 ứng viên khả thi. Danh sách này dùng chung cho C và Acand. Engine từ chối constructor, method abstract, method dùng `super` hoặc `this(...)`, method ghi vào field không truy cập được từ lớp đích, và đích trùng tên method với cùng số tham số.
- **Biến đổi:** sao chép method vào lớp đích thành `public static`; thành viên instance của lớp cũ viết lại thành `self.x` với tham số đầu `self`; field không truy cập được nhưng chỉ được đọc thì nâng thành tham số; helper private được truyền qua method reference; thân method gốc được thay bằng lời gọi delegate có tên đầy đủ. Không chỗ gọi nào trong dự án bị sửa.
- **Vòng thử:** engine đi theo thứ tự LLM xếp và dừng ở ứng viên đầu tiên qua tới tầng RefactoringMiner, tối đa 3 lần kiểm tra. Ứng viên bị engine từ chối không tốn lượt.
- **Dự phòng:** nếu không ứng viên nào qua, LLM tự viết mã bằng prompt gốc kèm lớp đích nó xếp đầu (một lời gọi thêm). Đầu ra dự phòng không qua vòng kiểm tra, chỉ qua chấm cuối.
- **Giao ước mở rộng:** cho phép đích là kiểu lồng, kiểu bao ngoài hoặc kiểu anh em trong cùng file, đọc tên kiểu từ vỏ `class X { … }` của khối mã. Bộ xếp hạng thêm hai dấu hiệu cùng file (trọng số 1,0, đặt tiên nghiệm).

**Engine Extract** (bật bằng `--extract-engine`). Ứng viên là mọi dãy câu lệnh liên tiếp trong một khối, dài tối đa 60 câu lệnh, trừ đoạn bằng cả thân method. Một đoạn khả thi khi: không có `break`/`continue` thoát khỏi đoạn; `return` chỉ được phép nếu đoạn là đuôi của thân method; biến vào có kiểu biết được; và có tối đa một giá trị ra. Engine tạo method `private` (thêm `static` nếu method gốc static) ngay sau method gốc và thay đoạn bằng lời gọi. Heuristic của Z ưu tiên đoạn chiếm khoảng 60% thân method, ít tham số, có nhiều hơn một câu lệnh. Đoạn của developer khả thi theo engine ở 324/441 bài; các bài còn lại chủ yếu vướng `return` giữa đoạn (28) hoặc nhiều hơn một giá trị ra (12).

**Tỷ lệ đường đi** (1.099 bài, giao ước gốc, engine Extract tắt): engine 346, dự phòng 85, không có engine cho loại đó 668.

Thiết kế này có ba hệ quả cần nói rõ khi đọc kết quả. Thứ nhất, LLM không bao giờ phải sinh mã cho phép Move khi đi đường engine, nên các lỗi thực thi kiểu "chỉnh sửa hỏng" [25] bị loại theo cấu trúc chứ không phải bằng vòng sửa. Thứ hai, với các loại chưa có engine, nhánh C gửi đúng prompt của A, và do bộ nhớ đệm lời gọi LLM dùng chung khóa, C nhận **đúng câu trả lời của A** ở 618/668 bài (50 bài còn lại do hai nhánh gọi song song khi chưa có cache, nhiệt độ 0). Mọi khác biệt giữa C và A ở Extract, Inline, Extract And Move vì thế chỉ là nhiễu, và so sánh C với A trên 1.099 bài bị pha loãng bởi các cặp giống hệt. Thứ ba, đầu ra của engine luôn có cùng một hình dạng mà RefactoringMiner nhận ra ổn định; mức tăng từ A lên C phản ánh việc khớp giao ước của bộ chấm cộng với vòng thử lại, chưa chắc là viết mã tốt hơn nói chung.

---

## 7. Aligned Success

| Loại | Điều kiện "khớp developer" | Kiểm tra trên chính lời giải developer |
|---|---|---|
| Move, Move And Rename | Cùng file **và** cùng kiểu đích (kể cả kiểu lồng). Tên mới không tính | — |
| Extract | Jaccard ≥ 0,8 giữa tập câu lệnh bị lấy khỏi method gốc ở đầu ra và ở commit developer; đầu ra phải lấy ra ít nhất 1 câu lệnh | khớp 433/441; mã không đổi khớp 0/441 |
| Extract And Move | Cùng lớp đích **và** Jaccard ≥ 0,8 giữa thân method mới và method developer tách ra | đáp án có ở 141/142 bài |
| Inline (SiteMatch) | Tập method có số lời gọi tới method bị inline *giảm* phải trùng với tập đó ở commit developer | khớp 63/63 bài xác định được; 8/71 không xác định được, tính AS = 0 |

"Câu lệnh" là chuỗi token giữa các dấu `;`, `{`, `}`, bỏ khoảng trắng, so dạng tập. **Aligned Success (AS)** = thành công chính thức **và** khớp developer. Metric tính lại được từ đầu ra đã lưu mà không cần gọi LLM; mọi số AS trong bài được tính lại bằng định nghĩa trên cho mọi nhánh.

AS cho Extract không so với thân method *mới* của developer, vì developer thường đổi tên biến trong method mới: cách so đó chỉ coi 88/441 lời giải của chính developer là khớp. Định nghĩa AS này được chốt sau ngày đăng ký trước và áp dụng như nhau cho mọi nhánh.

Chúng tôi gọi AS là "đồng thuận với developer", không gọi là "độ đúng". Một lớp đích khác developer vẫn có thể là một thiết kế hợp lý; các công trình trước cũng thừa nhận điều này và bổ sung bằng nghiên cứu người dùng [6, 11, 49]. Vì vậy AS nên được đọc như một **cận dưới** của số lời giải chấp nhận được, và là thước đo bổ sung, không thay thế cho thành công chính thức. Ngưỡng Jaccard 0,8 là lựa chọn của chúng tôi; nó đóng vai trò tương tự dung sai 1–3% độ dài method của EM-Assist [4], và theo khảo sát của chúng tôi chưa có quy ước chung cho ngưỡng này.

---

## 8. Thiết lập thực nghiệm

### 8.1. Dữ liệu, model và nguyên tắc số liệu

- **Dữ liệu:** toàn bộ 1.099 instance (Zenodo v4) cho mọi kết quả chính; 431 bài Move cho giao ước mở rộng và các phép kiểm tra độ vững; 441 bài Extract Method cho engine Extract. Phần phương sai (mục 9.7) dùng pilot 200 bài phân tầng theo loại (37 bài mỗi tầng) và 85 bài Move cho giao ước mở rộng.
- **Model:** `gpt-4o-mini-2024-07-18` qua OpenRouter, temperature 0, seed 7, tối đa 4.096 token đầu ra; BoN dùng temperature 0,8. Bước quyết định của C dùng JSON mode. Full chạy một lần; pilot chạy 3 lần (rep 0–2). Chúng tôi chọn đúng model mà SWE-Refactor và MANTRA dùng cho thí nghiệm chính [1, 2].
  - 8 instance hibernate-orm (4 prompt đã lưu, 4 prompt dựng lại) có prompt quá dài so với giới hạn 128k token của OpenRouter. Với các bài này, chúng tôi cắt khối "Project Structure", giữ các file gần file nguồn nhất.

> **Nguyên tắc số liệu.** Bảng kết quả chỉ giữ những lượt chúng tôi tự chạy **trọn vẹn từ đầu đến cuối** (tự sinh đầu ra và tự chấm trên đủ tập dữ liệu đã định), liệt kê ở Phụ lục A. Không dùng số tự báo cáo của paper gốc làm kết quả, không dùng đầu ra đã công bố trên Zenodo, và không dùng các lượt chạy chưa xong. Riêng lượt engine Extract (`extract_v5`), hai nhánh không dùng LLM (D, Z) chạy đủ, còn hai nhánh dùng LLM (C, Acand) chỉ có 112/441 bài vì lỗi chuyển tiếp của OpenRouter; chúng tôi chỉ báo cáo D và Z ở mục 9.1 và đưa phần C, Acand vào Phụ lục C như kết quả sơ bộ. Số liệu của công trình khác chỉ xuất hiện ở mục 1, 3 và 10 để đặt bối cảnh, không được trộn vào bảng kết quả.

**Nguồn gốc dữ liệu.** Không con số kết quả nào trong bài lấy từ kết quả chạy của paper SWE-Refactor. Bảng dưới liệt kê những gì lấy từ gói dữ liệu của paper (chỉ dùng làm đầu vào) và những gì do chúng tôi tự sinh.

| Thành phần | Nguồn | Vai trò |
|---|---|---|
| 1.099 instance (mã trước/sau refactoring, lệnh build, JDK, loại refactoring) | Gói dữ liệu SWE-Refactor (Zenodo v4) | Đầu vào: định nghĩa bài toán và đáp án của developer |
| Văn bản prompt simple prompt | 684/1.099 instance (62,2%): văn bản prompt đọc từ file kết quả simple prompt gpt-4o-mini đã công bố; 415 instance còn lại (37,8%): dựng từ template của paper | Chỉ dùng **văn bản prompt** để đầu vào giống paper; câu trả lời của LLM, cờ thành công và mọi trường kết quả khác trong các file đó **không** được đọc |
| Mã ghép đầu ra, RefactoringMiner 3.0.10 | Mã chấm và công cụ trong gói của paper | Một phần của harness |
| Đầu ra LLM của mọi nhánh | Chúng tôi tự gọi `gpt-4o-mini-2024-07-18` qua OpenRouter | Kết quả |
| Chấm RefactoringMiner + build + test, P1, AS, thống kê | Harness và script của chúng tôi, chạy trên máy của nhóm | Kết quả |
| Số tự báo cáo của paper (438, 451, 579/1.099) | Paper [1] | Chỉ được nhắc ở mục 1 và 4.5 để giải thích vì sao không so sánh trực tiếp; không có trong bảng nào |

Mã nguồn có các lệnh đọc kết quả đã công bố (`calibrate`, `audit-harness`, nhánh "Apub" của lệnh `report`), dùng cho kiểm toán harness và P4b. Không lệnh nào trong số đó sinh ra số liệu của bài. Mẫu pilot (`pilot_order_v2.json`) được lấy trên toàn bộ 1.099 instance, không dựa vào kết quả công bố.

### 8.2. Ngân sách và tính công bằng giữa các nhánh

- **Ngân sách:** trần 3 lời gọi LLM và 3 lần kiểm tra trong vòng mỗi instance cho C, CFL và BoN. Thực tế C dùng tối đa 2 lời gọi (quyết định, cộng dự phòng). Số lời gọi LLM trung bình mỗi instance (Full, giao ước gốc): A 1,00; C 1,04; CFL 1,96; BoN 1,99; D, Z 0. Con số 3 được chốt trong kế hoạch đăng ký trước; mục 9.11 tính lại kết quả ở ngân sách 1 và 2 lần.
- **Thông tin ngang bằng:** Acand nhận đúng danh sách ứng viên của C; ở giao ước mở rộng, các nhánh LLM tự viết mã được thêm đúng một câu chỉ dẫn để có cùng khả năng biểu diễn như engine.
- **Cổng chấm cuối giống nhau cho mọi nhánh:** RefactoringMiner ∧ build ∧ test của benchmark. Kiểm tra *trong vòng* của các nhánh có vòng lặp chỉ gồm parse, cấu trúc và RefactoringMiner, không compile, không test.
- **Chạy lại baseline:** nhánh A được chạy lại, không dùng số đã công bố làm nhánh so sánh.
- **Loại trừ:** không loại instance nào dựa trên kết quả của một nhánh cụ thể; lỗi hạ tầng được xử lý giống nhau cho mọi nhánh.

### 8.3. Thống kê

- McNemar chính xác hai phía trên cặp, hiệu chỉnh Holm trên 8 so sánh đã đăng ký (gộp cả các so sánh chẩn đoán với B và D), khoảng tin cậy Wilson 95%. Mọi so sánh đều ghép cặp trên các instance mà cả hai nhánh có kết quả xác định, và báo cáo số cặp bất đồng (thắng / thua) chứ không chỉ tỷ lệ gộp. Các phân tích nhóm con (guava, tập kiểm chứng được, Move khác file) không được đăng ký trước và chỉ có p chưa hiệu chỉnh.
- **Khoảng tin cậy theo cụm dự án (bổ sung sau đăng ký).** Vì các instance cùng một dự án dùng chung lệnh build, bộ test và cấu trúc mã nên không độc lập, chúng tôi bổ sung bootstrap theo cụm dự án (lấy mẫu lại 18 dự án có hoàn lại, 5.000 lần, seed cố định 20261208) cho mọi so sánh ghép cặp chính, đặt cạnh p McNemar. Mã: `Code/restep_work/cluster_bootstrap.py`; bảng đầy đủ: `Code/restep_work/reports/CLUSTER_BOOTSTRAP.md` và mục 9.8. Đây là phân tích khám phá, không nằm trong kế hoạch đăng ký trước.
- **Chi phí:** chi phí API của thí nghiệm chính khoảng **$26,9** (12.607 lời gọi thật, tính từ bộ nhớ đệm lời gọi theo giá gpt-4o-mini); KB11 thêm khoảng $12, tổng khoảng $39.
- **Kiểm tra tuần tự = song song (Cổng 0):** chạy D và Z (không gọi LLM) trên 20 bài theo hai chế độ. **Không đạt:** 3/40 cặp (2 bài) khác nhau thật, cả ba do môi trường (mục 11.1).

### 8.4. Đăng ký trước và các điểm khác kế hoạch

Kế hoạch thí nghiệm (câu hỏi, giả thuyết H1–H5 và tiêu chí bác bỏ, các nhánh và điều kiện ngang bằng, metric, quy tắc loại trừ, thống kê, thứ tự các cổng) được chốt ngày 15/11/2026, **trước** khi chạy bất kỳ nhánh LLM nào ở cổng chấm chính thức, và được khóa bằng mã băm sha256 của file. Bốn điểm khác kế hoạch có ảnh hưởng đến cách đọc kết quả:

- **Prompt dựng lại.** 415/1.099 instance (37,8%) không có prompt lưu, nên prompt được dựng theo dạng đa số của các prompt đã lưu. Lỗi dựng prompt trước đó thiên lệch có lợi cho ReStep; lỗi này đã hết trong mọi kết quả của bài. Prompt dựng lại cho các loại Move vẫn thiếu dòng yêu cầu `public static`; nhánh A bị loại vì thiếu `public static` ở 3/284 bài Move dùng prompt dựng lại và 7/147 bài dùng prompt đã lưu.
- **Phân loại lỗi hạ tầng.** Thất bại thật (Spotless, compile, test, Checkstyle) được giữ trong mẫu số của mọi nhánh.
- **Prompt nhánh B cho Extract Method.** Prompt đầu tiên khiến LLM đặt method mới sai khối và làm 338/440 bản ghi trượt RefactoringMiner. Mọi số B trong bài dùng prompt đúng; với prompt đầu tiên, B đạt 54/1.099.
- **Metric AS.** AS cho Extract và Inline (mục 7) được chốt sau ngày đăng ký, áp dụng như nhau cho mọi nhánh.

Các lượt kiểm tra độ vững được lên kế hoạch trước khi có kết quả của chúng. BoN không chạy ở giao ước mở rộng trên Full, và phương sai được đo bằng pilot thay cho ba lần chạy Full (mục 11–12). Chi tiết từng thay đổi nằm ở mục 9 của `PREREGISTRATION.md`.

### 8.5. Kịch bản thí nghiệm

Bảng 8a liệt kê mười kịch bản thí nghiệm. Mỗi kịch bản có một câu hỏi, dữ liệu, các nhánh hoặc điều kiện được chạy, phép so sánh, và mục báo cáo kết quả. KB1 đến KB7 có trong kế hoạch đăng ký trước ngày 15/11/2026. KB8 được lên kế hoạch trước khi có kết quả của nó. KB9 và KB10 là phân tích khám phá, làm sau khi đã có kết quả chính (mục 8.4), nên chỉ có p chưa hiệu chỉnh. KB11 (đổi model) cũng nằm ngoài kế hoạch đăng ký trước.

Bảng 8a. Kịch bản thí nghiệm.

| Mã | Kịch bản | Câu hỏi | Dữ liệu | Nhánh, điều kiện | So sánh, metric | Kết quả |
|---|---|---|---|---|---|---|
| KB1 | Tái lập bài gốc | Chạy lại simple prompt của SWE-Refactor dưới harness của chúng tôi thì được bao nhiêu? | 1.099 bài | A: prompt gốc, `gpt-4o-mini-2024-07-18`, cổng RefactoringMiner ∧ build ∧ test | Tỷ lệ thành công của A, khoảng Wilson; số công bố chỉ để định hướng | 4.1, 4.5, 9.2 |
| KB2 | Kiểm toán oracle | Oracle chấp nhận và từ chối lời giải nào? | 1.099 bài, mỗi bài build 3 lần | Commit developer (P1); giao ước Move; lệnh build từng dự án | Tỷ lệ developer qua cổng theo loại; số bài Move giao ước không biểu diễn được; số bài có `-DskipTests` | 4.2 đến 4.4 |
| KB3 | Hoán đổi quyết định và thực thi | Lỗi nằm ở khâu chọn hay khâu viết mã? | 431 Move; 441 Extract | A, Acand, B, C, D, Z | C vs Acand, Acand vs A, B vs A, C vs D, C vs Z; McNemar, Holm | 9.1 |
| KB4 | So với baseline cùng ngân sách | ReStep có hơn các cách cứu mã của LLM không? | 1.099 bài | C, CFL, BoN, A; trần 3 lời gọi, 3 lần kiểm tra | C vs CFL, C vs BoN, C vs A | 9.2 |
| KB5 | Độ khớp với developer | Bao nhiêu thành công khớp quyết định của developer? | 1.099 bài | Mọi nhánh | AS, tỷ lệ AS trên thành công | 9.3 |
| KB6 | Nới giao ước | Khi oracle cho phép làm đúng như developer thì kết quả đổi ra sao? | 431 Move | A, Acand, B, C, D, Z, CFL ở giao ước mở rộng | Như KB3 và KB5 | 9.4 |
| KB7 | Chi phí và phương sai | Mỗi nhánh tốn bao nhiêu, kết quả có ổn định giữa các lần chạy? | 1.099 bài; pilot 200 bài × 3 lần | Mọi nhánh | Lời gọi mỗi bài, USD; chênh lệch giữa các lần chạy | 9.5, 9.7 |
| KB8 | Độ vững | Kết quả có phụ thuộc vòng kiểm tra RefactoringMiner hay lỗi định dạng? | 431 Move; 88 bài trượt vì định dạng | C, Z không có RefactoringMiner trong vòng; formatter trước build | C vs Acand, C vs Z | 9.10 |
| KB9 | Nhóm con | Kết quả có do một dự án chi phối không? | 300 bài guava; 271 bài kiểm chứng được | Mọi nhánh | Như KB4, tách theo nhóm | 9.8, 9.9 |
| KB10 | Ngân sách vòng lặp | Trần 3 lần có quyết định kết luận không? | 1.099 bài; 431 Move | C, Z, CFL ở k = 1, 2, 3; số lần chạy lại hạ tầng | Thành công theo k; C vs CFL, C vs Z ở từng k | 9.11 |
| KB11 | Đổi model | Lợi ích của engine trên Move có còn khi đổi model? | 200 bài Move | Acand, C với GPT-4o, Llama 3.3 70B | C so với Acand, theo từng model | 9.12 |

KB1 lặp lại thí nghiệm simple prompt của SWE-Refactor [1] ở những điều kiện chúng tôi giữ được giống bài gốc: cùng 1.099 instance (Zenodo v4), cùng văn bản prompt (đọc nguyên văn ở 62,2% instance), cùng model, cùng tiêu chí thành công, cùng mã ghép đầu ra và RefactoringMiner. Có bốn điểm khác: harness do chúng tôi dựng lại theo mô tả và mã chấm đã công bố (mục 4.1); model được gọi qua OpenRouter với nhiệt độ 0 và seed 7; khoảng 28% prompt được dựng lại từ template (mục 8.4); và cổng của chúng tôi chạy test ở dự án Gradle, trong khi mã chấm công bố dùng `-x test` (mục 4.5). Kết quả của KB1 (A đạt 116/1.099) là mốc so sánh cho các kịch bản KB3 đến KB10. Phần còn lại của kịch bản này là chấm lại đầu ra đã công bố dưới cùng hai cổng (P4b); phần đó chưa xong trên đủ tập nên số công bố chỉ được nhắc để định hướng, không đưa vào bảng kết quả.

---

## 9. Kết quả

### 9.1. RQ2: Quy kết lỗi bằng hoán đổi

**Bảng 1.** Tỷ lệ thành công (cổng strict) trên 429 bài Move có đủ các nhánh (427 với giao ước mở rộng).

| | A: LLM–LLM | Acand | B: Dev–LLM | **C: LLM–Engine** | D: Dev–Engine | Z: Heuristic–Engine |
|---|---|---|---|---|---|---|
| S(·), giao ước gốc | 0,046 | 0,181 | 0,044 | **0,415** | 0,063 | 0,458 |
| S(·), giao ước mở rộng | 0,170 | 0,381 | 0,316 | **0,495** | 0,500 | 0,469 |

| Đại lượng | Gốc | Mở rộng | Diễn giải |
|---|---|---|---|
| Lợi ích thông tin ứng viên, S(Acand) − S(A) | +0,135 | +0,212 | Danh sách ứng viên đã lọc chữa phần lớn lỗi bịa file đích |
| Lợi ích engine khi cùng thông tin, S(C) − S(Acand) | **+0,233** | **+0,112** | Thực thi là nút thắt ở cả hai giao ước, nhỏ hơn một nửa khi giao ước cho phép làm đúng |
| Lợi ích quyết định hoàn hảo khi LLM tự viết mã, S(B) − S(A) | −0,002 | **+0,147** | Ở giao ước gốc, biết đáp án không giúp vì đáp án không biểu diễn được |
| Lỗi thực thi thuần của LLM, 1 − S(B) | 0,956 | 0,684 | |
| Chi phí quyết định của LLM, S(D) − S(C) | −0,352 | +0,007 | Gốc: âm vì giao ước không biểu diễn được quyết định của developer. Mở rộng: LLM chọn gần bằng developer |
| Giá trị LLM so với heuristic, S(C) − S(Z) | −0,044 (p = 0,013) | +0,026 (p = 0,24) | Theo metric chính thức, LLM không hơn heuristic |

**Simple prompt thất bại ở đâu trên Move.** Trong 431 bài Move dưới giao ước gốc, A trượt ở tầng cấu trúc 278 lần: 189 lần vì chọn chính file nguồn làm đích (giao ước cấm) và 89 lần vì file đích không tồn tại (LLM bịa lớp đích). Phần còn lại: trượt build 53, trượt RefactoringMiner 47, trượt parse 33, qua 20. Như vậy phần lớn thất bại của A không phải lỗi *viết mã* mà là lỗi *grounding* và lỗi *giao ước*. Chúng tôi vì thế tách khoảng cách A → C thành hai bước: A → Acand (+13,5 điểm %, chủ yếu là grounding: LLM được đưa danh sách lớp có thật) và Acand → C (+23,3 điểm %, phép đo sạch của thực thi: cùng danh sách, khác người viết mã). Acand trượt chủ yếu ở RefactoringMiner và build, tức đúng ở những tầng phản ánh chất lượng mã.

**Với Extract Method.** Nhánh B đạt **146/441 = 33,1%**, so với A 84/440 = 19,1% (ghép cặp +79/−17, p < 1e-10). AS của B trên Extract là 79 so với 37 của A. Khác với Move, ở Extract việc *biết đoạn cần extract* giúp LLM rõ rệt.

Engine Extract cho phép hoàn tất phía không dùng LLM của thiết kế hoán đổi cho Extract (441 bài; D có 418 và Z có 427 bài xác định được, phần còn lại lỗi hạ tầng do khóa cache Gradle ở hibernate-orm và jadx):

| So sánh (Extract Method) | n cặp | Thành công | +/− | p | AS |
|---|---|---|---|---|---|
| Z (heuristic + engine) vs A | 427 | 129 so với 84 | +72 / −27 | < 1e-5 | 11 so với 37 (p = 0,0002) |
| D (quyết định developer + engine) vs A | 418 | 111 so với 80 | +58 / −27 | 0,001 | 75 so với 35 |
| D vs B (cùng quyết định, engine so với LLM viết) | 418 | 111 so với 136 | +25 / −50 | 0,005 | 75 so với 78 (p = 0,81) |
| D vs Z (developer so với heuristic, cùng engine) | 409 | 108 so với 124 | +17 / −33 | 0,033 | 73 so với 11 (p < 1e-16) |
| Z vs BoN | 425 | 128 so với 122 | +42 / −36 | 0,57 | 11 so với 48 |

Ba điểm rút ra. (a) Ở Extract, khi quyết định đã cố định, engine *không* hơn LLM tự viết mã (D thua B), ngược hẳn với Move. (b) Heuristic + engine thắng simple prompt về thành công chính thức nhưng thua xa về AS: oracle chấp nhận rất nhiều cách extract khác developer, giống như ở Move cùng file. (c) Quyết định của developer kém heuristic về thành công chính thức nhưng gấp gần 7 lần về AS. Lưu ý D chọn đoạn khả thi gần nhất với đoạn của developer (Jaccard ≥ 0,5), không phải đúng đoạn đó; đoạn của developer chỉ khả thi theo engine ở 324/441 bài.

**Trả lời RQ2.**
- Với Move: khi giữ nguyên thông tin, thay người viết mã bằng engine tăng thành công rõ rệt ở cả hai giao ước (+23,3 và +11,2 điểm %). Dưới giao ước gốc, đây là phần lớn hơn trong khoảng cách A → C; phần còn lại (+13,5 điểm %) là nhờ danh sách ứng viên. Khi giao ước cho phép biểu diễn quyết định đúng, riêng việc biết quyết định đó đã lấp gần một nửa khoảng cách A → C (S(B) − S(A) = +0,148 so với S(C) − S(A) = +0,324).
- Với Extract: quyết định là nút thắt. Biết đúng đoạn cần extract gần như nhân đôi thành công của LLM, còn engine không hơn LLM khi cùng quyết định.

Điểm đáng chú ý về phương pháp là kết luận "thực thi là nút thắt ở Move" chỉ có thể phát biểu đúng mức nhờ có *cả hai* giao ước và nhánh Acand. Nếu chỉ chạy giao ước gốc và so C với A, thiết kế hoán đổi sẽ quy toàn bộ lỗi cho thực thi.

### 9.2. RQ3: Hiệu quả của ReStep

**Bảng 2.** Kết quả trên 1.099 bài, cổng strict (build + test), AS theo định nghĩa ở mục 7.

| Phương pháp | Thành công | % | Extract | Move | Extract & Move | Inline | Move & Rename | AS |
|---|---|---|---|---|---|---|---|---|
| A: simple prompt (tái lập) | 116 | 10,6 | 84 | 20 | 3 | 9 | 0 | 45 |
| Acand (chỉ Move) | – | – | – | 76 | – | – | 2 | 9 |
| CFL (phản hồi lỗi) | 158 | 14,4 | 89 | 56 | 3 | 9 | 1 | 49 |
| BoN (≤ 3 mẫu) | 166 | 15,2 | 123 | 22 | 7 | 11 | 3 | 58 |
| Z (0-LLM, chỉ Move) | – | – | – | 197 | – | – | 0 | 5 |
| **C: ReStep** | **276** | **25,2** | 86 | **174** | 3 | 9 | 4 | 54 |
| *B: Dev–LLM (chẩn đoán)* | *175* | *15,9* | *146* | *18* | *3* | *7* | *1* | *102* |
| *D: Dev–Engine (chẩn đoán, chỉ Move)* | – | – | – | *22* | – | – | *5* | *26* |

Mẫu số sau khi loại lỗi hạ tầng: A 1.098, C 1.095, CFL 1.098, BoN 1.092, B 1.098. Move And Inline (14 bài) không qua với bất kỳ nhánh nào vì harness, giống harness gốc, không hỗ trợ định dạng đầu ra của loại này.

**Bảng 3.** So sánh ghép cặp (McNemar chính xác, Holm trên 8 so sánh đã đăng ký).

| So sánh | n | Thắng / thua | Δ (điểm %) | p (Holm) |
|---|---|---|---|---|
| C vs A | 1.095 | +169 / −9 | **+14,6** | < 1e-4 |
| C vs CFL | 1.095 | +135 / −17 | **+10,8** | < 1e-4 |
| C vs BoN | 1.090 | +178 / −67 | **+10,2** | < 1e-4 |
| C vs Acand (Move) | 429 | +116 / −16 | **+23,3** | < 1e-4 |
| Acand vs A (Move) | 430 | +70 / −12 | +13,5 | < 1e-4 |
| C vs Z (Move) | 429 | +17 / −36 | −4,4 | 0,013 |
| BoN vs A (ngoài đăng ký) | 1.092 | +79 / −29 | +4,6 | < 1e-4 |
| CFL vs A (ngoài đăng ký) | 1.098 | +44 / −2 | +3,8 | < 1e-4 |

Trên toàn tập, ReStep hơn A, CFL và BoN rõ rệt khi chỉ dùng thêm 0,04 lời gọi LLM mỗi instance. Toàn bộ lợi thế này nằm ở Move (174 so với 20–56); ở các loại khác C trả về đúng đầu ra của A (mục 6). BoN mạnh nhất ở Extract (123 so với 84–89), nhưng gần như không giúp Move (22 so với 20 của A): lấy thêm mẫu không sửa được lỗi giao ước và grounding của LLM ở Move. Mục 9.8 cho thấy lợi thế của C phụ thuộc nặng vào guava.

**Trả lời RQ3 (hiệu quả).** Dưới cùng cổng và cùng model, trên toàn bộ benchmark, ReStep gấp 2,4 lần simple prompt, 1,7 lần vòng phản hồi lỗi và 1,7 lần Best-of-N, với chi phí LLM thấp nhất. Nhưng lợi thế đó đến gần như hoàn toàn từ Move trong guava, nơi cổng không chạy test và phần lớn bài là Move cùng file (mục 9.3, 9.8). Ngoài guava, Best-of-N tốt hơn ReStep.

### 9.3. RQ4: Lách oracle và Aligned Success

**Bảng 4.** Tách theo vị trí đích của developer (giao ước gốc): thành công (AS).

| Nhánh | Không phải Move (668) | Move cùng file (317) | Move khác file (114) |
|---|---|---|---|
| A | 96 (AS 42) | 12 (AS 0) | 8 (AS 3) |
| CFL | 101 (AS 45) | 47 (AS 0) | 10 (AS 4) |
| BoN | 141 (AS 53) | 13 (AS 0) | 12 (AS 5) |
| Acand | – | 62 (AS 0) | 16 (AS 9) |
| Z | – | 153 (AS 0) | 44 (AS 5) |
| **C** | 98 (AS 42) | **152 (AS 0)** | **26 (AS 12)** |
| D | – | 0 | 27 (AS 26) |
| B | 156 (AS 84) | 0 | 19 (AS 18) |

- **142/169 bài C thắng A thuộc nhóm "Move cùng file"**, nơi AS = 0 với *mọi* phương pháp. Oracle chấp nhận việc chuyển method sang một lớp ở file khác, dù developer giữ method trong cùng file.
- **Trên Move khác file**, nơi so sánh có ý nghĩa: C hơn A **+15,9 điểm %** (+24/−6, p = 0,0014) với AS **12 so với 3**. C hơn Acand +8,8 điểm % (+14/−4, p = 0,031).
- Z qua nhiều hơn C ở Move khác file (44 so với 26, +20/−2 cho Z) nhưng AS chỉ 5 so với 12: **heuristic thắng metric chính thức, LLM thắng về độ khớp với developer.** Trên 429 cặp Move, AS của C hơn Z +8/−1 (p = 0,039, chưa hiệu chỉnh); số bài nhỏ nên đây là bằng chứng yếu.

**Bảng 5.** AS trên 1.099 bài, cổng strict.

| Phương pháp | Thành công | AS | AS / thành công |
|---|---|---|---|
| A: simple prompt (tái lập) | 116 | 45 | 38,8% |
| CFL | 158 | 49 | 31,0% |
| BoN | 166 | 58 | 34,9% |
| **C: ReStep** | **276** | 54 | **19,6%** |
| *B: Dev–LLM (chẩn đoán)* | *175* | *102* | *58,3%* |

AS của C hơn A ở 12 bài và thua ở 3 (p = 0,035, không còn ý nghĩa nếu hiệu chỉnh cùng các so sánh AS khác), không khác CFL (+12/−7, p = 0,36) và không khác BoN (+20/−24, p = 0,65). Tức là gần như toàn bộ 160 lời giải ReStep thêm được so với A là lời giải khác developer. Extract And Move có AS = 0 ở mọi nhánh trừ B (1 bài).

Đọc tay hai người. Hai thành viên nhóm chấm độc lập 47 ca trong `MANUAL_REVIEW.md` (6 tầng, mỗi tầng 10 ca, tầng nhỏ hơn thì lấy hết; 4 ca nằm ở hai tầng nên có 51 mục). Mỗi ca nhận một trong ba nhãn HỢP_LÝ, KHÔNG_HỢP_LÝ, KHÔNG_RÕ và một lớp lỗi. Hai người gán cùng nhãn ở 43/47 ca (91,5%). Đồng thuận ngẫu nhiên tính từ phân bố nhãn của hai người là 0,362, nên Cohen's κ = 0,87 (CI 95% bootstrap theo ca: 0,72–0,97). Tính theo 51 mục thì κ = 0,88; bỏ 15 ca có nhãn KHÔNG_RÕ ở ít nhất một người thì κ = 0,86 trên 32 ca. Lớp lỗi khớp ở 40/47 ca (κ = 0,80). Các số đồng thuận này tính trên lượt chấm độc lập; Bảng 5b và phân tích bên dưới dùng nhãn cuối cùng của hai người.

**Bảng 5b.** Đọc tay theo tầng (nhãn cuối cùng): số ca HỢP_LÝ của từng người và số ca cả hai cùng gán HỢP_LÝ.

| Tầng | Nội dung | Số ca đọc / tổng | HỢP_LÝ (người 1 / người 2) | Cả hai HỢP_LÝ |
|---|---|---|---|---|
| disagree_ok | C qua cổng, lớp đích khác developer (Move khác file) | 10/14 | 3 / 3 | 3 |
| agree_fail | C chọn đúng lớp của developer nhưng trượt | 10/41 | 7 / 7 | 7 |
| C_win | C qua, A trượt (Move khác file) | 10/24 | 4 / 4 | 4 |
| C_loss | A qua, C trượt | 9/9 | 7 / 7 | 7 |
| A_fail_move | A trượt ở bài Move | 10/411 | 0 / 0 | 0 |
| inline_mis | Inline qua cổng nhưng SiteMatch không khớp | 2/2 | 2 / 2 | 2 |

Lượt chấm độc lập còn 2 ca bất đồng, đều lệch giữa HỢP_LÝ và KHÔNG_RÕ: một ca disagree_ok (javaparser) và một ca A_fail_move (guava). Nhóm phân xử cả hai theo nhãn của người 2 (ca javaparser thành HỢP_LÝ, ca guava thành KHÔNG_RÕ), nên với nhãn cuối cùng hai người không còn ca nào khác nhau. Cả hai ca inline_mis (toàn bộ tầng) được hai người gán HỢP_LÝ: LLM inline ở mọi chỗ gọi, lời giải qua build, test và RefactoringMiner, chỉ khác tập chỗ gọi của developer. SiteMatch tính AS = 0 cho cả hai ca, nên ở tầng này AS của Inline bỏ sót 2/2 lời giải hợp lý.

Tầng disagree_ok là 14 lời giải C qua oracle ở Move khác file mà không khớp developer (26 thành công trừ 12 AS ở Bảng 4). Trên 10 ca được đọc, cả hai người gán KHÔNG_HỢP_LÝ cho 6 ca. Sau phân xử, cả hai người gán HỢP_LÝ cho 3/10 ca (CI Wilson 95%: 11–60%); ở lượt độc lập là 2/10 theo người 1 và 3/10 theo người 2. Trong 6 ca KHÔNG_HỢP_LÝ, lớp đích của lời giải C không liên quan đến chức năng của method. Cả hai người xếp 4 ca vào `grounding_hallucination`, ví dụ chuyển một test về `UncheckedIOException` sang `ByteOrderMarkTest`, hay chuyển một test vào file super-source GWT của mã production. Một ca là `rm_miss_or_mismatch`: lớp của developer nằm trong top-2 của C nhưng RefactoringMiner không nhận ra Move khi đích là lớp con, nên engine rơi xuống ứng viên thứ ba. Ca còn lại là `other`. Nhóm đọc thêm 4 ca còn lại của tầng (`Evidence/MANUAL_REVIEW_DISAGREE_OK_BO_SUNG.md`). Hai ca cũng nằm trong mẫu C_win và đã được cả hai người gán KHÔNG_HỢP_LÝ; hai ca javaparser chỉ người 1 chấm, cả hai đều KHÔNG_HỢP_LÝ (`grounding_hallucination`). Trên đủ 14 ca, số ca HỢP_LÝ là 3/14 (CI Wilson 95%: 8–48%). Hai ca chỉ có một người chấm nên không tính vào κ.

Nhãn HỢP_LÝ ở tầng này không phải lúc nào cũng nói về lời giải C đã nộp. Thẻ trong bản `MANUAL_REVIEW.md` đã chấm chỉ hiển thị lớp LLM chọn (trường `llm_choice`), còn engine rơi sang ứng viên khác khi lựa chọn đầu trượt kiểm tra trong vòng. `Code/restep_work/manual_review.py` nay in cả hai đích và đánh dấu ca chúng khác nhau; bản đã chấm và nhãn của hai người được giữ nguyên. Ở 2/10 ca disagree_ok, lời giải qua cổng nằm ở lớp khác lớp hiển thị trên thẻ. Một trong hai là ca guava cả hai người gán HỢP_LÝ: LLM chọn đúng `ConfigurableSimpleUndirectedGraphTest` của developer, RefactoringMiner không nhận ra Move ở đó, và lời giải qua cổng chuyển method vào `ConfigurableSimpleDirectedGraphTest`. Ở ca HỢP_LÝ chung còn lại (guava, đích của developer là `InvokableTest`), C chuyển method sang `AbstractInvocationHandlerTest`; ghi chú của người 2 dựa vào việc nhánh CFL chọn đúng lớp của developer. Ca duy nhất có ghi chú rằng lớp đích khác developer của C là hợp lý (javaparser, chuyển `getParamPos` sang `AstResolutionUtils`) là ca người 1 gán KHÔNG_RÕ ở lượt độc lập; sau phân xử ca này là HỢP_LÝ. Vì vậy 3/10 là cận trên của tỷ lệ lời giải ReStep khác developer mà vẫn hợp lý. Nhóm chưa chấm lại các ca này.

Các tầng còn lại cho biết thắng và thua đến từ đâu. Ở C_win (C qua, A trượt, Move khác file), hai người khớp cả 10 ca: 4 ca C thắng sạch, chọn đúng `InvokableTest` của developer (cả 4 thuộc cùng một commit guava); 5 ca C qua cổng với lớp đích sai về chức năng (3 `grounding_hallucination`, 2 `rm_miss_or_mismatch`); 1 ca KHÔNG_RÕ. Ở agree_fail, C chọn đúng lớp của developer mà vẫn trượt. 7/10 ca không có lỗi biên dịch, và theo ghi chú của người 2, cả 7 trượt vì RefactoringMiner không nhận ra Move khi đích là lớp con; 7 ca này thuộc cùng một commit guava nên chỉ là một nguyên nhân. 3 ca pmd còn lại trượt biên dịch. Ở C_loss, 7/9 ca có nhánh khác chọn đúng lớp và qua cổng; C thua vì nhiều lý do, trong đó 3 ca là cùng lỗi RefactoringMiner với lớp con và 1 ca là lỗi hạ tầng JVM. Ở A_fail_move, hai người chỉ gán KHÔNG_HỢP_LÝ cho 2/10 ca. Theo ghi chú của người 2, 5 ca thuộc junit5, nơi các nhánh trượt vì Spotless hoặc vì test cần môi trường (mục 9.10), và 2 ca A chọn đúng file của developer nhưng giao ước cấm đích trùng file nguồn. Mẫu 10 trên 411 ca quá nhỏ để ước lượng tỷ lệ; nó chỉ cho thấy các ca A trượt được đọc phần lớn dừng trước khi quyết định được kiểm, như phân tích ở mục 9.1.

Số liệu đầy đủ ở `Evidence/MANUAL_REVIEW_SCORE.md` (`Code/experiments/manual_review_tool.py score`). Ghi chú của người 2 nằm trong lịch sử git (commit `2d11b67`), vì bản cuối của file nhãn đã bỏ ghi chú.

**Trả lời RQ4.** Chỉ 20–39% số thành công của các nhánh dùng LLM khớp với quyết định của developer, và tỷ lệ này thấp nhất ở ReStep. Metric chính thức thưởng cho việc lách giao ước: phần lớn mức tăng của ReStep là chuyển method sang một lớp *khác* với developer, ở những bài mà giao ước không cho phép làm đúng. Đọc tay hai người (κ = 0,87 trên 47 ca) xác nhận điều này trên mẫu nhỏ: 6/10 lời giải ReStep qua oracle nhưng khác developer và 5/10 ca ReStep thắng simple prompt ở Move khác file chuyển method vào lớp không liên quan; nhiều nhất 3/10 lời giải khác developer được đánh giá hợp lý.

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
- **C so với CFL:** +97 / −21 (Δ = +17,8 điểm %), AS +104 / −23, cả hai p < 1e-4. CFL thêm thành công so với A nhưng thêm ít AS (65 so với 46).
- **B (Dev–LLM):** khi giao ước cho phép, đưa quyết định của developer cho LLM nâng thành công từ 73 lên 136 và AS từ 46 lên 128. AS của B gần bằng C (128 so với 146, +53/−71 cho B, p = 0,13), nhưng thành công thấp hơn nhiều (136 so với 212, p < 1e-4): biết đáp án giúp LLM chọn đúng, còn việc *viết mã* cho đúng vẫn là nút thắt.
- AS của C tập trung ở nhóm Move cùng file (142/146). Ở nhóm khác file, AS của C giảm từ 12 (giao ước gốc) xuống 4 dù số thành công giữ nguyên 26: khi được phép, LLM chuyển sang chọn kiểu lồng hoặc kiểu cùng file ngay cả ở những bài developer chuyển sang file khác.

### 9.5. RQ3: Chi phí

| Nhánh | Lời gọi LLM / instance | Thành công | Lời gọi / thành công |
|---|---|---|---|
| A | 1,00 | 116 | 9,5 |
| CFL | 1,96 | 158 | 13,7 |
| BoN | 1,99 | 166 | 13,1 |
| **C** | **1,04** | **276** | **4,1** |
| Z, D | 0 | – | 0 |

Thí nghiệm chính tốn khoảng **$26,9** API (chưa gồm khoảng $12 của KB11): 8 nhánh × 1.099 bài ở giao ước gốc (gồm BoN), 7 nhánh × 431 bài ở giao ước mở rộng, các lượt chẩn đoán, pilot 200 bài × 3 lần × 2 giao ước, và các lượt kiểm tra độ vững. Chi phí chính là thời gian build + test (3–25 phút mỗi lần chấm, tùy dự án).

**Trả lời RQ3 (chi phí).** Tính theo lời gọi LLM trên mỗi lời giải thành công, ReStep rẻ nhất trong các nhánh dùng LLM (4,1 so với 9,5–13,7). Hai baseline "cứu" mã do LLM viết tốn gần gấp đôi số lời gọi của A nhưng chỉ thêm 42–50 lời giải. Ngoài guava, thứ tự đổi lại: BoN đạt 140/792 với 1,99 lời gọi mỗi bài, C đạt 106/795 với khoảng 1 lời gọi (mục 9.8), tức C vẫn rẻ hơn tính theo lời gọi trên mỗi lời giải (khoảng 7,8 so với 11), nhưng BoN giải được nhiều hơn.

### 9.6. Đối chiếu với giả thuyết đã đăng ký và mục tiêu đề xuất

**Bảng 7.** Giả thuyết H1–H5 (`PREREGISTRATION.md`, mục 1), Full 1.099, metric official.

| Mã | Phép so sánh | Kết quả | Kết luận |
|---|---|---|---|
| H1 | C vs Acand (Move) | Gốc: +23,3 điểm %; mở rộng: +11,2 điểm %; cả hai p < 1e-4. Không RefactoringMiner trong vòng: +22,1 và +9,3 (mục 9.10). Ngoài guava: +5,2 (p = 0,035). Pilot: 3/3 lần ở gốc, 0/3 ở mở rộng | Ủng hộ, kể cả khi bỏ vòng kiểm tra. Hiệu ứng nhỏ hơn nhiều ngoài guava và ở giao ước mở rộng |
| H2 | Acand − A so với C − Acand (Move) | Gốc: +13,5 < +23,3. Mở rộng: +21,2 > +11,2 | Ủng hộ ở giao ước gốc, **đảo chiều** ở giao ước mở rộng: khi được phép chọn kiểu cùng file, danh sách ứng viên giúp LLM nhiều hơn engine |
| H3 | B − A so với C − Acand | Move: −0,2 < +23,3. Extract: B − A = +14,1 (p < 1e-10), và D < B | Không bác bỏ ở Move; **bác bỏ ở Extract**: quyết định đúng giúp rõ rệt, engine không giúp |
| H4 | C vs CFL, C vs BoN | Toàn tập: +10,8 và +10,2, cả hai p < 1e-4. Ngoài guava: C hơn CFL +1,4 (p = 0,035), **thua BoN −4,2 (p = 0,0007)** | Ủng hộ trên toàn tập, nhưng không đứng khi bỏ guava |
| H5 | C vs Z, official và AS (Move) | Official gốc: −4,4 (p = 0,013). AS gốc: +8/−1 (p = 0,039). AS mở rộng: +117/−13 (p < 1e-20) | Không bác bỏ theo tiêu chí đã chốt; giá trị của LLM chỉ thấy ở AS |

**Bảng 8.** Mục tiêu đặt ra trong đề xuất (trước khi kiểm toán oracle).

| Mục tiêu | Kết quả | Đạt? |
|---|---|---|
| ReStep + GPT-4o-mini ≥ 620/1.099 | 276 | **Không** |
| ReStep riêng Move ≥ 218/410 | 174 | **Không** |
| Z (0 LLM) trên Move ≥ 109/410 | 197 | Đạt về số, nhưng 153 bài thuộc nhóm Move cùng file (AS = 0) |

Các mục tiêu này được đặt trước khi kiểm toán oracle, dựa trên số công bố của benchmark. Dưới cổng strict, chính simple prompt chỉ đạt 116 và lời giải của developer chỉ qua 49,2% số bài (mục 4.3), nên so sánh có ý nghĩa là so sánh ghép cặp dưới cùng cổng (Bảng 3). Chúng tôi giữ nguyên bảng này vì nó minh họa chính luận điểm của bài: mục tiêu đặt theo số công bố trở nên không còn ý nghĩa khi cổng chấm thay đổi.

### 9.7. Phương sai qua các lần chạy (pilot 200 × 3)

Pilot gồm 200 bài phân tầng theo loại (giao ước gốc, 8 nhánh) và 85 bài Move (giao ước mở rộng). Mỗi nhánh dùng LLM chạy 3 lần (rep 0–2). D và Z không dùng LLM nên giống hệt nhau qua các lần chạy. Số AS trong bảng này dùng định nghĩa AS đầu tiên, so với thân method mới (chỉ ảnh hưởng tới Move ở cột cuối, nơi định nghĩa không đổi).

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

Số pilot thấp hơn Full vì pilot phân tầng đều theo loại, gồm nhiều bài Extract And Move và Move And Inline, là hai loại hầu như không nhánh nào qua. Pilot dùng prompt B cũ cho Extract.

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
- Pilot không ước lượng được phương sai của phân tích guava / không guava (mục 9.8), vì tầng guava trong pilot nhỏ.

### 9.8. Guava: phần lớn lợi thế của ReStep nằm ở dự án không chạy test

**Bảng 11.** Giao ước gốc, tách guava (300 bài, `-DskipTests`) và phần còn lại (799 bài).

| | A | C (ReStep) | CFL | BoN |
|---|---|---|---|---|
| guava (300) | 25 | **170** | 63 | 26 |
| Không guava (799) | 91 | 106 | 95 | **140** |
| Toàn bộ | 116 | 276 | 158 | 166 |

| So sánh ghép cặp | guava | Không guava |
|---|---|---|
| C vs A | +151 / −6 (Δ +48,3, p < 1e-30) | +18 / −3 (Δ **+1,9**, p = 0,0015) |
| C vs CFL | +118 / −11 (Δ +35,7) | +17 / −6 (Δ +1,4, p = 0,035) |
| C vs BoN | +149 / −5 (Δ +48,0) | **+29 / −62 (Δ −4,2, p = 0,0007)** |
| BoN vs A | +12 / −11 (Δ +0,3, p = 1) | +67 / −18 (Δ +6,2, p < 1e-7) |

151/169 bài C thắng A là guava, và 142/169 là Move cùng file (220/317 bài Move cùng file thuộc guava). Ngoài guava, phần Move còn rất nhỏ (176 bài) và mọi nhánh đều thấp: A 3, Acand 8, C 17, Z 14, BoN 10. Engine vẫn giúp khi cùng thông tin (C vs Acand +12/−3, p = 0,035), nhưng ở mức vài bài. Phần không guava chủ yếu là Extract, nơi C trả về đúng đầu ra của A và BoN có lợi thế thật (+60/−18 so với C trên các loại không phải Move, p < 1e-5).

**Đọc kết quả.** Bài học "engine gỡ nút thắt thực thi ở Move" đứng được khi đo bằng C − Acand, nhưng chủ yếu được đo trên guava, nơi cổng chỉ là compile. Mệnh đề "ReStep là phương pháp tốt nhất trên SWE-Refactor" thì không đứng: nó đúng trên toàn tập vì cấu trúc của benchmark, và sai ngoài guava.

**Khoảng tin cậy theo cụm dự án.** Vì guava một mình chi phối phần Move (mục 4.4), chúng tôi lấy mẫu lại chính các dự án (bootstrap cụm, 18 dự án, 5.000 lần, seed 20261208; `Code/restep_work/cluster_bootstrap.py`) và tính khoảng 95% cho hiệu tỷ lệ thành công, đặt cạnh p McNemar (coi instance độc lập). Khoảng chứa 0 nghĩa là kết luận không còn đứng khi tính tương quan theo dự án.

**Bảng 11b.** Khoảng tin cậy 95% theo cụm dự án cho các so sánh chính (official).

| So sánh | Δ (điểm %) | p McNemar | CI 95% theo cụm | Số dự án: tăng / giảm | Còn đứng? |
|---|---|---|---|---|---|
| C − A, toàn tập | +14,6 | 2e-39 | [+0,9; +30,9] | 6 / 0 (trên 18) | Có |
| C − CFL, toàn tập | +10,8 | 6e-24 | [+0,6; +22,8] | 5 / 0 | Có |
| C − BoN, toàn tập | +10,2 | 9e-13 | [−7,2; +27,7] | 2 / 7 | **Không** |
| C − A, bỏ guava | +1,9 | 0,0015 | [+0,5; +3,6] | 5 / 0 (trên 17) | Có |
| C − CFL, bỏ guava | +1,4 | 0,035 | [+0,3; +2,8] | 4 / 0 | Có |
| BoN − C, bỏ guava | +4,2 | 0,0007 | [+1,0; +8,8] | 7 / 1 | Có |
| C − Acand, Move (Δexec, gốc) | +23,3 | 7e-20 | [+1,6; +33,2] | 5 / 0 (trên 11) | Có |
| Acand − A, Move | +13,5 | 4e-11 | [0,0; +19,3] | 3 / 0 | **Không** |
| C − Z, Move (gốc) | −4,4 | 0,013 | [−7,5; +5,9] | 2 / 2 | **Không** |
| B − A, Extract | +14,1 | 1e-10 | [+6,3; +22,2] | 12 / 0 (trên 18) | Có |
| C − Acand, Move (mở rộng) | +11,2 | 2e-6 | [+1,3; +15,6] | 4 / 0 (trên 11) | Có |
| C − Z, Move (mở rộng) | +2,6 | 0,24 | [−1,4; +4,0] | 2 / 1 | **Không** |

Hướng của mọi so sánh không đổi, nhưng ba kết luận mất ý nghĩa khi tính theo cụm: (1) "ReStep hơn Best-of-N trên toàn tập" — lợi thế đó đến gần như hoàn toàn từ guava; (2) lợi ích của riêng *danh sách ứng viên* (Acand − A) trên Move; (3) LLM so với heuristic trên Move ở cả hai giao ước (C − Z, vốn đã p ≥ 0,013). Các kết luận cốt lõi của bài — kiểm toán oracle, C − Acand (engine giúp khi cùng thông tin), B − A ở Extract (quyết định là nút thắt), và BoN hơn ReStep ngoài guava — đứng vững theo cả hai cách tính.

**Ảnh hưởng của từng commit (thăm dò, thêm 20/12/2026).** 300 bài guava chỉ đến từ 23 commit, và năm commit lớn nhất chiếm 80,8% của 255 bài Move trong guava. Chúng tôi lấy mẫu lại theo commit (5.000 lần, seed 20261220) và bỏ các commit góp nhiều nhất cho chiều đang thắng (`Code/restep_work/commit_analysis.py`, bảng đầy đủ ở `Code/restep_work/reports/COMMIT_ANALYSIS.md`).

| So sánh | Δ đủ bài | CI 95% cụm commit | Bỏ 1 commit | Bỏ 3 | Bỏ 5 |
|---|---|---|---|---|---|
| C − A, toàn tập | +14,6 | [+4,8; +25,3] | +9,5 | +6,2 | +3,7 |
| C − BoN, toàn tập | +10,2 | **[−0,6; +21,8]** | +4,7 | +1,3 | −1,9 |
| C − CFL, bỏ guava | +1,4 | **[−0,1; +3,3]** | +0,8 | +0,3 | 0,0 |
| C − Acand, Move, giao ước gốc | +23,3 | [+4,3; +43,6] | +12,4 | +5,8 | +2,2 |
| C − Acand, Move, giao ước mở rộng | +11,2 | [+1,7; +20,9] | +7,3 | +2,0 | +0,4 |
| B − A, Extract | +14,1 | [+9,0; +19,6] | +13,1 | +11,8 | +11,0 |

Lợi ích của engine trên Move giữ chiều dương, nhưng độ lớn phụ thuộc vào ít commit. Kết luận về Extract vững nhất. C hơn CFL ngoài guava không đứng vững theo cụm commit.

### 9.9. Tập kiểm chứng được

**Bảng 12.** Giao ước gốc, giới hạn trên các bài mà lời giải developer qua cổng (535 bài) và trên các bài đó trừ guava (271 bài, "tập kiểm chứng được").

| | A | B (chẩn đoán) | C | CFL | BoN |
|---|---|---|---|---|---|
| Developer qua cổng (535) | 102 | 150 | **248** | 143 | 143 |
| Tập kiểm chứng được (271) | 82 | 141 | 89 | 87 | **121** |

Trên 535 bài developer qua cổng, ReStep vẫn hơn mọi baseline (C vs A +151/−5, C vs BoN +160/−54, cả hai p < 1e-12), vì phần lớn bài Move cùng file của guava nằm trong tập này. Trên tập kiểm chứng được, C không khác A (+9/−2, p = 0,065) hay CFL (+8/−6, p = 0,79), và **BoN hơn C** (+51/−20, p = 0,0003). Chúng tôi đề xuất tập 271 bài này (danh sách id trong `Code/restep_work/p1_full3/results.jsonl`, trường `dev_official`, trừ guava) như tập đánh giá chính cho các nghiên cứu sau, kèm lưu ý rằng nó gần như không còn Move.

### 9.10. Độ vững: vòng kiểm tra và định dạng

**ReStep không có RefactoringMiner trong vòng.** C và Z được kiểm tra bằng RefactoringMiner trong vòng thử, còn A và Acand thì không. Để đo ảnh hưởng của khác biệt này, chúng tôi chạy C và Z trên 431 bài Move với kiểm tra trong vòng chỉ tới tầng cấu trúc và chỉ 1 lần thử (engine vẫn bỏ qua ứng viên trượt precondition).

| | Gốc: C | Gốc: Z | Mở rộng: C | Mở rộng: Z |
|---|---|---|---|---|
| Có RefactoringMiner trong vòng | 178 | 197 | 212 | 201 |
| **Không**, 1 lần thử | 173 | 176 | 204 | 180 |
| C không vòng vs A | +162 / −9 (Δ +35,7, p < 1e-30) | | +147 / −16 (Δ +30,7, p < 1e-26) | |
| C không vòng vs Acand | +113 / −18 (Δ +22,1, p < 1e-17) | | +70 / −30 (Δ +9,3, p < 1e-4) | |
| C không vòng vs Z không vòng | +14 / −17 (p = 0,72) | | **+37 / −13 (Δ +5,6, p = 0,0009)** | |
| AS, C không vòng vs Z không vòng | 12 so với 5 | | **141 so với 42** (p < 1e-20) | |

Bỏ vòng kiểm tra chỉ làm C mất 5 bài (gốc) và 8 bài (mở rộng), và không bài nào C thắng thêm. Lợi ích engine so với Acand gần như không đổi. Vòng kiểm tra giúp heuristic Z nhiều hơn giúp C (Z mất 21 bài), nên khi cả hai không có vòng, ở giao ước mở rộng C hơn Z cả về thành công chính thức. Phản biện "C có oracle trong vòng" vì vậy không giải thích được kết quả H1.

**Chuẩn hóa định dạng trước build.** 88 bài (73 junit5) từng trượt build vì định dạng (Spotless). Chạy formatter trước build cho **mọi** nhánh nâng mỗi nhánh dùng LLM lên khoảng 5 bài (A 0 → 5, C 0 → 5, CFL 0 → 5, BoN 5 → 5; B 4 → 6) và không đổi D, Z (0). Hiệu ứng như nhau giữa các nhánh, nên không đổi kết luận nào; lỗi định dạng không phải là nguồn thiên lệch giữa các nhánh, và phần lớn bài junit5 vẫn trượt vì lý do khác.

**Chấm lại lỗi hạ tầng.** Quét log build tìm thấy 58 bản ghi "build thất bại" ở `full_original` và 11 ở `full_extended` có log khớp mẫu lỗi hạ tầng. Lượt chấm lại không đổi số thành công của nhánh nào. Khi đối chiếu mã, chúng tôi thấy lượt chấm lại dùng lại bộ nhớ đệm build (thất bại không phải hạ tầng được lưu đệm), nên phần lớn các bản ghi này *không* được build lại thật. Số liệu chính vì thế giữ nguyên như lượt chạy gốc; mục 11.1 ghi đây là một nguồn nhiễu còn lại.

### 9.11. Ngân sách vòng lặp: 1, 2 hay 3 lần

Trần 3 lời gọi LLM và 3 lần kiểm tra trong vòng (mục 8.2) được chốt trong kế hoạch đăng ký trước và không chỉnh theo kết quả. Mục này (kịch bản KB10) kiểm tra kết luận có phụ thuộc vào con số 3 hay không, bằng cách tính kết quả ở ngân sách k = 1 và k = 2.

Cách tính. Mọi vòng lặp dừng ở lần đầu tiên qua kiểm tra trong vòng (tới tầng RefactoringMiner). Vì vậy kết quả ở k nhỏ hơn suy ra được từ log của lượt chạy k = 3, không cần gọi lại API hay build lại (`Code/restep_work/budget_ablation.py`):

- Z: bài qua ở lần kiểm tra thứ j có kết quả như ở k = 3 nếu j ≤ k. Nếu j > k, Z không có lời giải và bài tính là trượt.
- CFL: bài dùng r vòng có kết quả như ở k = 3 nếu r ≤ k. Nếu r > k, đầu ra cuối là của vòng thứ k, vốn đã trượt tầng RefactoringMiner; tầng này thuộc cổng chính thức nên bài tính là trượt.
- C: khi engine qua ở lần j ≤ k, kết quả không đổi. Khi j > k, C rơi về đường dự phòng (LLM tự viết mã), và lượt chạy không có đầu ra đó; chúng tôi báo cáo cận dưới (dự phòng trượt) và cận trên (dự phòng qua). Bài đã đi đường dự phòng hoặc không có engine cũng có kết quả không đổi, vì prompt, ứng viên đầu bảng và nhiệt độ 0 không đổi.

Số của Z và CFL vì thế là chính xác, còn số của C là một khoảng. Kiểm tra hợp lý: CFL ở k = 1 gửi đúng prompt của A với nhiệt độ 0 và đạt 116/1.098, bằng A.

Bảng 9.11a. Số bài thành công chính thức theo ngân sách k, giao ước gốc.

| Nhánh | Tập | n | k = 1 | k = 2 | k = 3 |
|---|---|---|---|---|---|
| C | 431 Move | 429 | 176 đến 184 | 176 đến 180 | 178 |
| Z | 431 Move | 430 | 176 | 176 | 197 |
| CFL | 431 Move | 431 | 20 | 52 | 57 |
| C | 1.099 bài | 1.095 | 274 đến 282 | 274 đến 278 | 276 |
| CFL | 1.099 bài | 1.098 | 116 | 151 | 158 |

Bảng 9.11b. So sánh ghép cặp ở từng k (thắng / thua của C). Bài mà kết quả của C không xác định ở k đó bị loại khỏi cặp. Z ở giao ước mở rộng lấy từ lượt `gate1_DZ_extended` (418 bài dùng được), nên số cặp khác mục 9.4.

| k | C vs CFL, 1.099 bài | C vs Z, Move, giao ước gốc | C vs Z, Move, giao ước mở rộng |
|---|---|---|---|
| 1 | +166 / −8 (n = 1.087, p < 1e-4) | +17 / −17 (n = 421, p = 1,0) | +42 / −12 (n = 408, p = 0,0001) |
| 2 | +138 / −14 (n = 1.091, p < 1e-4) | +17 / −17 (n = 425, p = 1,0) | +42 / −12 (n = 413, p = 0,0001) |
| 3 | +135 / −17 (n = 1.095, p < 1e-4) | +17 / −36 (n = 429, p = 0,013) | +42 / −31 (n = 417, p = 0,24) |

Có bốn kết quả.

C gần như không dùng tới lần thử thứ hai. Trong 167 bài C đạt qua đường engine ở giao ước gốc, 165 bài qua ngay lần kiểm tra đầu, 2 bài qua ở lần thứ ba. Giảm k từ 3 xuống 1 làm số thành công của C đổi trong khoảng từ −2 đến +6 bài. Ở giao ước mở rộng, 198/200 bài qua ở lần đầu, và k = 1 cho 210 đến 219 so với 212 ở k = 3. Kết quả này khớp với mục 9.10, nơi bỏ RefactoringMiner khỏi vòng lặp chỉ làm C mất 5 đến 8 bài.

CFL được lợi nhiều nhất ở vòng thứ hai: trên 1.099 bài, từ 116 lên 151 (+35), vòng thứ ba thêm 7. Ở Move là 20, 52 rồi 57. Phần tăng thêm giảm dần sau vòng hai, giống nhận xét của Olausson và cộng sự về vòng sửa ở ngân sách nhỏ [32]. Với k = 1, CFL trùng với A, nên k = 3 là mức không làm thiệt baseline vòng sửa trong phạm vi chúng tôi đo.

Lợi thế của C so với CFL giảm khi k tăng (chênh ròng +158 ở k = 1, +124 ở k = 2, +118 ở k = 3) nhưng có ý nghĩa ở cả ba mức. Kết luận về H4 với CFL không phụ thuộc vào con số 3.

Kết luận về H5 phụ thuộc vào ngân sách. Heuristic Z được lợi từ vòng lặp: 21 bài qua ở lần kiểm tra thứ ba (giao ước gốc 176 lên 197, mở rộng 180 lên 201). Ở k = 1 và k = 2, C và Z hòa ở giao ước gốc (+17 / −17), còn ở giao ước mở rộng C hơn Z (+42 / −12, p = 0,0001). Chỉ ở k = 3, Z hơn C ở giao ước gốc (p = 0,013) và hai bên hòa ở giao ước mở rộng (p = 0,24). Vậy kết quả "heuristic thắng hoặc hòa LLM theo metric chính thức" ở mục 9.1 và 9.4 đến từ việc heuristic được thử thêm ứng viên. Aligned Success không đổi theo k: ở giao ước mở rộng, C có 146 và Z có 42 ở cả k = 1 lẫn k = 3.

Bảng chưa có BoN. Log của lượt BoN trên Full nằm trên máy chạy và không có trong bản sao dữ liệu dùng cho mục này; `budget_ablation.py` tính BoN theo cùng quy tắc với CFL khi có log đó (mẫu đầu tiên trượt thì BoN giữ mẫu đầu, vốn đã trượt tầng RefactoringMiner).

Giới hạn của phân tích: đây là phân tích hậu kiểm, không đăng ký trước; nó giả định RefactoringMiner cho cùng kết quả ở lần kiểm tra trong vòng và ở lần chấm cuối; và nó không đo ngân sách lớn hơn 3, như vòng sửa tới 20 lượt của MANTRA và RefAgent [2, 34] (mục 12).

Số lần chạy lại khi gặp lỗi hạ tầng. Trần 3 lần chạy lại (mục 4.1) cũng được kiểm trên log `full_original`, gồm 7.693 cặp bài × nhánh và mọi bản ghi chạy lại.

| Lần chạy cho kết quả hợp lệ đầu tiên | Số cặp |
|---|---|
| 1 | 7.289 |
| 2 | 271 |
| 3 | 106 |
| 4 (từ các lượt chạy lại sau đó) | 17 |
| Vẫn lỗi hạ tầng sau 3 lần | 10 |

Trong 404 cặp lỗi hạ tầng ở lần đầu, 377 cặp (93%) có kết quả hợp lệ trong 3 lần. Lần thứ tư thêm 17 cặp, tức 0,2% tổng số cặp. Trần 3 lần giữ được gần hết phần cứu được, và số cặp bị loại dưới 1% mỗi nhánh.

### 9.12. KB11: mở rộng sang model khác

Kết quả chính dùng gpt-4o-mini, đúng model của SWE-Refactor và MANTRA [1, 2]. KB11 (ngoài đăng ký trước) hỏi lợi ích của engine trên Move có còn khi đổi model hay không. Nhóm chạy nhánh Acand và C với hai model trong pipeline: **GPT-4o** (`openai/gpt-4o` qua OpenRouter) và **Llama 3.3 70B** (qua OpenRouter, CoreWeave phục vụ, fp16), cùng temperature 0, seed 7 và tối đa 4.096 token đầu ra giống gpt-4o-mini. Ngoài ra, nhóm báo cáo thêm một lượt **thăm dò** với **Claude Sonnet 5.5** (`kb11_sonnet55`): câu trả lời tạo ngoài pipeline, không lưu tham số sinh (temperature/seed), chấm trên cùng harness bằng `score_external.py`.

Mẫu gồm 200 trong 431 bài Move, giao ước gốc, mỗi model một lượt. Hai bài bị loại vì gpt-4o-mini không có kết quả hợp lệ ở ít nhất một nhánh. Còn 198 bài từ 46 commit và 10 dự án, trong đó 108 bài là guava. Nhánh A và các loại refactoring khác chưa được chạy với model mới.

**Bảng 13.** Số bài đạt (official, giao ước gốc) theo model trên 198 bài Move. Sonnet 5.5 là kết quả thăm dò. Nguồn: `Code/restep_work/kb11_table.py`.

| Model | Acand (A+) | C: ReStep | C thắng / thua Acand | C − Acand (điểm %) | CI 95% cụm commit | CI 95% cụm dự án | McNemar p |
|---|---|---|---|---|---|---|---|
| gpt-4o-mini | 36 (18,2%) | 74 (37,4%) | +48 / −10 | +19,2 | [+0,9; +37,3] | [+0,0; +28,7] | < 0,0001 |
| GPT-4o | 25 (12,6%) | 81 (40,9%) | +58 / −2 | +28,3 | [+17,0; +38,6] | [+5,1; +41,2] | < 0,0001 |
| Llama 3.3 70B | 5 (2,5%) | 81 (40,9%) | +77 / −1 | +38,4 | [+21,2; +54,7] | [+6,8; +55,2] | < 0,0001 |
| Sonnet 5.5 (thăm dò) | 77 (38,9%) | 82 (41,4%) | +26 / −21 | +2,5 | [−5,1; +11,8] | [−0,9; +19,3] | 0,56 |

**Nhánh C.** Bốn model đạt từ 74 đến 82 bài (37,4% đến 41,4%). Không cặp model nào khác nhau có ý nghĩa thống kê ở nhánh này (McNemar p từ 0,08 trở lên, chưa hiệu chỉnh). Trên 113 bài mà lời giải developer đạt, Sonnet 5.5 đạt 73 (64,6%) ở Acand và 72 (63,7%) ở C (−0,9, p = 1,00); trên 108 bài guava là 68 so với 66 (−1,9, p = 0,87); trên 90 bài ngoài guava là 9 so với 16 (+7,8, p = 0,04).

**Lỗi đọc đầu ra (khiếm khuyết thứ tư của oracle).** Bộ đọc gốc của SWE-Refactor (`llm_refactoring.py`, dòng 456–467 và 534–563) tách theo `#{26}` và lấy ba khối cuối; khi LLM viết thêm lời giải thích phía sau có chứa ≥ 2 từ khóa Java và ký tự cú pháp, khối giải thích bị giữ lại khiến câu trả lời đúng bị báo “invalid target path”. Kiểm tra trực tiếp trên 200 câu Acand đã lưu cho thấy lỗi nằm ngay trong mã gốc (mã gốc loại 147/200 câu Llama và 67/200 câu GPT-4o, nhiều hơn `harness.py` với 140/200 và 53/200). Hiện tượng tương ứng với thiên lệch định dạng và bộ chấm chưa kiểm toán [62, 63]. Trong 198 bài hợp lệ, bộ đọc chỉ đọc được **59/198** câu Acand của Llama (139 câu không đọc được), **146/198** câu GPT-4o (52), **183/198** câu gpt-4o-mini (15) và **177/198** câu Sonnet 5.5 (21). Có **64/77** bài C thắng Acand với Llama nằm ở câu không đọc được (GPT-4o: 16/58; gpt-4o-mini: 4/48; Sonnet 5.5: 4/26).

**Chỉ các bài mà bộ đọc đọc được câu trả lời A+** (mỗi model có tập bài riêng, không so trực tiếp giữa các model):

| Model (số bài) | Acand (A+) | C: ReStep | C thắng / thua Acand | C − Acand (điểm %) | CI 95% cụm commit | CI 95% cụm dự án | McNemar p |
|---|---|---|---|---|---|---|---|
| gpt-4o-mini (183) | 36 (19,7%) | 70 (38,3%) | +44 / −10 | +18,6 | [+0,0; +37,9] | [−1,4; +28,5] | < 0,0001 |
| GPT-4o (146) | 25 (17,1%) | 65 (44,5%) | +42 / −2 | +27,4 | [+14,3; +37,1] | [+0,0; +36,4] | < 0,0001 |
| Llama 3.3 70B (59) | 5 (8,5%) | 17 (28,8%) | +13 / −1 | +20,3 | [+8,5; +38,0] | [+4,2; +61,3] | 0,0018 |
| Sonnet 5.5, thăm dò (177) | 77 (43,5%) | 78 (44,1%) | +22 / −21 | +0,6 | [−7,3; +9,3] | [−1,5; +11,1] | 1,00 |

**C so với Acand.** Trên tập câu đọc được, C hơn Acand ở GPT-4o (+27,4 điểm %, p < 0,0001), gpt-4o-mini (+18,6, p < 0,0001) và mẫu nhỏ 59 câu của Llama (+20,3, p = 0,0018), nhưng với lượt thăm dò Sonnet 5.5 chênh lệch gần bằng 0 (+2,5 điểm % trên 198 bài, p = 0,56; +0,6 trên 177 câu đọc được, p = 1,00). Vì vậy chưa thể khái quát lợi ích của engine cho các model mạnh hơn.

**Khớp với developer.** Số bài đạt có lớp đích trùng với developer là 6 đến 8 ở nhánh C (gpt-4o-mini 6, GPT-4o 8, Llama 8, Sonnet 5.5 8) và 1 đến 6 ở nhánh Acand (6, 1, 1, 5). KB11 đo khả năng tạo ra phép Move qua cổng, chưa cho thấy model mạnh hơn chọn lớp đích tốt hơn dưới giao ước gốc.

**Giới hạn.** (1) Guava chiếm 108/198 bài và 63 đến 66 bài đạt của C ở mỗi model. (2) Mỗi model chạy một lượt, nên chưa có phương sai. (3) Lượt Sonnet 5.5 tạo ngoài pipeline không lưu tham số sinh nên chỉ có giá trị thăm dò. (4) Các lượt được chấm trên máy khác nhau. Bảy lượt C trượt của gpt-4o-mini bị nghi do môi trường đã được chấm lại và sáu lượt chuyển thành đạt. Khi đó C của gpt-4o-mini là 80 bài và mức hơn là 22,2 điểm % (cụm dự án [+3,2; +32,1]). Bảng giữ bản ghi gốc để cùng dữ liệu với các bảng khác, và vì chỉ chấm lại lượt trượt thì điểm chỉ có thể tăng.

---

## 10. Thảo luận

### 10.1. Metric chính thức phản ánh mức độ khớp giao ước nhưng chưa trực tiếp đo sự đồng thuận với quyết định của developer

Với Move dưới giao ước gốc, khoảng cách lớn giữa simple prompt và ReStep có ba nguồn. Một phần là grounding (LLM bịa lớp đích; danh sách ứng viên chữa được, +13,5 điểm %). Một phần là thực thi (cùng danh sách, engine hơn LLM tự viết mã, +23,3 điểm %, và vẫn +22,1 khi bỏ vòng kiểm tra). Phần còn lại là giao ước: LLM thường muốn làm đúng như developer (chọn đích cùng file ở 173/317 bài), bị từ chối, còn engine thì được thiết kế để luôn chọn một file khác. Khi giao ước cho phép biểu diễn quyết định của developer, quyết định đúng mới bắt đầu có giá trị (B − A = +14,7 điểm %), và lợi ích engine khi cùng thông tin giảm còn +11,2.

Kết quả này có hai hệ quả cho người xây công cụ. Với các refactoring có cơ chế được định nghĩa rõ như Move Method, phần *cơ khí* nên giao cho engine, và LLM nên được dùng ở chỗ nó thật sự có lợi thế, tức chọn lớp đích đúng ý developer (C hơn Z về AS: 146 so với 42 ở giao ước mở rộng). Với Extract Method thì ngược lại: engine của chúng tôi không thực thi tốt hơn LLM khi đã biết đoạn cần tách, còn biết đúng đoạn thì gần như nhân đôi thành công. Một kiến trúc "LLM quyết định, engine thực thi" chỉ có lợi khi engine bao phủ được không gian lời giải của developer, và ở Extract, engine của chúng tôi chỉ bao phủ 324/441 đoạn của developer.

### 10.2. Giao ước đầu ra và lệnh build là một phần của oracle

RQ1a xác định kết quả tái lập và giới hạn so sánh với nghiên cứu gốc; RQ1b xem xét ý nghĩa của nhãn "thành công" dưới cổng đánh giá. Các nhận định dưới đây dựa trên kiểm toán giao ước, commit developer và lệnh build ở RQ1b; chênh lệch giữa số tái lập và số công bố ở RQ1a chưa đủ để kết luận về tính hợp lệ của oracle.

Trong 431 bài Move được phân tích, 317 bài (74%) có quyết định của developer không biểu diễn được dưới giao ước static-delegate khác file; một lời giải vẫn có thể được chấm "thành công" nếu đáp ứng cổng chính thức với một đích khác. Thêm vào đó, lệnh build được lưu cho guava (27% benchmark) chứa `-DskipTests`, và đây cũng là nơi tập trung phần lớn lợi thế của ReStep so với simple prompt. Những đặc điểm này có thể ảnh hưởng đáng kể đến kết quả toàn tập: ngoài guava, thứ hạng giữa ReStep và Best-of-N đảo ngược.

Rộng hơn, một benchmark yêu cầu LLM trả lời theo định dạng cố định để harness ghép vào repository cũng xác định một *không gian lời giải được phép*. Nếu không gian đó không chứa lời giải của developer, tỷ lệ thành công theo giao ước có thể không phản ánh đầy đủ mức độ trùng khớp với quyết định của developer. Tương tự, lệnh build lưu kèm mỗi instance cần được kiểm tra xem có thật sự chạy test không. Bằng chứng rằng định dạng đầu ra ảnh hưởng mạnh tới kết quả đã có ở mức suy luận [23] và mức chỉnh sửa mã [28]; bài này bổ sung mức *tính biểu diễn được của đáp án* và mức *phạm vi thật của cổng test*.

### 10.3. Khuyến nghị cho benchmark

- (i) chạy lời giải developer qua cổng, kiểm tra nguyên nhân lỗi môi trường và cân nhắc loại các bài vẫn không qua;
- (ii) dùng giao ước biểu diễn được mọi quyết định của developer;
- (iii) chạy test cho mọi dự án, hoặc báo cáo riêng các bài chỉ compile;
- (iv) báo cáo Aligned Success cạnh success chính thức, và báo cáo theo dự án.

Khuyến nghị (i) tương tự việc chạy lại bản vá chuẩn trong các benchmark sửa lỗi kiểu SWE-bench để phát hiện bài không tất định [21]; việc kiểm tra này cũng hữu ích cho benchmark refactoring. Khuyến nghị (ii) có thể thực hiện bằng giao ước mở rộng như của chúng tôi, hoặc cho phép đầu ra là một bản vá tự do rồi dùng RefactoringMiner kiểm tra loại. Với khuyến nghị (iii), có thể kiểm tra việc bỏ `-DskipTests` khỏi lệnh của guava; nếu không thể chạy test trong điều kiện đánh giá, nên báo cáo riêng các bài chỉ compile. Khuyến nghị (iv) có thể tận dụng đầu ra đã có để tính AS, với chi phí phụ thuộc vào cách đối chiếu và xác minh. Tập 271 bài ở mục 9.9 gồm các bài có lời giải developer qua cổng và thực sự chạy test theo thiết lập của chúng tôi.

### 10.4. Đối chiếu với các công trình liên quan

**MM-assist coi quyết định là phần khó; chúng tôi thấy thực thi là nút thắt ở Move, quyết định là nút thắt ở Extract.** MM-assist ghi nhận tới 80% gợi ý Move Method thô của LLM là ảo giác [6], tức quyết định không được lọc là không đáng tin; vì thế họ lọc bằng precondition của IDE rồi giao thực thi cho IDE. Dữ liệu của chúng tôi khớp với nhận định đó: 89/431 lần simple prompt thất bại trên Move là do bịa file đích, và chỉ đưa danh sách ứng viên đã lọc (Acand) đã tăng thành công +13,5 điểm %. Khi đã lọc, quyết định của LLM gần bằng developer ở giao ước mở rộng (S(D) − S(C) = +0,007), còn thực thi trở thành phần còn lại của khoảng cách. Phép lọc của MM-assist giải quyết phần lớn vấn đề quyết định, và thiết kế hoán đổi cho thấy phần còn lại nằm ở thực thi.

**RefactoringMirror ủng hộ việc để engine thực thi.** RefactoringMirror áp lại được 94,3% refactoring mà LLM định làm bằng engine IntelliJ và tránh được mọi lời giải lỗi [3]: *ý định* của LLM thường khôi phục được kể cả khi *bản chỉnh sửa* của nó không an toàn. Kết quả C ≫ Acand của chúng tôi (cùng danh sách ứng viên, engine đạt 41,5% so với 18,1% khi LLM tự viết mã, và 40,3% khi bỏ vòng kiểm tra) là một phép đo có đối chứng của cùng hiện tượng ở Move. Ở Extract, chúng tôi không thấy hiện tượng này với engine tự viết; EM-Assist [4] dùng engine của IDE, có thể bao phủ nhiều dạng extract hơn.

**Bằng chứng từ coding agent tổng quát.** Trong SWE-agent, chỉ riêng giao diện chỉnh sửa đáng giá 7,7 điểm, và 23,4% bài không giải được do chuỗi chỉnh sửa hỏng [25]; trên benchmark refactoring của Aider, chỉ đổi định dạng chỉnh sửa đã nhân ba điểm số [28]. Các con số này nhất quán với việc BoN gần như không giúp Move (22 so với 20 của A): nếu lỗi nằm ở cơ chế chỉnh sửa và ở giao ước, lấy thêm mẫu từ cùng cơ chế không sửa được nó.

**Kết luận của chúng tôi mang tính đặc thù tác vụ.** Cũng trong SWE-agent, khoảng 52,0% bài không giải được là do cài đặt sai hoặc quá đặc thù, tức lỗi suy luận chứ không phải lỗi chỉnh sửa [25]. Dữ liệu của chúng tôi cho thấy điều tương tự ở Extract Method, nơi đưa đúng quyết định cho LLM gần như nhân đôi thành công (B 33,1% so với A 19,1%) còn engine không giúp thêm. Vì vậy chúng tôi không khẳng định "thực thi là nút thắt" cho refactoring nói chung, mà chỉ cho Move Method, một refactoring có cơ chế được định nghĩa rõ và đã có engine, và chủ yếu đo trên guava.

**Thay oracle cho một khâu cho mẫu hình tương tự.** Trên SWE-bench, cho đúng các file cần sửa chỉ nâng thành công từ 1,96% lên 4,80% [24], và ngay cả với định vị hoàn hảo, các hệ RAG-APR vẫn dưới 50% [29]. Nhánh B của chúng tôi (quyết định hoàn hảo, LLM thực thi) cho cùng mẫu hình ở Move: 0,044 dưới giao ước gốc, 0,316 dưới giao ước mở rộng, vẫn thấp xa C. Điểm khác là chúng tôi thay cả bên thực thi, nên đo được phần còn lại đó thuộc về đâu.

**Lời giải chuẩn qua cổng: 49,2% so với 90–98%.** Theo một báo cáo kỹ thuật chưa bình duyệt, bản vá chuẩn của SWE-bench Verified qua harness ở 90,8% bài trong lần dựng đầu và khoảng 96–98% sau khi sửa môi trường [21]. Tỷ lệ commit developer qua cổng trong thiết lập của chúng tôi trên SWE-Refactor là 49,2%. Các vấn đề môi trường là một yếu tố cần xem xét: dự án Java lịch sử có thể khó dựng lại [22], 11 bài gặp lỗi hạ tầng ở mọi lần chạy và 22 bài có test chập chờn. Sự khác biệt giữa loại do RefactoringMiner phát hiện và loại được gán, cũng như giao ước đầu ra, là những yếu tố khác cần được khảo sát thêm. Hai thiết lập khác nhau về ngôn ngữ, hệ build và định nghĩa cổng, nên đây là đối chiếu định hướng chứ không phải so sánh trực tiếp.

**Đồng thuận với developer: AS 20–39% so với 18% của MANTRA và 7,9–20,6% của CodeTaste.** MANTRA báo cáo 18% thành công giống hệt refactoring của developer [2]; CodeTaste thấy Alignment ở chế độ mở chỉ 7,9–20,6% [11]. Tỷ lệ AS / thành công 20–39% của chúng tôi cùng bậc, và ba nghiên cứu độc lập cùng chỉ ra một điều: phần lớn "thành công" của LLM không phải là refactoring mà developer đã làm. Tuy vậy các con số không cùng định nghĩa: MANTRA đo giống hệt mã, CodeTaste đo bằng luật tĩnh, còn AS đo khớp quyết định cấu trúc và đòi cả cổng chính thức. Tương tự, **82,8% của MANTRA** không thể đặt cạnh 25,2% của ReStep: MANTRA dùng tập 703 refactoring từ 10 dự án, cho phép tới 20 lần sửa, và có phân bố loại khác [2]; còn số 438 của SWE-Refactor được chấm bằng cổng không chạy test cho dự án Gradle (mục 4.5).

**Chi phí của vòng sửa.** Olausson và cộng sự cho thấy khi tính chi phí, self-repair thường không hơn lấy mẫu độc lập ở ngân sách nhỏ [32]. Kết quả của chúng tôi khớp với nhận định này: CFL và BoN dùng số lời gọi gần như bằng nhau (1,96 và 1,99), và ngoài guava, lấy mẫu (BoN 140) hơn rõ vòng sửa (CFL 95). Chúng tôi không kết luận rằng vòng sửa vô dụng: ablation của MANTRA cho thấy agent Repair đóng góp lớn với tới 20 lượt sửa [2]. Luận điểm hẹp hơn là *thực thi tất định loại bỏ nhu cầu dùng vòng sửa cho phần biến đổi mã có engine*, nên ngân sách vòng sửa có thể dành cho những phần chưa có engine.

**Heuristic so với LLM trong chọn lớp đích.** Các bộ khuyến nghị Move Method cổ điển có precision thấp trên dữ liệu thật [47, 50], và MM-assist cho thấy LLM có ích ở khâu xếp hạng [6]. Kết quả của chúng tôi thêm một sắc thái: theo metric chính thức, heuristic Z thắng hoặc hòa LLM, nhưng theo AS thì LLM thắng rõ, ở cả Move (146 so với 42) lẫn Extract (37 của A so với 11 của Z). Nếu chỉ báo cáo metric chính thức, đánh giá có thể bỏ sót đóng góp của LLM đối với việc lựa chọn quyết định phù hợp với developer.

### 10.5. Ý nghĩa

Với **người thiết kế benchmark**, bài cho thấy giao ước đầu ra, lệnh build và tỷ lệ qua cổng của lời giải chuẩn phải được kiểm toán và báo cáo như một phần của benchmark, và kết quả phải được tách theo dự án. Với **người xây công cụ**, bài cung cấp bằng chứng có đối chứng rằng kiến trúc "LLM quyết định, engine thực thi" (đã được MM-assist, EM-Assist, RefactoringMirror áp dụng) đóng góp thật ở Move Method với chi phí LLM thấp, nhưng không tự động có lợi ở Extract. Với **người nghiên cứu**, thiết kế hoán đổi giai thừa cùng nhánh đối chứng thông tin (Acand) là một công cụ quy kết rẻ, không cần chú thích thủ công, có thể áp dụng cho bất kỳ pipeline nào tách được thành khâu quyết định và khâu thực thi.

---

## 11. Đe dọa tính hợp lệ

### 11.1. Tính hợp lệ nội tại

- **Harness tái lập.** Harness của chúng tôi được xây theo mô tả và mã chấm đã công bố của paper gốc, nhưng có thể khác bản gốc ở chi tiết (phiên bản RefactoringMiner, quy tắc khớp loại). Mọi nhánh dùng cùng harness, nên điều này ảnh hưởng tới mức tuyệt đối nhiều hơn tới so sánh ghép cặp.
- **Cổng 0 (tuần tự = song song) không đạt.** Trên 20 bài × 2 nhánh không dùng LLM có 3/40 cặp (2 bài) khác nhau thật, đều do môi trường: `maven-clean` không xóa được thư mục `target/` của worktree và JVM không tạo được thread khi máy quá tải. (Bản nháp ghi 5/40; 2 cặp còn lại chỉ khác cách ghi nhãn lỗi parse giữa hai phiên bản mã.) Nhiễu này áp lên mọi nhánh như nhau nên không đổi chiều các so sánh ghép cặp lớn, nhưng các chênh lệch nhỏ (cỡ vài điểm %) cần đọc thận trọng.
- **Lỗi hạ tầng còn sót và lượt chấm lại.** Sau 3 lần thử, mỗi nhánh còn 1–7 bài lỗi hạ tầng (junit5, hibernate-search, shenyu) và bị loại khỏi so sánh ghép cặp. 58 bản ghi build thất bại ở `full_original` (A 16, C 16, CFL 17, Z 4, D 3, B 1, BoN 1) có log khớp mẫu lỗi hạ tầng; lượt chấm lại của chúng tôi dùng lại bộ nhớ đệm build nên phần lớn không được build lại thật (mục 9.10). Các bản ghi này rải gần đều giữa A, C và CFL nên khó đổi chiều so sánh, nhưng chúng là một nguồn nhiễu chưa được loại.
- **Sửa đổi sau ngày chốt.** Các sửa đổi (dựng lại prompt, phân loại lỗi hạ tầng, prompt nhánh B, cắt prompt 8 bài hibernate-orm, metric AS v2) đều được ghi kèm chiều thiên lệch (mục 8.4). Sửa đổi có thiên lệch rõ nhất từng *có lợi cho ReStep* (prompt dựng sai làm yếu các nhánh dùng prompt gốc) và đã được sửa trước khi có kết quả chính thức.
- **Nhánh C trùng A ngoài Move.** Do bộ nhớ đệm lời gọi LLM dùng chung khóa, C nhận đúng câu trả lời của A ở 618/668 bài không phải Move. Mọi chênh lệch C − A ngoài Move là nhiễu, và các so sánh trên toàn tập cần được đọc như "lợi ích của ReStep ở Move, chia cho 1.099".
- **Lộ tên của developer ở đường dự phòng của C.** Khi LLM không trả về tên mới (JSON hỏng hoặc không có ứng viên khả thi), prompt dự phòng của C cho Move And Rename dùng tên mới của developer. Loại này chỉ có 21 bài, và AS của Move không tính tên, nên ảnh hưởng tối đa là vài bài thành công chính thức của C (C đạt 4/20 ở loại này).
- **Ứng viên vướng trùng tên.** Danh sách ứng viên "khả thi" đưa cho C và Acand có thể gồm lớp đích đã có method trùng tên; engine chỉ áp dụng được nếu LLM đổi tên. Điều này áp như nhau cho C và Acand.
- **Tính đúng của engine.** Engine refactoring có thể có lỗi, kể cả lỗi đổi hành vi [45, 46]. Engine của ReStep đi qua cùng cổng RefactoringMiner ∧ build ∧ test như mọi nhánh, nên lỗi của engine bị tính là thất bại chứ không được bỏ qua; tuy vậy, lỗi đổi hành vi mà test không bắt được (xem 11.3) áp lên engine cũng như lên LLM. Engine Extract có một trường hợp có thể chấp nhận sai: `continue` nằm trong `switch` của đoạn nhưng nhắm tới vòng lặp ngoài đoạn.

### 11.2. Tính hợp lệ bên ngoài

- **Một model cho các kiểm định chính** (gpt-4o-mini), chọn để trùng với thiết lập chính của SWE-Refactor và MANTRA [1, 2]. KB11 (mục 9.12) đo thêm ba model trên 198 bài Move, nhánh Acand và C: GPT-4o và Llama 3.3 70B trong pipeline, cùng lượt thăm dò Sonnet 5.5 tạo ngoài pipeline (không lưu tham số). Ở Llama, 139/198 câu Acand không đọc được (64/77 bài C thắng nằm ở đó); ở Sonnet 5.5, chênh lệch gần bằng 0 (+2,5 điểm %, p = 0,56). Vì vậy kết luận về engine chưa áp dụng được cho mọi model.
- **Một benchmark, một ngôn ngữ, phân bố lệch theo dự án.** Mọi kết luận là về SWE-Refactor (Java, mức method). Kết luận về Move chủ yếu được đo trên guava (255/431 bài Move); ngoài guava, phần Move chỉ có 176 bài và tỷ lệ thành công của mọi nhánh rất thấp.
- **Engine.** Engine Move chỉ có dạng static-delegate; engine Extract chỉ bao phủ 324/441 đoạn của developer. Inline, Extract And Move và Move And Inline không có engine.
- **OpenRouter thay vì OpenAI trực tiếp.** 8 bài hibernate-orm bị cắt khối project structure.

### 11.3. Tính hợp lệ cấu trúc

- **Thành công chính thức không bằng bảo toàn hành vi.** Test bỏ sót khoảng 21,65% refactoring không tương đương trong một nghiên cứu fuzzing (trên Python, nên chỉ là tương tự) [10] và chỉ phủ khoảng 22% mã bị refactor ở dự án thật [44]. Với guava, cổng không chạy test. Vì vậy mọi tỷ lệ "thành công" trong bài (của mọi nhánh) có thể là cận trên của số refactoring thực sự bảo toàn hành vi.
- **AS đo đồng thuận với developer, không phải độ đúng.** Một lớp đích hay một đoạn extract khác developer có thể vẫn hợp lý. Ngưỡng Jaccard 0,8 là lựa chọn của chúng tôi; 8/71 bài Inline không xác định được vị trí inline của developer và được tính AS = 0. Đọc tay hai người (`MANUAL_REVIEW.md`, mục 9.3, κ = 0,87 trên 47 ca) phủ đủ 14/14 ca "thành công nhưng khác developer", nhưng 2 ca trong số đó chỉ có một người chấm; 2 ca bất đồng ở lượt độc lập đã được phân xử theo nhãn người 2. Hai người đọc là thành viên nhóm và thấy tên nhánh trên thẻ. Thẻ hiển thị lớp LLM chọn thay vì lớp engine thực sự nộp, hai lớp này khác nhau ở 2/10 ca disagree_ok, nên tỷ lệ hợp lý 3/10 trên mẫu (CI Wilson 95%: 11–60%) và 3/14 trên đủ tầng là cận trên.
- **Đáp án khai thác tự động.** RefactoringMiner có recall chỉ 0,701 cho Extract And Move Method trên benchmark của công cụ [9], nên cả việc phát hiện ở cổng chấm lẫn đáp án của loại này có thể bị ảnh hưởng; điều này nhất quán với việc chỉ 5/142 lời giải developer của loại này qua cổng.
- **P1 trộn hai nguồn thất bại.** Commit developer trượt cổng có thể do môi trường (phụ thuộc, test cần dịch vụ cục bộ hoặc lịch sử git) hoặc do giao ước và RefactoringMiner. Chúng tôi tách lỗi hạ tầng ra khỏi mẫu số (11/1.099) và đánh dấu 22 bài test chập chờn, nhưng chưa tách được hết hai nguồn còn lại.
- **D ở Extract là xấp xỉ.** D chọn đoạn khả thi gần nhất với đoạn của developer (Jaccard ≥ 0,5), không phải đúng đoạn đó, nên phép so D với B ở Extract đánh giá thấp engine ở những bài đoạn của developer không khả thi.

### 11.4. Tính hợp lệ của kết luận thống kê

- **Full chỉ chạy một lần.** Phương sai qua các lần chạy chỉ đo trên pilot 200 bài × 3 lần (mục 9.7); trên pilot, phương sai nhỏ so với các hiệu ứng chính và hướng mọi so sánh trùng với Full.
- **Nhiều phép so sánh.** Các giả thuyết H1–H5 được hiệu chỉnh Holm. Các phân tích nhóm con (guava, tập kiểm chứng được, Move khác file, các lượt kiểm tra độ vững) không được đăng ký trước, chỉ có p chưa hiệu chỉnh, và nên được đọc như phân tích khám phá. Các p nhỏ nhất của mục 9.8–9.9 (BoN vs C ngoài guava p = 0,0007; BoN vs C trên tập kiểm chứng được p = 0,0003) đủ nhỏ để vẫn dưới 0,05 nếu hiệu chỉnh Bonferroni cho vài chục phép so sánh; C vs A ngoài guava (p = 0,0015) thì nằm sát ngưỡng.
- **Tương quan theo cụm dự án.** Phép thử McNemar coi các bài là độc lập, trong khi bài trong cùng dự án (và cùng commit) tương quan. Chúng tôi vì vậy bổ sung bootstrap theo cụm dự án (mục 8.3, 9.8): hướng của mọi so sánh chính không đổi, nhưng độ chắc chắn ở **toàn tập** bị McNemar phóng đại. Cụ thể, khoảng tin cậy theo cụm của C − Best-of-N trên toàn tập chứa 0 ([−7,2; +27,7]), nên kết luận "ReStep hơn Best-of-N trên toàn tập" không còn đứng khi tính tương quan theo dự án (chỉ 2/18 dự án nghiêng về C); tương tự, C − Z trên Move ở giao ước gốc ([−7,5; +5,9]) và Acand − A trên Move ([0,0; +19,3]) không còn ý nghĩa theo cụm. Các kết luận đứng vững theo **cả hai** cách tính là: ReStep hơn simple prompt và CFL (kể cả ngoài guava), engine hơn LLM khi cùng thông tin trên Move (C − Acand, [+1,6; +33,2]), quyết định hoàn hảo giúp ở Extract (B − A, [+6,3; +22,2]), và Best-of-N hơn ReStep ngoài guava (BoN − C, [+1,0; +8,8]).
- **Nhóm con nhỏ.** So sánh trên Move khác file (114 bài), Move ngoài guava (176 bài) và pilot mở rộng (85 bài) có cỡ mẫu hạn chế; kết quả không có ý nghĩa ở đó chủ yếu phản ánh thiếu lực thống kê.

---

## 12. Phạm vi và hướng phát triển

Các giới hạn dưới đây là phạm vi có chủ đích hoặc do ngân sách (tổng chi phí API khoảng $39, gồm KB11) và thời hạn; mỗi giới hạn đi kèm một hướng phát triển cụ thể.

- **Một model; Full chạy một lần.** Hướng tiếp: chấm lại 159 câu KB11 đã lưu bằng bộ đọc đã sửa, mở rộng KB11 thành đủ thiết kế hoán đổi trên 431 bài Move (thêm nhánh A và chạy lại Sonnet 5.5 trong cùng pipeline, lưu tham số và đầu ra thô) và trên tập kiểm chứng được (`Evidence/VERIFIABLE_271.txt`), và chạy lại Full 2 lần trên một mẫu phân tầng.
- **Siết điều kiện engine Move.** Bổ sung kiểm tra cả hai phản ví dụ (nâng field không `final` có lời gọi trong thân method, và khởi tạo tĩnh của lớp đích có hiệu ứng phụ) trong `Code/experiments/phan_vi_du_field_lift.py`, rồi chạy lại C, D, Z.
- **Engine Extract với nhánh LLM.** Lượt `extract_v5` mới có C và Acand trên 112/441 bài (Phụ lục C). Hướng tiếp: chạy lại 328 bài còn lại (các lời gọi lỗi không được lưu đệm, nên chi phí ước tính dưới $1) và chạy lại D, Z trên 37 bài lỗi khóa Gradle sau khi dọn tiến trình Gradle còn treo.
- **Nhiễu môi trường và lỗi hạ tầng còn sót.** Hướng tiếp: chấm lại 69 bản ghi nghi lỗi hạ tầng với bộ nhớ đệm build tắt (`RESTEP_NO_BUILD_CACHE=1`), cô lập build trong container riêng cho mỗi lần chấm, và chỉ giữ instance tất định [21].
- **Chưa chấm lại đầu ra đã công bố dưới cùng cổng (P4b).** Hướng tiếp: hoàn tất P4b ở hai cổng (strict và lenient) để đặt các số công bố cạnh số của chúng tôi một cách công bằng.
- **Phân tích theo cụm dự án.** Đã bổ sung bootstrap theo cụm dự án cho mọi so sánh chính (mục 8.3, 9.8, 11.4). Hướng tiếp: hồi quy logistic hỗn hợp với hiệu ứng ngẫu nhiên theo dự án, và phân tích bỏ-từng-dự-án.
- **AS.** Hướng tiếp: phân tích độ nhạy theo ngưỡng Jaccard (0,6–0,9), chấm lại 14 ca "thành công nhưng khác developer" với thẻ hiển thị lớp engine thực sự nộp và thêm người chấm 2 cho 2 ca hiện chỉ có một người chấm, chốt quy tắc chấm cho Inline khác tập chỗ gọi của developer, và một nghiên cứu người dùng nhỏ cho các lời giải khác developer.
- **Bảo toàn hành vi.** Hướng tiếp: bổ sung kiểm thử vi sai hoặc fuzzing [10] cho các lời giải qua cổng, nhất là guava.
- **Engine cho Inline** (71 bài) và cho Extract dựa trên API refactoring của IDE như EM-Assist [4], để kiểm tra kết luận quyết định/thực thi khi engine bao phủ đầy đủ hơn.
- **BoN chỉ chạy ở giao ước gốc trên Full.** Hướng tiếp: BoN mở rộng trên Full, và một baseline vòng sửa dài (tới 20 lượt) kiểu MANTRA/RefAgent [2, 34] để đo đường cong chi phí–hiệu quả.
- Ngân sách vòng lặp với BoN và với k > 3: mục 9.11 mới tính k = 1, 2, 3 cho C, Z và CFL. Hướng tiếp: chạy `budget_ablation.py` trên log BoN của lượt Full, và chạy CFL, BoN với k = 5 và k = 10 trên tập 271 bài kiểm chứng được.
- **Không đạt mục tiêu đề xuất** (Bảng 8). Các mục tiêu được đặt theo số công bố trước khi kiểm toán oracle; chúng tôi giữ chúng trong bài để minh bạch.

---

## 13. Kết luận

Kiểm toán oracle của SWE-Refactor cho thấy con số "thành công" của benchmark chịu chi phối bởi cấu trúc của chính benchmark: giao ước đầu ra không biểu diễn được 74% quyết định Move của developer, chỉ 49,2% lời giải developer qua cổng, và 27% bài (guava) chỉ được compile. Trong khung đó, thiết kế hoán đổi cho một kết luận có đối chứng: ở Move, khi giữ nguyên thông tin, để engine viết mã thay LLM tăng thành công +23,3 điểm %, và kết quả này đứng vững khi bỏ vòng kiểm tra; còn ở Extract, quyết định mới là nút thắt. ReStep đạt 276 so với 116 của simple prompt với khoảng 1 lời gọi LLM mỗi bài, nhưng 151/169 bài thắng nằm ở guava và chỉ khoảng một phần năm số thành công của ReStep khớp developer (đọc tay hai người, κ = 0,87, thấy phần lớn lời giải khác developer trong mẫu là không hợp lý); ngoài guava, Best-of-N tốt hơn. Khi giao ước được nới để lời giải đúng có thể biểu diễn, heuristic và LLM ngang nhau về metric chính thức, nhưng LLM khớp developer gấp ba lần: giá trị thật của LLM nằm ở quyết định, và chỉ lộ ra khi oracle cho phép làm đúng.

Bài học rộng hơn là một con số "thành công" trên benchmark refactoring chỉ có nghĩa khi đi kèm bốn thông tin: lời giải chuẩn có qua được cổng không, giao ước có biểu diễn được lời giải chuẩn không, cổng có thật sự chạy test không, và bao nhiêu thành công khớp với quyết định thật. Chúng tôi đề nghị đánh giá refactoring bằng LLM luôn báo cáo cả bốn, công bố tập 271 bài kiểm chứng được của SWE-Refactor, và đề xuất thiết kế hoán đổi quyết định/thực thi như một công cụ quy kết lỗi rẻ, có đối chứng, có thể dùng lại cho các pipeline khác.

---

## Tài liệu tham khảo

1. Yisen Xu, Jinqiu Yang, Tse-Hsun (Peter) Chen. *SWE-Refactor: A Repository-Level Benchmark for Real-World LLM-Based Code Refactoring.* arXiv:2602.03712, 2026. Dữ liệu: Zenodo 10.5281/zenodo.23194601 (v4). https://arxiv.org/abs/2602.03712
2. Yisen Xu, Feng Lin, Jinqiu Yang, Tse-Hsun (Peter) Chen, Nikolaos Tsantalis. *MANTRA: Enhancing Automated Method-Level Refactoring with Contextual RAG and Multi-Agent LLM Collaboration.* arXiv:2503.14340, 2025. https://arxiv.org/abs/2503.14340
3. Bo Liu, Yanjie Jiang, Yuxia Zhang, Nan Niu, Guangjie Li, Hui Liu. *An Empirical Study on the Potential of LLMs in Automated Software Refactoring* (RefactoringMirror). Automated Software Engineering 32(1), 2025; arXiv:2411.04444. https://arxiv.org/abs/2411.04444
4. Dorin Pomian, Abhiram Bellur, Malinda Dilhara, Zarina Kurbatova, Egor Bogomolov, Timofey Bryksin, Danny Dig. *Together We Go Further: LLMs and IDE Static Analysis for Extract Method Refactoring.* arXiv:2401.15298, 2024. https://arxiv.org/abs/2401.15298
5. Dorin Pomian, Abhiram Bellur, Malinda Dilhara, Zarina Kurbatova, Egor Bogomolov, Andrey Sokolov, Timofey Bryksin, Danny Dig. *EM-Assist: Safe Automated ExtractMethod Refactoring with LLMs.* FSE Companion (Demonstrations) 2024, DOI 10.1145/3663529.3663803; arXiv:2405.20551. https://arxiv.org/abs/2405.20551
6. Abhiram Bellur, Fraol Batole, Mohammed Raihan Ullah, Malinda Dilhara, Yaroslav Zharov, Timofey Bryksin, Kai Ishikawa, Haifeng Chen, Masaharu Morimoto, Shota Motoura, Takeo Hosomi, Tien N. Nguyen, Hridesh Rajan, Nikolaos Tsantalis, Danny Dig. *Leveraging LLMs, IDEs, and Semantic Embeddings for Automated Move Method Refactoring* (MM-assist; bản v2: *Together We Are Better: LLM, IDE and Semantic Embedding to Assist Move Method Refactoring*). ICSME 2025; arXiv:2503.20934. https://arxiv.org/abs/2503.20934
7. Abhiram Bellur, Mohammed Raihan Ullah, Dima Golubenko, Fraol Batole, Mohit Kansara, Masaharu Morimoto, Kai Ishikawa, Haifeng Chen, Yaroslav Zharov, Timofey Bryksin, Tien N. Nguyen, Hridesh Rajan, Danny Dig. *Multi-Agent Coordinated Rename Refactoring* (CoRenameAgent). arXiv:2601.00482, 2026. https://arxiv.org/abs/2601.00482
8. Nikolaos Tsantalis, Ameya Ketkar, Danny Dig. *RefactoringMiner 2.0.* IEEE Transactions on Software Engineering 48(3), 2022, DOI 10.1109/TSE.2020.3007722.
9. Nikolaos Tsantalis, Matin Mansouri, Laleh Eshkevari, Davood Mazinanian, Danny Dig. *Accurate and Efficient Refactoring Detection in Commit History.* ICSE 2018. Số liệu độ chính xác hiện hành: RefactoringMiner, `documentation/accuracy.md`. https://github.com/tsantalis/RefactoringMiner/blob/master/documentation/accuracy.md
10. Simantika Bhattacharjee Dristi, Matthew B. Dwyer. *A Differential Fuzzing-Based Evaluation of Functional Equivalence in LLM-Generated Code Refactorings.* LLMTrust 2026 (workshop đồng tổ chức với FSE 2026); arXiv:2602.15761. https://arxiv.org/abs/2602.15761
11. Alex Thillen, Niels Mündler, Veselin Raychev, Martin Vechev. *CodeTaste: Can LLMs Generate Human-Level Code Refactorings?* arXiv:2603.04177, 2026. https://arxiv.org/abs/2603.04177
12. Dhruv Gautam, Spandan Garg, Jinu Jang, Neel Sundaresan, Roshanak Zilouchian Moghaddam. *RefactorBench: Evaluating Stateful Reasoning in Language Agents Through Code.* ICLR 2025; arXiv:2503.07832. https://arxiv.org/abs/2503.07832
13. Aziz Ben Amor, Drish Mali, Mann Acharya, Vijayasri Iyer, Sébastien Bratières. *RefactorPlatform: An Open-Source Harness for Controlled Evaluation of Repository-Scale Refactoring Agents.* EMNLP 2026 System Demonstrations; arXiv:2609.04898. https://arxiv.org/abs/2609.04898
14. You Wang, Michael Pradel, Zhongxin Liu. *Are "Solved Issues" in SWE-bench Really Solved Correctly? An Empirical Study.* ICSE 2026; arXiv:2503.15223. https://arxiv.org/abs/2503.15223
15. Boxi Yu, Yang Cao, Yuzhong Zhang, Liting Lin, Junjielong Xu, Zhiqing Zhong, Qinghua Xu, Guancheng Wang, Jialun Cao, Shing-Chi Cheung, Pinjia He, Lionel Briand. *SWE-ABS: Adversarial Benchmark Strengthening Exposes Inflated Success Rates on Test-based Benchmark.* ICML 2026, PMLR 306:149974–150011; arXiv:2603.00520. https://arxiv.org/abs/2603.00520
16. Reem Aleithan, Haoran Xue, Mohammad Mahdi Mohajer, Elijah Nnorom, Gias Uddin, Song Wang. *SWE-Bench+: Enhanced Coding Benchmark for LLMs.* arXiv:2410.06992, 2024. https://arxiv.org/abs/2410.06992
17. Boxi Yu, Yuxuan Zhu, Pinjia He, Daniel Kang. *UTBoost: Rigorous Evaluation of Coding Agents on SWE-Bench.* ACL 2025; arXiv:2506.09289. https://arxiv.org/abs/2506.09289
18. OpenAI. *Introducing SWE-bench Verified.* 2024. https://openai.com/index/introducing-swe-bench-verified/
19. Zichao Qi, Fan Long, Sara Achour, Martin Rinard. *An Analysis of Patch Plausibility and Correctness for Generate-and-Validate Patch Generation Systems.* ISSTA 2015.
20. Edward K. Smith, Earl T. Barr, Claire Le Goues, Yuriy Brun. *Is the Cure Worse Than the Disease? Overfitting in Automated Program Repair.* ESEC/FSE 2015, pp. 532–543.
21. Radin Shayanfar, Keheliya Gallaba. *Before You Score the Model, Score the Benchmark: A Skeptical View Into Current Agentic Software Engineering Benchmarks.* Centre for Software Excellence (blog, chưa bình duyệt), 04/05/2026. https://centre-for-software-excellence.github.io/docs/blog/before-you-score-the-model-score-the-benchmark/
22. Michele Tufano, Fabio Palomba, Gabriele Bavota, Massimiliano Di Penta, Rocco Oliveto, Andrea De Lucia, Denys Poshyvanyk. *There and Back Again: Can You Compile That Snapshot?* Journal of Software: Evolution and Process, 2017, DOI 10.1002/smr.1838.
23. Zhi Rui Tam, Cheng-Kuang Wu, Yi-Lin Tsai, Chieh-Yen Lin, Hung-yi Lee, Yun-Nung Chen. *Let Me Speak Freely? A Study on the Impact of Format Restrictions on Performance of Large Language Models.* EMNLP 2024 Industry Track; arXiv:2408.02442. https://arxiv.org/abs/2408.02442
24. Carlos E. Jimenez, John Yang, Alexander Wettig, Shunyu Yao, Kexin Pei, Ofir Press, Karthik Narasimhan. *SWE-bench: Can Language Models Resolve Real-World GitHub Issues?* ICLR 2024; arXiv:2310.06770. https://arxiv.org/abs/2310.06770
25. John Yang, Carlos E. Jimenez, Alexander Wettig, Kilian Lieret, Shunyu Yao, Karthik Narasimhan, Ofir Press. *SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering.* NeurIPS 2024; arXiv:2405.15793. https://arxiv.org/abs/2405.15793
26. Chunqiu Steven Xia, Yinlin Deng, Soren Dunn, Lingming Zhang. *Agentless: Demystifying LLM-based Software Engineering Agents.* FSE 2025; arXiv:2407.01489. https://arxiv.org/abs/2407.01489
27. Ramakrishna Bairi, Atharv Sonwane, Aditya Kanade, Vageesh D C, Arun Iyer, Suresh Parthasarathy, Sriram Rajamani, B. Ashok, Shashank Shet. *CodePlan: Repository-level Coding using LLMs and Planning.* FSE 2024; arXiv:2309.12499. https://arxiv.org/abs/2309.12499
28. Aider. *Unified diffs make GPT-4 Turbo 3X less lazy* (blog kỹ thuật). https://aider.chat/docs/unified-diffs.html
29. Pengtao Zhao, Boyang Yang, Bach Le, Feng Liu, Haoye Tian. *Beyond Localization: Recoverable Headroom and Residual Frontier in Repository-Level RAG-APR.* arXiv:2603.29067, 2026. https://arxiv.org/abs/2603.29067
30. Shaokun Zhang, Ming Yin, Jieyu Zhang, Jiale Liu, Zhiguang Han, Jingyang Zhang, Beibin Li, Chi Wang, Huazheng Wang, Yiran Chen, Qingyun Wu. *Which Agent Causes Task Failures and When? On Automated Failure Attribution of LLM Multi-Agent Systems* (Who&When). ICML 2025; arXiv:2505.00212. https://arxiv.org/abs/2505.00212
31. Guibin Zhang, Junhao Wang, Junjie Chen, Wangchunshu Zhou, Kun Wang, Shuicheng Yan. *AgenTracer: Who Is Inducing Failure in the LLM Agentic Systems?* ICLR 2026; arXiv:2509.03312. https://arxiv.org/abs/2509.03312
32. Theo X. Olausson, Jeevana Priya Inala, Chenglong Wang, Jianfeng Gao, Armando Solar-Lezama. *Is Self-Repair a Silver Bullet for Code Generation?* ICLR 2024; arXiv:2306.09896. https://arxiv.org/abs/2306.09896
33. Xinyun Chen, Maxwell Lin, Nathanael Schärli, Denny Zhou. *Teaching Large Language Models to Self-Debug.* arXiv:2304.05128, 2023. https://arxiv.org/abs/2304.05128
34. Khouloud Oueslati, Maxime Lamothe, Foutse Khomh. *RefAgent: A Multi-agent LLM-based Framework for Automatic Software Refactoring.* ICSE 2026; arXiv:2511.03153. https://arxiv.org/abs/2511.03153
35. Di Wu, Fangwen Mu, Lin Shi, Zhaoqiang Guo, Kui Liu, Weiguang Zhuang, Yuqi Zhong, Li Zhang. *iSMELL: Assembling LLMs with Expert Toolsets for Code Smell Detection and Refactoring.* ASE 2024, pp. 1345–1357, DOI 10.1145/3691620.3695508.
36. Atsushi Shirafuji, Yusuke Oda, Jun Suzuki, Makoto Morishita, Yutaka Watanobe. *Refactoring Programs Using Large Language Models with Few-Shot Examples.* APSEC 2023, pp. 151–160; arXiv:2311.11690. https://arxiv.org/abs/2311.11690
37. Jonathan Cordeiro, Shayan Noei, Ying Zou. *An Empirical Study on the Code Refactoring Capability of Large Language Models.* arXiv:2411.02320, 2024. https://arxiv.org/abs/2411.02320
38. Kosei Horikawa, Hao Li, Yutaro Kashiwa, Bram Adams, Hajimu Iida, Ahmed E. Hassan. *Agentic Refactoring: An Empirical Study of AI Coding Agents.* ACM TOSEM (đã nhận đăng); arXiv:2511.04824. https://arxiv.org/abs/2511.04824
39. Lukas Ottenhof, Daniel Penner, Abram Hindle, Thibaud Lutellier. *How do Agents Refactor: An Empirical Study.* MSR 2026; arXiv:2601.20160. https://arxiv.org/abs/2601.20160
40. Uber Engineering. *AI code cleanup* (AutoClean, blog kỹ thuật). https://www.uber.com/ph/en/blog/ai-code-cleanup/
41. Daniel Ramos, Hailie Mitchell, Inês Lynce, Vasco Manquinho, Ruben Martins, Claire Le Goues. *MELT: Mining Effective Lightweight Transformations from Pull Requests.* ASE 2023; arXiv:2308.14687. https://arxiv.org/abs/2308.14687
42. Malinda Dilhara, Abhiram Bellur, Timofey Bryksin, Danny Dig. *Unprecedented Code Change Automation: The Fusion of LLMs and Transformation by Example* (PyCraft). FSE 2024; arXiv:2402.07138. https://arxiv.org/abs/2402.07138
43. Celal Ziftci, Stoyan Nikolov, Anna Sjövall, Bo Kim, Daniele Codecasa, Max Kim. *Migrating Code At Scale With LLMs At Google.* FSE 2025 Industry; arXiv:2504.09691. https://arxiv.org/abs/2504.09691
44. Napol Rachatasumrit, Miryung Kim. *An Empirical Investigation into the Impact of Refactoring on Regression Testing.* ICSM 2012.
45. Gustavo Soares, Rohit Gheyi, Tiago Massoni. *Automated Behavioral Testing of Refactoring Engines.* IEEE TSE 39(2):147–162, 2013, DOI 10.1109/TSE.2012.19.
46. Haibo Wang, Zhuolin Xu, Huaien Zhang, Nikolaos Tsantalis, Shin Hwei Tan. *An Empirical Study of Refactoring Engine Bugs.* arXiv:2409.14610, 2024. https://arxiv.org/abs/2409.14610
47. Ricardo Terra, Marco Tulio Valente, Sergio Miranda, Vitor Sales. *JMove: A Novel Heuristic and Tool to Detect Move Method Refactoring Opportunities.* Software: Practice and Experience, 2018, DOI 10.1002/spe.2591.
48. Nikolaos Tsantalis, Alexander Chatzigeorgiou. *Identification of Move Method Refactoring Opportunities.* IEEE TSE 35(3), 2009.
49. Gabriele Bavota, Rocco Oliveto, Malcom Gethers, Denys Poshyvanyk, Andrea De Lucia. *Methodbook: Recommending Move Method Refactorings via Relational Topic Models.* IEEE TSE, 2014.
50. Zarina Kurbatova, Ivan Veselov, Yaroslav Golubev, Timofey Bryksin. *Recommendation of Move Method Refactoring Using Path-Based Representation of Code* (PathMove). arXiv:2002.06392, 2020. https://arxiv.org/abs/2002.06392
51. Hui Liu, Zhifeng Xu, Yanzhen Zou. *Deep Learning Based Feature Envy Detection.* ASE 2018, pp. 385–396, DOI 10.1145/3238147.3238166.
52. Bo Liu, Hui Liu, Guangjie Li, Nan Niu, Zimao Xu, Yifan Wang, Yunni Xia, Yuxia Zhang, Yanjie Jiang. *Deep Learning Based Feature Envy Detection Boosted by Real-World Examples* (feTruth). ESEC/FSE 2023, DOI 10.1145/3611643.3616353.
53. Di Cui, Jiaqi Wang, Qiangqiang Wang, Peng Ji, Minglang Qiao, Yutong Zhao, Jingzhao Hu, Luqiao Wang, Qingshan Li. *Three Heads Are Better Than One: Suggesting Move Method Refactoring Opportunities with Inter-class Code Entity Dependency Enhanced Hybrid Hypergraph Neural Network* (HMove). ASE 2024, pp. 745–757, DOI 10.1145/3691620.3695068.
54. Sihan Xu, Aishwarya Sivaraman, Siau-Cheng Khoo, Jing Xu. *GEMS: An Extract Method Refactoring Recommender.* ISSRE 2017, pp. 24–34, DOI 10.1109/ISSRE.2017.35.
55. Yuling Shi, Jinghan Xu, Kelin Fu, Wenhao Zeng, Shilin He, Lei Zhang, Yue Liu, Zelin Zhao, Terry Yue Zhuo, Jialun Cao, Siyu Ye, Tianyu Liu, Kai Cai, Shing-Chi Cheung, Xiaodong Gu. *SWE-Bench ProMax: Benchmarking Agents on Large-Scale Multilingual Code Refactoring.* COLM 2026; arXiv:2608.09802. https://arxiv.org/abs/2608.09802
56. Shijian Wang, Fanqing Meng, Jiajun Chen, Qiguang Chen, Linxin Song, Runhao Fu, Shuhang Zheng, Shuai Shao, Qizhe Xie, Jieyu Zhao, Mengkang Hu. *FrontierRefactor: Benchmarking Multi-Scale Performance-Oriented Codebase Refactoring.* arXiv:2610.25834, 2026. https://arxiv.org/abs/2610.25834
57. Rohit Gheyi, Rian Melo, Jonhnanthan Oliveira, Márcio Ribeiro, Baldoino Fonseca. *Foundation Models as Oracles for Refactoring Correctness Detection.* Empirical Software Engineering (đã nhận đăng); arXiv:2605.02096. https://arxiv.org/abs/2605.02096
58. Anka Reuel, Amelia Hardy, Chandler Smith, Max Lamparth, Malcolm Hardy, Mykel J. Kochenderfer. *BetterBench: Assessing AI Benchmarks, Uncovering Issues, and Establishing Best Practices.* NeurIPS 2024 (Datasets and Benchmarks Track); arXiv:2411.12990. https://arxiv.org/abs/2411.12990
59. Yuxuan Zhu, Tengjun Jin, Yada Pruksachatkun, Andy Zhang, Shu Liu, Sasha Cui, Sayash Kapoor, Shayne Longpre, Kevin Meng, Rebecca Weiss, Fazl Barez, Rahul Gupta, Jwala Dhamala, Jacob Merizian, Mario Giulianelli, Harry Coppock, Cozmin Ududec, Jasjeet Sekhon, Jacob Steinhardt, Antony Kellermann, Sarah Schwettmann, Matei Zaharia, Ion Stoica, Percy Liang, Daniel Kang. *Establishing Best Practices for Building Rigorous Agentic Benchmarks* (checklist ABC). NeurIPS 2025 (Datasets and Benchmarks Track); arXiv:2507.02825. https://arxiv.org/abs/2507.02825
60. Jonathan Cordeiro, Shayan Noei, Ying Zou. *RefactorAssist: Agentic Refinement for Reliable Code Refactoring.* arXiv:2608.00924, 2026. https://arxiv.org/abs/2608.00924
61. Muhammad Waseem, Aakash Ahmad, Pekka Abrahamsson. *REFINE: A Multi-Agent LLM Approach for Evidence-Guided Code Refactoring.* arXiv:2608.23611, 2026. https://arxiv.org/abs/2608.23611
62. Marcos Macedo, Yuan Tian, Filipe R. Cogo, Bram Adams. *Output Format Biases in the Evaluation of Large Language Models for Code Translation.* IEEE/ACM FORGE 2024 (pp. 57–68) & Empirical Software Engineering; arXiv:2403.17214, 2024. https://arxiv.org/abs/2403.17214
63. Ahmad Jarjis Hasan, Jonathan Lwowski. *Same Outputs, Different Scores: Auditing the Unchecked Graders of Multimodal LLM Benchmarks.* arXiv:2611.03377, 2026. https://arxiv.org/abs/2611.03377

---

## Phụ lục A. Nguồn của từng con số

Mọi đường dẫn tương đối với `Code/restep_work/`. Bảng tổng hợp sinh tự động: `Evidence/SUMMARY.md` (tạo bằng `summarize.py`, gồm cả các lượt kiểm tra độ vững).

| Kết quả | File chạy |
|---|---|
| Bảng 1–5, mục 9.1–9.3, 9.8 (giao ước gốc) | `runs/full_original` (nhánh B lấy từ `runs/full_original_Bfix`), `runs/gate1_DZ_original` |
| Bảng 6, mục 9.4 (giao ước mở rộng) | `runs/full_extended`, `runs/gate1_DZ_extended` |
| Mục 9.1, Extract Method (D, Z với engine Extract) | `runs/extract_v5` (nhánh D, Z) |
| Mục 4.2 (precondition, ứng viên), Recall@k mục 9.4 | `ranker_move431.log`, `ranker_move431_extended.log`, `reports/full_original_official.txt` |
| Bảng 0, mục 4.3, 9.9 (P1 đủ 1.099 bài, 3 lần build) | `p1_full3/results.jsonl` (trường `dev_official`) |
| Mục 9.7 (pilot 3 lần) | `runs/pilot_original`, `runs/pilot_extended` |
| Mục 9.10 (không RefactoringMiner trong vòng) | `runs/fair_noRM_original`, `runs/fair_noRM_extended` |
| Mục 9.10 (formatter trước build, 88 bài) | `runs/fmt_original`, `runs/fmt_extended`, danh sách bài `ids_format_fail.txt` |
| Cổng 0 (mục 8.3, 11.1) | `runs/equiv_seq`, `runs/equiv_par` |
| Phụ lục C (sơ bộ) | `runs/extract_v5` (nhánh C, Acand) |
| Bảng 5b, mục 9.3 (đọc tay; đường dẫn từ gốc repo) | `Evidence/MANUAL_REVIEW.md`, `Code/experiments/manual_review_Tuoi_Nguyen.json`, `Code/experiments/manual_review_Nguyen.json`, kết quả `Evidence/MANUAL_REVIEW_SCORE.md` |

Số AS được tính lại từ đầu ra đã lưu bằng `metrics.alignment` hiện hành (hàm `_realign` trong `summarize.py`); bản ghi trên đĩa giữ nguyên.

## Phụ lục B. Tái lập

- Code: `Code/restep_pilot/` (harness, engine Move `engine.py`, engine Extract `engine_extract.py`, các nhánh `arms.py`, metric `metrics.py`, thống kê `stats.py`). Mô tả đầy đủ theo mã nguồn, có trích file:dòng: `Code/DAC_TA_THEO_CODE.md`. Pipeline engine và cách chạy: `Code/ReStep_Engine_Pipeline.md`.
- Script: `Code/restep_work/summarize.py` (bảng tổng hợp), `Code/restep_work/run_v5_*.sh` (các lượt kiểm tra độ vững), `Code/restep_work/manual_review.py` (mẫu đọc tay), `Code/experiments/manual_review_tool.py score --a1 experiments/manual_review_Tuoi_Nguyen.json --a2 experiments/manual_review_Nguyen.json` (κ và Bảng 5b).
- Bản ghi từng instance: `Code/restep_work/runs/*/results.jsonl`. Log build: `Code/restep_work/build_logs/`.
- Kế hoạch và nhật ký thay đổi: `PREREGISTRATION.md`, `Code/restep_work/reports/PLAN_v5_2026-11-24.md`.
- Lệnh chính (chạy từ `Code/`, cần `OPENROUTER_API_KEY` cho các nhánh LLM):

```bash
PY=.venv-linux/bin/python
$PY -m restep_pilot run --name full_original --contract original --ids-file restep_work/ids_full1099.txt \
  --arms A,Acand,B,C,D,Z,CFL,BoN --level build --inner-level rm --budget 3 --max-verify 3 --k 5 --workers 16
$PY -m restep_pilot run --name full_extended --contract extended --ids-file restep_work/move_all431.txt \
  --arms A,Acand,B,C,D,Z,CFL --level build --inner-level rm --budget 3 --max-verify 3
$PY -m restep_pilot run --name fair_noRM_original --contract original --ids-file restep_work/move_all431.txt \
  --arms C,Z --level build --inner-level struct --max-verify 1
RESTEP_POOL=v5x $PY -m restep_pilot run --name extract_v5 --contract original --ids-file restep_work/ids_extract441.txt \
  --arms A,Acand,C,D,Z --extract-engine --level build --inner-level rm --budget 3 --max-verify 3
$PY -m restep_pilot p1 --repeats 3
$PY restep_work/summarize.py > Evidence/SUMMARY.md
```

Chạy lại đúng lệnh thì bỏ qua bài đã xong và thử lại bài lỗi hạ tầng hoặc lỗi API. Muốn build lại thật các bản ghi đã có trong bộ nhớ đệm build, đặt `RESTEP_NO_BUILD_CACHE=1`.

## Phụ lục C. Kết quả sơ bộ: engine Extract với nhánh LLM (chưa đủ tập)

Lượt `extract_v5` chạy C và Acand với engine Extract trên 441 bài Extract Method, nhưng 328/441 lời gọi của mỗi nhánh bị OpenRouter trả lỗi HTTP 400 ("Request path cannot be relayed"), nên mỗi nhánh chỉ có 112 bài có kết quả. 112 bài này là những bài có lời gọi thành công, không phải mẫu ngẫu nhiên. Theo nguyên tắc số liệu (mục 8.1), các số dưới đây không được dùng trong phần kết quả và chỉ để định hướng.

| So sánh (112 bài) | Thành công | +/− | p | AS |
|---|---|---|---|---|
| C (LLM chọn đoạn, engine Extract) vs Acand (LLM có cùng danh sách đoạn, tự viết mã) | 31 so với 18 | +14 / −1 | 0,001 | 13 so với 13 |
| C vs A | 31 so với 23 | +9 / −1 | 0,021 | 13 so với 17 |
| C vs Z (heuristic + engine) | 31 so với 17 | +14 / −0 | 0,0001 | 13 so với 0 |
| C vs BoN | 31 so với 29 | +4 / −2 | 0,69 | 13 so với 17 |

Trên 112 bài này, C đi đường engine ở 39 bài và đường dự phòng ở 74 bài. Hướng của các so sánh gợi ý engine Extract có thể giúp khi LLM quyết định (C > Acand), nhưng không tăng AS, khớp với kết luận ở mục 9.1 rằng ở Extract, quyết định mới là nút thắt. Cần chạy đủ 441 bài trước khi kết luận.

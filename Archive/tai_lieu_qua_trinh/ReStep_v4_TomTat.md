# ReStep v4: tóm tắt ngắn

> Bản rút gọn của `ReStep_v4_Swap-Decide-Execute-Verify-update.md`. Chi tiết (số liệu gốc, lịch, hội nghị, threats) xem ở file đầy đủ.

## 1. Ý tưởng trong một câu

**Để LLM chỉ *quyết định* refactoring (chọn gì), còn việc *viết lại code* giao cho một công cụ tất định (engine), sau đó kiểm tra từng bước.** Đồng thời chứng minh bằng thí nghiệm rằng LLM hỏng chủ yếu ở khâu viết code, không phải ở khâu quyết định.

---

## 2. Vấn đề

Benchmark **SWE-Refactor** có 1.099 bài refactoring Java mức method (Move, Extract, Inline, Rename và tổ hợp). Một bài được tính là đúng nếu code **compile được, qua test, và RefactoringMiner nhận ra đúng loại refactoring**.

| Quan sát (từ paper gốc) | Ý nghĩa |
|---|---|
| Tốt nhất hiện nay: multi-agent GPT-4o-mini đạt **579/1.099 (52,7%)** | Đây là con số cần vượt |
| Simple prompt GPT-4o-mini: **85% số bài trượt là do không compile hoặc không qua test** | LLM hỏng ở việc *viết code*, chưa chắc ở việc *chọn* |
| **Move Method** là điểm yếu nhất: multi-agent chỉ đạt 109/410 | Chỗ có nhiều dư địa cải thiện nhất |
| Qwen2.5-Coder 14B: 101 bài đúng loại refactoring, nhưng chỉ 22 bài compile và qua test | Model nhỏ chọn được nhưng không viết được code |

Có hai hạn chế:
- Câu "lỗi nằm ở thực thi" hiện mới dựa trên phân loại lỗi thủ công, nên còn chủ quan.
- Tách quyết định và thực thi không phải ý tưởng mới (EM-Assist, MM-assist, RefactoringMirror đã làm, nhưng mỗi công cụ chỉ cho một loại refactoring và không chạy trên SWE-Refactor).

---

## 3. Phương pháp cải thiện: ReStep

Ví dụ với bài Move Method: chuyển `A.m()` sang lớp khác.

| Bước | Ai làm | Việc cụ thể |
|---|---|---|
| **1. Liệt kê ứng viên** | Code tất định | Tìm các lớp đích hợp lệ (kiểu tham số, kiểu field, cùng package…) và loại bỏ lớp không chuyển được |
| **2. Quyết định** | **LLM** | Chọn lớp đích (và tên mới nếu cần), trả về một JSON nhỏ, **không viết code** |
| **3. Thực thi** | **Engine** | Tự sinh code: copy `m` sang lớp `B` thành `public static`, thêm import, sửa `A.m` để gọi `B.m(...)` |
| **4. Kiểm tra** | Code tất định | parse → compile → RefactoringMiner. Nếu lỗi thì thử ứng viên tiếp theo (tối đa k vòng) |
| Dự phòng | LLM | Với các loại engine chưa hỗ trợ, LLM tự viết code, nhưng vẫn phải qua cùng các bước kiểm tra |

Vì sao cách này nên tốt hơn: code do engine sinh ra **đúng cú pháp và đúng cấu trúc ngay từ đầu**, nên phần lớn lỗi compile và test mà LLM hay mắc sẽ biến mất. Như vậy model rẻ, thậm chí model 14B, vẫn dùng được.

---

## 4. Cách chứng minh: thí nghiệm hoán đổi

Thay vì phân loại lỗi bằng tay, chạy cùng một bài với 5 cấu hình, mỗi lần chỉ thay **một** yếu tố:

| Nhánh | Ai quyết định | Ai viết code | Vai trò |
|---|---|---|---|
| A | LLM | LLM | Baseline hiện tại |
| B | Developer (đáp án) | LLM | Nếu quyết định đúng sẵn thì LLM có viết đúng không? |
| **C** | **LLM** | **Engine** | **ReStep** |
| D | Developer (đáp án) | Engine | Mức trần của engine |
| Z | Heuristic, không dùng LLM | Engine | Không cần LLM thì đạt được bao nhiêu? |

**Cách đọc kết quả:**
- **B ≈ A** và **C ≫ A** → lỗi nằm ở *thực thi*, và ReStep là cách gỡ (đây là giả thuyết chính).
- **B ≫ A** → lỗi nằm ở *quyết định*, nên trọng tâm chuyển sang cải thiện khâu chọn.
- **Z ≈ C** → metric chính thức gần như không cần LLM. Đây cũng là một phát hiện đáng công bố.

Nhánh B và D dùng đáp án nên **chỉ dùng để chẩn đoán**, không đưa vào so sánh như một phương pháp.

---

## 5. Hai phần bổ trợ (không cần thắng baseline)

- **C0, kiểm toán cổng chấm:** cho code của chính developer chạy qua harness, kiểm tra hình dạng code nào được tính là "Move Method", và đếm số bài *không thể giải* theo đúng yêu cầu của prompt gốc. Mục đích là biết metric thực sự chấp nhận gì trước khi viết engine.
- **C3, metric đồng thuận (Aligned Success):** engine có thể "lách" metric, chẳng hạn chuyển method sang một lớp bất kỳ miễn là compile được. Vì vậy cần đo thêm *quyết định có trùng với developer không* (cùng lớp đích, cùng đoạn code được extract…). Metric này áp được ngay lên mọi kết quả đã công bố mà không tốn lời gọi LLM nào.

---

## 6. Mục tiêu cần đạt

| Mục tiêu | Đối thủ | Ý nghĩa |
|---|---|---|
| ReStep + GPT-4o-mini **≥ 620/1.099** | Multi-agent 579 | Vượt kết quả tốt nhất, có ý nghĩa thống kê |
| Riêng Move **≥ 218/410** | Multi-agent 109 | Gấp đôi ở chỗ yếu nhất |
| Nhánh Z (0 LLM) trên Move **≥ 109/410** | Multi-agent 109 | Ngang multi-agent mà không tốn token nào |
| ReStep + Qwen 14B **≥ 438/1.099** | GPT-4o-mini simple prompt 438 (Qwen 14B gốc: 7) | Model nhỏ open-weight ngang model API |

Tất cả đều là **giả thuyết** cho đến khi chạy xong.

So sánh phải **công bằng**: cùng model và cùng số lời gọi LLM, đồng thời tự chạy thêm baseline "simple prompt + vòng sửa lỗi compiler" (CFL). Đây là đối thủ dễ khiến reviewer hỏi "cần engine để làm gì".

---

## 7. Vì sao hướng này an toàn

| Đóng góp | Cần thắng baseline? |
|---|---|
| C0 Kiểm toán cổng chấm | Không |
| C1 Thí nghiệm hoán đổi | Không, kết quả nào cũng có kết luận |
| C2 Hệ thống ReStep | **Có** |
| C3 Metric đồng thuận | Không |

Ba trên bốn đóng góp vẫn cho ra số liệu báo cáo được ngay cả khi ReStep không vượt 579.

---

## 8. Làm gì trước

1. **12–15/11:** chạy C0 (code developer qua harness, thử các hình dạng Move, đọc mã multi-agent để biết ngân sách lời gọi). Kết quả này quyết định cách viết engine.
2. **16–17/11:** tính metric đồng thuận trên các kết quả đã công bố. Đây là bảng kết quả đầu tiên và không tốn LLM.
3. **21–25/11:** viết engine Move + Rename, chạy nhánh Z và D.
4. **27/11–10/12:** chạy ReStep trên toàn bộ 1.099 bài, cùng các baseline CFL và BoN-V.
5. **08/01/2027:** chọn nơi nộp theo kết quả (EASE hạng A nếu giả thuyết đúng rõ ràng, nếu không thì COMPSAC hạng B).

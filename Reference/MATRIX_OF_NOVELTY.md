# Đối chiếu tính mới (Matrix of Novelty)

Số trong ngoặc vuông là số tài liệu trong tiểu luận. Phân tích đầy đủ ở tiểu luận, mục 2.2 đến 2.9. Nhóm tìm tài liệu có chủ đích, không phải tổng quan hệ thống, nên "chưa có" nghĩa là chưa thấy trong phạm vi đã khảo sát.

## 1. Kế thừa gì, giải quyết giới hạn nào, mới ở đâu

| Công trình | Nhóm kế thừa | Giới hạn | Phần mới của nhóm |
|---|---|---|---|
| SWE-Refactor [1], [arXiv:2602.03712](https://arxiv.org/abs/2602.03712) | 1.099 bài, prompt gốc, tiêu chí RefactoringMiner ∧ build ∧ test | Không báo cáo tỷ lệ lời giải developer qua cổng; không xét giao ước đầu ra có biểu diễn được lựa chọn của developer không | C0: đo 535/1.088 lời giải developer qua cổng, 317/431 bài Move không biểu diễn được, tập 271 bài kiểm chứng được; kiểm toán lỗi bộ đọc đầu ra #{26} [67, 68] |
| MANTRA [2], [arXiv:2503.14340](https://arxiv.org/abs/2503.14340) | Cùng model, cùng loại refactoring, cùng tiêu chí | LLM viết toàn bộ mã, vòng sửa tới 20 lượt; báo cáo thành phần bằng ablation trong một hệ | C1: đổi riêng người viết mã khi thông tin giống nhau; baseline cùng ngân sách ≤ 3 |
| MM-assist [6], [arXiv:2503.20934](https://arxiv.org/abs/2503.20934) | Công thức: lọc ứng viên bằng precondition, LLM xếp hạng, công cụ thực thi | Giả định phép tách có lợi; đo recall của lớp đích, không đo đầu-cuối qua build và test | C1, C2: đo lợi ích của phép tách; chạy đầu-cuối trên SWE-Refactor |
| EM-Assist [4, 5], [arXiv:2401.15298](https://arxiv.org/abs/2401.15298) | Lọc và xếp hạng ứng viên Extract Method | Như trên, cho Extract | Cho thấy ở Extract, khâu quyết định mới là nút thắt |
| RefactoringMirror [3], [arXiv:2411.04444](https://arxiv.org/abs/2411.04444) | Dùng engine để có mã an toàn | LLM viết trước, engine áp lại sau | Engine viết ngay từ đầu; nêu hai phản ví dụ chạy thật của chính engine (nâng field và khởi tạo tĩnh) |
| CodeTaste [11], [arXiv:2603.04177](https://arxiv.org/abs/2603.04177) | Đo mức khớp với lựa chọn của con người | Không tách "chọn khác" với "không được phép khớp" | C3: Aligned Success đặt cạnh phép đo khả năng biểu diễn của giao ước |
| SWE-bench Verified [18], PatchDiff [14], SWE-ABS [15] | Cách đặt vấn đề về oracle | Chủ yếu đo lời giải sai được chấp nhận | Đo chiều ngược lại cho refactoring: lời giải của developer bị từ chối |
| SWE-bench oracle retrieval [24], AgenTracer [31] | Thay một khâu bằng oracle, phát lại phản thực tế | Thay một khâu, hoặc ở mức bước của agent | Thay cả hai khâu theo hai chiều trên cùng bài |

## 2. So sánh theo tính chất

| Công trình | Tách quyết định và thực thi | Đo bằng can thiệp | Kiểm toán oracle | Đo đồng thuận với developer |
|---|---|---|---|---|
| EM-Assist, MM-assist | Có | Không | Không | Recall |
| RefactoringMirror | Áp lại sau khi sinh | Không | Không | Không |
| MANTRA | Không | Không | Không | Đếm ca giống hệt |
| CodeTaste | Không | Một phần | Không | Có |
| Nhóm | Có | Có, hai chiều | Có | Có, mức method |

## 3. Điều nhóm không nhận là mới

- Công thức "LLM xếp hạng ứng viên đã lọc, công cụ thực thi": MM-assist đã làm trước.
- Bộ xếp hạng heuristic cho Move Method: là baseline, dựa trên các dấu hiệu quen thuộc.
- Nhận định rằng test không đủ để bảo đảm hành vi: đã có từ nghiên cứu sửa lỗi tự động.

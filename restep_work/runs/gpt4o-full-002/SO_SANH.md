# KB11: GPT-4o so với gpt-4o-mini

Đạt = RefactoringMiner nhận ra đúng loại và build của benchmark qua. Chỉ tính bài mà cả hai model đều có kết quả hợp lệ ở cả hai nhánh.

## Phạm vi phân tích

GPT-4o có 399/400 lượt chấm hợp lệ. Bài `133` nhánh C bị loại vì build JUnit 5 không tải được dependency sau ba lần thử. Lượt này được giữ trong `results.jsonl` với cờ lỗi hạ tầng và không tính vào số bài trượt.

Bảng ghép cặp dùng 198 bài. Baseline GPT-4o-mini thiếu cả hai nhánh ở bài `133` và thiếu nhánh C ở bài `151`. Vì vậy việc bỏ qua lượt chấm `133/C` của GPT-4o không làm thay đổi tập bài so sánh.

Trên 198 bài chung, nhánh C đạt nhiều hơn A+ ở cả hai model. Với GPT-4o, C đạt 81/198 bài (40,9%) so với 25/198 (12,6%) của A+, tăng 28,3 điểm phần trăm. Với GPT-4o-mini, chênh lệch là 19,2 điểm phần trăm. Kiểm định McNemar ghép cặp trong từng model cho p < 0,0001 ở cả hai lượt.

## Tất cả (198 bài)

| Model | Số bài | A+ đạt | C đạt | C thắng / thua A+ | Chênh C − A+ | McNemar p |
|---|---|---|---|---|---|---|
| gpt-4o-mini | 198 | 36 (18,2%) | 74 (37,4%) | +48 / −10 | +19,2 điểm % | < 0,0001 |
| GPT-4o | 198 | 25 (12,6%) | 81 (40,9%) | +58 / −2 | +28,3 điểm % | < 0,0001 |

Số bài C hơn A+ (thắng trừ thua): gpt-4o-mini +38, GPT-4o +56.

## Chỉ bài mà lời giải của developer đạt

| Model | Số bài | A+ đạt | C đạt | C thắng / thua A+ | Chênh C − A+ | McNemar p |
|---|---|---|---|---|---|---|
| gpt-4o-mini | 113 | 31 (27,4%) | 64 (56,6%) | +42 / −9 | +29,2 điểm % | < 0,0001 |
| GPT-4o | 113 | 25 (22,1%) | 67 (59,3%) | +44 / −2 | +37,2 điểm % | < 0,0001 |

Số bài C hơn A+ (thắng trừ thua): gpt-4o-mini +33, GPT-4o +42.

## Theo dự án (số bài đạt)

| Dự án | Số bài | A+ gpt-4o-mini | C gpt-4o-mini | A+ GPT-4o | C GPT-4o |
|---|---|---|---|---|---|
| checkstyle | 7 | 0 | 0 | 0 | 0 |
| commons-io | 5 | 3 | 3 | 0 | 5 |
| gson | 4 | 0 | 0 | 0 | 0 |
| guava | 108 | 29 | 63 | 22 | 65 |
| hibernate-search | 9 | 3 | 4 | 2 | 5 |
| javaparser | 7 | 1 | 4 | 0 | 4 |
| junit4 | 2 | 0 | 0 | 1 | 2 |
| junit5 | 36 | 0 | 0 | 0 | 0 |
| pmd | 18 | 0 | 0 | 0 | 0 |
| shenyu | 2 | 0 | 0 | 0 | 0 |

## Kiểm tra của GPT-4o

- Bài C dùng đường dự phòng (model tự viết mã): 32
- Bài C trả JSON hỏng, pipeline dùng thứ tự của bộ xếp hạng: 0
- Bài A+ sai định dạng hoặc trả lời không cần refactor: 53

# KB11: llama70b so với gpt-4o-mini

Đạt = RefactoringMiner nhận ra đúng loại và build của benchmark qua. Chỉ tính bài mà cả hai model đều có kết quả hợp lệ ở cả hai nhánh.

CHƯA ĐỦ: llama70b mới có 199/200 bài hợp lệ. Chưa dùng bảng này để kết luận.

## Tất cả (198 bài)

| Model | Số bài | A+ đạt | C đạt | C thắng / thua A+ | Chênh C − A+ | McNemar p |
|---|---|---|---|---|---|---|
| gpt-4o-mini | 198 | 36 (18,2%) | 74 (37,4%) | +48 / −10 | +19,2 điểm % | < 0,0001 |
| llama70b | 198 | 5 (2,5%) | 81 (40,9%) | +77 / −1 | +38,4 điểm % | < 0,0001 |

Số bài C hơn A+ (thắng trừ thua): gpt-4o-mini +38, llama70b +76.

## Chỉ bài mà lời giải của developer đạt

| Model | Số bài | A+ đạt | C đạt | C thắng / thua A+ | Chênh C − A+ | McNemar p |
|---|---|---|---|---|---|---|
| gpt-4o-mini | 113 | 31 (27,4%) | 64 (56,6%) | +42 / −9 | +29,2 điểm % | < 0,0001 |
| llama70b | 113 | 3 (2,7%) | 69 (61,1%) | +67 / −1 | +58,4 điểm % | < 0,0001 |

Số bài C hơn A+ (thắng trừ thua): gpt-4o-mini +33, llama70b +66.

## Theo dự án (số bài đạt)

| Dự án | Số bài | A+ gpt-4o-mini | C gpt-4o-mini | A+ llama70b | C llama70b |
|---|---|---|---|---|---|
| checkstyle | 7 | 0 | 0 | 0 | 0 |
| commons-io | 5 | 3 | 3 | 1 | 5 |
| gson | 4 | 0 | 0 | 0 | 0 |
| guava | 108 | 29 | 63 | 4 | 63 |
| hibernate-search | 9 | 3 | 4 | 0 | 6 |
| javaparser | 7 | 1 | 4 | 0 | 5 |
| junit4 | 2 | 0 | 0 | 0 | 2 |
| junit5 | 36 | 0 | 0 | 0 | 0 |
| pmd | 18 | 0 | 0 | 0 | 0 |
| shenyu | 2 | 0 | 0 | 0 | 0 |

## Kiểm tra của llama70b

- Bài C dùng đường dự phòng (model tự viết mã): 35
- Bài C trả JSON hỏng, pipeline dùng thứ tự của bộ xếp hạng: 0
- Bài A+ sai định dạng hoặc trả lời không cần refactor: 140

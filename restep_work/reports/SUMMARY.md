# ReStep: kết quả (tạo lúc 2026-11-16 13:16 UTC)

Metric chính `official` = RefactoringMiner phát hiện đúng loại ∧ build + test của benchmark qua. `aligned_success` = official ∧ quyết định (file + lớp đích / đoạn extract) khớp developer.
B và D dùng đáp án của developer: chỉ để chẩn đoán, không phải phương pháp.

## Full 1.099, giao ước gốc (BẢNG CHÍNH, so với paper)  (`full_original`)

### Tỷ lệ thành công (official)

| Nhóm | n | A | Acand | B | C | D | Z | CFL |
|---|---|---|---|---|---|---|---|---|
| Extract And Move Method | 142 | 3/142 (2%) | 0/0 | 3/142 (2%) | 3/142 (2%) | 0/0 | 0/0 | 3/142 (2%) |
| Extract Method | 441 | 84/440 (19%) | 0/0 | 25/441 (6%) | 86/439 (20%) | 0/0 | 0/0 | 88/440 (20%) |
| Inline Method | 71 | 9/71 (13%) | 0/0 | 7/71 (10%) | 9/71 (13%) | 0/0 | 0/0 | 9/71 (13%) |
| Move And Inline Method | 14 | 0/14 (0%) | 0/0 | 0/14 (0%) | 0/14 (0%) | 0/0 | 0/0 | 0/14 (0%) |
| Move And Rename Method (cùng file) | 9 | 0/9 (0%) | 0/9 (0%) | 0/9 (0%) | 2/9 (22%) | 0/9 (0%) | 0/9 (0%) | 1/9 (11%) |
| Move And Rename Method (khác file) | 12 | 0/12 (0%) | 2/12 (17%) | 1/11 (9%) | 2/11 (18%) | 5/11 (45%) | 0/12 (0%) | 0/12 (0%) |
| Move Method (cùng file) | 308 | 12/308 (4%) | 62/307 (20%) | 0/308 (0%) | 150/307 (49%) | 0/308 (0%) | 153/307 (50%) | 46/308 (15%) |
| Move Method (khác file) | 102 | 8/102 (8%) | 14/102 (14%) | 18/102 (18%) | 24/102 (24%) | 22/102 (22%) | 44/102 (43%) | 10/102 (10%) |
| **TẤT CẢ** | 1099 | 116/1098 (11%) | 78/430 (18%) | 54/1098 (5%) | 276/1095 (25%) | 27/430 (6%) | 197/430 (46%) | 157/1098 (14%) |

Bị loại: lỗi hạ tầng {'A': 1, 'C': 4, 'CFL': 1, 'D': 1, 'B': 1, 'Acand': 1, 'Z': 1}; lỗi gọi API/khác {}

### So sánh ghép cặp (official)

| So sánh | Ý nghĩa | n cặp | base | new | new+ / new− | Δ | p (McNemar) |
|---|---|---|---|---|---|---|---|
| C vs Acand | H1 engine (cùng thông tin) | 429 | 78 | 178 | +116 / −16 | +0.233 | 0.0000 (Holm 0.0000) |
| Acand vs A | H2 thông tin ứng viên | 430 | 20 | 78 | +70 / −12 | +0.135 | 0.0000 (Holm 0.0000) |
| B vs A | H3 quyết định hoàn hảo (chẩn đoán) | 1097 | 116 | 54 | +32 / −94 | -0.057 | 0.0000 (Holm 0.0000) |
| C vs CFL | H4 vs vòng phản hồi lỗi | 1095 | 157 | 276 | +136 / −17 | +0.109 | 0.0000 (Holm 0.0000) |
| C vs Z | H5 LLM vs heuristic 0-LLM | 429 | 197 | 178 | +17 / −36 | -0.044 | 0.0127 (Holm 0.0127) |
| C vs D | chi phí quyết định của LLM (chẩn đoán) | 429 | 27 | 178 | +157 / −6 | +0.352 | 0.0000 (Holm 0.0000) |
| C vs A | ReStep vs simple prompt | 1095 | 116 | 276 | +169 / −9 | +0.146 | 0.0000 (Holm 0.0000) |

### Như trên, chỉ bài mà code gốc build được (loại nhiễu môi trường)

| So sánh | Ý nghĩa | n cặp | base | new | new+ / new− | Δ | p (McNemar) |
|---|---|---|---|---|---|---|---|
| C vs Acand | H1 engine (cùng thông tin) | 402 | 78 | 178 | +116 / −16 | +0.249 | 0.0000 (Holm 0.0000) |
| Acand vs A | H2 thông tin ứng viên | 403 | 20 | 78 | +70 / −12 | +0.144 | 0.0000 (Holm 0.0000) |
| B vs A | H3 quyết định hoàn hảo (chẩn đoán) | 961 | 113 | 53 | +31 / −91 | -0.062 | 0.0000 (Holm 0.0000) |
| C vs CFL | H4 vs vòng phản hồi lỗi | 960 | 154 | 272 | +135 / −17 | +0.123 | 0.0000 (Holm 0.0000) |
| C vs Z | H5 LLM vs heuristic 0-LLM | 402 | 197 | 178 | +17 / −36 | -0.047 | 0.0127 (Holm 0.0127) |
| C vs D | chi phí quyết định của LLM (chẩn đoán) | 402 | 27 | 178 | +157 / −6 | +0.376 | 0.0000 (Holm 0.0000) |
| C vs A | ReStep vs simple prompt | 960 | 113 | 272 | +168 / −9 | +0.166 | 0.0000 (Holm 0.0000) |

### Aligned Success

| Nhóm | n | A | Acand | B | C | D | Z | CFL |
|---|---|---|---|---|---|---|---|---|
| Extract And Move Method | 142 | 0/142 (0%) | 0/0 | 1/142 (1%) | 0/142 (0%) | 0/0 | 0/0 | 0/142 (0%) |
| Extract Method | 441 | 16/440 (4%) | 0/0 | 6/441 (1%) | 16/439 (4%) | 0/0 | 0/0 | 16/440 (4%) |
| Inline Method | 71 | 0/71 (0%) | 0/0 | 0/71 (0%) | 0/71 (0%) | 0/0 | 0/0 | 0/71 (0%) |
| Move And Inline Method | 14 | 0/14 (0%) | 0/0 | 0/14 (0%) | 0/14 (0%) | 0/0 | 0/0 | 0/14 (0%) |
| Move And Rename Method (cùng file) | 9 | 0/9 (0%) | 0/9 (0%) | 0/9 (0%) | 0/9 (0%) | 0/9 (0%) | 0/9 (0%) | 0/9 (0%) |
| Move And Rename Method (khác file) | 12 | 0/12 (0%) | 0/12 (0%) | 1/11 (9%) | 0/11 (0%) | 5/11 (45%) | 0/12 (0%) | 0/12 (0%) |
| Move Method (cùng file) | 308 | 0/308 (0%) | 0/307 (0%) | 0/308 (0%) | 0/307 (0%) | 0/308 (0%) | 0/307 (0%) | 0/308 (0%) |
| Move Method (khác file) | 102 | 3/102 (3%) | 9/102 (9%) | 17/102 (17%) | 12/102 (12%) | 21/102 (21%) | 5/102 (5%) | 4/102 (4%) |
| **TẤT CẢ** | 1099 | 19/1098 (2%) | 9/430 (2%) | 25/1098 (2%) | 28/1095 (3%) | 26/430 (6%) | 5/430 (1%) | 20/1098 (2%) |

Bị loại: lỗi hạ tầng {'A': 1, 'C': 4, 'CFL': 1, 'D': 1, 'B': 1, 'Acand': 1, 'Z': 1}; lỗi gọi API/khác {}

### Ghép cặp, riêng Move khác file

| So sánh | Ý nghĩa | n cặp | base | new | new+ / new− | Δ | p (McNemar) |
|---|---|---|---|---|---|---|---|
| C vs Acand | H1 engine (cùng thông tin) | 113 | 16 | 26 | +14 / −4 | +0.088 | 0.0309 (Holm 0.0927) |
| Acand vs A | H2 thông tin ứng viên | 114 | 8 | 16 | +14 / −6 | +0.070 | 0.1153 (Holm 0.2306) |
| B vs A | H3 quyết định hoàn hảo (chẩn đoán) | 113 | 8 | 19 | +14 / −3 | +0.097 | 0.0127 (Holm 0.0509) |
| C vs CFL | H4 vs vòng phản hồi lỗi | 113 | 10 | 26 | +22 / −6 | +0.142 | 0.0037 (Holm 0.0186) |
| C vs Z | H5 LLM vs heuristic 0-LLM | 113 | 44 | 26 | +2 / −20 | -0.159 | 0.0001 (Holm 0.0008) |
| C vs D | chi phí quyết định của LLM (chẩn đoán) | 113 | 27 | 26 | +5 / −6 | -0.009 | 1.0000 (Holm 1.0000) |
| C vs A | ReStep vs simple prompt | 113 | 8 | 26 | +24 / −6 | +0.159 | 0.0014 (Holm 0.0086) |

## 431 Move, nhánh không LLM (D, Z), giao ước gốc  (`gate1_DZ_original`)

### Tỷ lệ thành công (official)

| Nhóm | n | D | Z |
|---|---|---|---|
| Move And Rename Method (cùng file) | 9 | 0/9 (0%) | 0/9 (0%) |
| Move And Rename Method (khác file) | 12 | 5/11 (45%) | 0/12 (0%) |
| Move Method (cùng file) | 308 | 0/308 (0%) | 153/301 (51%) |
| Move Method (khác file) | 102 | 22/102 (22%) | 43/102 (42%) |
| **TẤT CẢ** | 431 | 27/430 (6%) | 196/424 (46%) |

Bị loại: lỗi hạ tầng {'Z': 7, 'D': 1}; lỗi gọi API/khác {}

### So sánh ghép cặp (official)

| So sánh | Ý nghĩa | n cặp | base | new | new+ / new− | Δ | p (McNemar) |
|---|---|---|---|---|---|---|---|

### Như trên, chỉ bài mà code gốc build được (loại nhiễu môi trường)

| So sánh | Ý nghĩa | n cặp | base | new | new+ / new− | Δ | p (McNemar) |
|---|---|---|---|---|---|---|---|

### Aligned Success

| Nhóm | n | D | Z |
|---|---|---|---|
| Move And Rename Method (cùng file) | 9 | 0/9 (0%) | 0/9 (0%) |
| Move And Rename Method (khác file) | 12 | 5/11 (45%) | 0/12 (0%) |
| Move Method (cùng file) | 308 | 0/308 (0%) | 0/301 (0%) |
| Move Method (khác file) | 102 | 21/102 (21%) | 5/102 (5%) |
| **TẤT CẢ** | 431 | 26/430 (6%) | 5/424 (1%) |

Bị loại: lỗi hạ tầng {'Z': 7, 'D': 1}; lỗi gọi API/khác {}

## 431 Move, nhánh không LLM (D, Z), giao ước mở rộng  (`gate1_DZ_extended`)

### Tỷ lệ thành công (official)

| Nhóm | n | D | Z |
|---|---|---|---|
| Move And Rename Method (cùng file) | 9 | 1/9 (11%) | 0/9 (0%) |
| Move And Rename Method (khác file) | 12 | 5/11 (45%) | 0/12 (0%) |
| Move Method (cùng file) | 308 | 188/308 (61%) | 156/295 (53%) |
| Move Method (khác file) | 102 | 20/102 (20%) | 45/102 (44%) |
| **TẤT CẢ** | 431 | 214/430 (50%) | 201/418 (48%) |

Bị loại: lỗi hạ tầng {'Z': 13, 'D': 1}; lỗi gọi API/khác {}

### So sánh ghép cặp (official)

| So sánh | Ý nghĩa | n cặp | base | new | new+ / new− | Δ | p (McNemar) |
|---|---|---|---|---|---|---|---|

### Như trên, chỉ bài mà code gốc build được (loại nhiễu môi trường)

| So sánh | Ý nghĩa | n cặp | base | new | new+ / new− | Δ | p (McNemar) |
|---|---|---|---|---|---|---|---|

### Aligned Success

| Nhóm | n | D | Z |
|---|---|---|---|
| Move And Rename Method (cùng file) | 9 | 1/9 (11%) | 0/9 (0%) |
| Move And Rename Method (khác file) | 12 | 5/11 (45%) | 0/12 (0%) |
| Move Method (cùng file) | 308 | 188/308 (61%) | 37/295 (13%) |
| Move Method (khác file) | 102 | 20/102 (20%) | 5/102 (5%) |
| **TẤT CẢ** | 431 | 214/430 (50%) | 42/418 (10%) |

Bị loại: lỗi hạ tầng {'Z': 13, 'D': 1}; lỗi gọi API/khác {}

_Bài mà code gốc build được: 962/1099._

## Chi phí

4539 lời gọi API thật, ≈ $8.99 (gpt-4o-mini, giá 0,15/0,60 USD mỗi 1M token)

## Tham chiếu: số đã công bố (GPT-4o-mini, 1.099)

Simple prompt 438 · RAG 451 · Multi-agent 579 (chỉ 345 kiểm chứng được từ dữ liệu Zenodo; 8 repo thiếu) · Codex 151/200 (tập con riêng).


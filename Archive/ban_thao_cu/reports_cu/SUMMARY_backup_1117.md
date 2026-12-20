# ReStep: kết quả (tạo lúc 2026-11-17 15:43 UTC)

Metric chính `official` = RefactoringMiner phát hiện đúng loại ∧ build + test của benchmark qua. `aligned_success` = official ∧ quyết định (file + lớp đích / đoạn extract) khớp developer.
B và D dùng đáp án của developer: chỉ để chẩn đoán, không phải phương pháp.

## Full 1.099, giao ước gốc (BẢNG CHÍNH, so với paper)  (`full_original`)

### Tỷ lệ thành công (official)

| Nhóm | n | A | Acand | B | C | D | Z | CFL | BoN |
|---|---|---|---|---|---|---|---|---|---|
| Extract And Move Method | 142 | 3/142 (2%) | 0/0 | 3/142 (2%) | 3/142 (2%) | 0/0 | 0/0 | 3/142 (2%) | 7/142 (5%) |
| Extract Method | 441 | 84/440 (19%) | 0/0 | 25/441 (6%) | 86/439 (20%) | 0/0 | 0/0 | 88/440 (20%) | 123/438 (28%) |
| Inline Method | 71 | 9/71 (13%) | 0/0 | 7/71 (10%) | 9/71 (13%) | 0/0 | 0/0 | 9/71 (13%) | 11/70 (16%) |
| Move And Inline Method | 14 | 0/14 (0%) | 0/0 | 0/14 (0%) | 0/14 (0%) | 0/0 | 0/0 | 0/14 (0%) | 0/14 (0%) |
| Move And Rename Method (cùng file) | 9 | 0/9 (0%) | 0/9 (0%) | 0/9 (0%) | 2/9 (22%) | 0/9 (0%) | 0/9 (0%) | 1/9 (11%) | 0/9 (0%) |
| Move And Rename Method (khác file) | 12 | 0/12 (0%) | 2/12 (17%) | 1/11 (9%) | 2/11 (18%) | 5/11 (45%) | 0/12 (0%) | 0/12 (0%) | 3/11 (27%) |
| Move Method (cùng file) | 308 | 12/308 (4%) | 62/307 (20%) | 0/308 (0%) | 150/307 (49%) | 0/308 (0%) | 153/307 (50%) | 46/308 (15%) | 13/307 (4%) |
| Move Method (khác file) | 102 | 8/102 (8%) | 14/102 (14%) | 18/102 (18%) | 24/102 (24%) | 22/102 (22%) | 44/102 (43%) | 10/102 (10%) | 9/101 (9%) |
| **TẤT CẢ** | 1099 | 116/1098 (11%) | 78/430 (18%) | 54/1098 (5%) | 276/1095 (25%) | 27/430 (6%) | 197/430 (46%) | 157/1098 (14%) | 166/1092 (15%) |

Bị loại: lỗi hạ tầng {'A': 1, 'C': 4, 'CFL': 1, 'D': 1, 'B': 1, 'Acand': 1, 'Z': 1, 'BoN': 7}; lỗi gọi API/khác {}

### So sánh ghép cặp (official)

| So sánh | Ý nghĩa | n cặp | base | new | new+ / new− | Δ | p (McNemar) |
|---|---|---|---|---|---|---|---|
| C vs Acand | H1 engine (cùng thông tin) | 429 | 78 | 178 | +116 / −16 | +0.233 | 0.0000 (Holm 0.0000) |
| Acand vs A | H2 thông tin ứng viên | 430 | 20 | 78 | +70 / −12 | +0.135 | 0.0000 (Holm 0.0000) |
| B vs A | H3 quyết định hoàn hảo (chẩn đoán) | 1097 | 116 | 54 | +32 / −94 | -0.057 | 0.0000 (Holm 0.0000) |
| C vs CFL | H4 vs vòng phản hồi lỗi | 1095 | 157 | 276 | +136 / −17 | +0.109 | 0.0000 (Holm 0.0000) |
| C vs BoN | H4 vs best-of-N | 1090 | 165 | 276 | +178 / −67 | +0.102 | 0.0000 (Holm 0.0000) |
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
| C vs BoN | H4 vs best-of-N | 956 | 154 | 272 | +178 / −60 | +0.123 | 0.0000 (Holm 0.0000) |
| C vs Z | H5 LLM vs heuristic 0-LLM | 402 | 197 | 178 | +17 / −36 | -0.047 | 0.0127 (Holm 0.0127) |
| C vs D | chi phí quyết định của LLM (chẩn đoán) | 402 | 27 | 178 | +157 / −6 | +0.376 | 0.0000 (Holm 0.0000) |
| C vs A | ReStep vs simple prompt | 960 | 113 | 272 | +168 / −9 | +0.166 | 0.0000 (Holm 0.0000) |

### Aligned Success

| Nhóm | n | A | Acand | B | C | D | Z | CFL | BoN |
|---|---|---|---|---|---|---|---|---|---|
| Extract And Move Method | 142 | 0/142 (0%) | 0/0 | 1/142 (1%) | 0/142 (0%) | 0/0 | 0/0 | 0/142 (0%) | 0/142 (0%) |
| Extract Method | 441 | 16/440 (4%) | 0/0 | 6/441 (1%) | 16/439 (4%) | 0/0 | 0/0 | 16/440 (4%) | 19/438 (4%) |
| Inline Method | 71 | 0/71 (0%) | 0/0 | 0/71 (0%) | 0/71 (0%) | 0/0 | 0/0 | 0/71 (0%) | 0/70 (0%) |
| Move And Inline Method | 14 | 0/14 (0%) | 0/0 | 0/14 (0%) | 0/14 (0%) | 0/0 | 0/0 | 0/14 (0%) | 0/14 (0%) |
| Move And Rename Method (cùng file) | 9 | 0/9 (0%) | 0/9 (0%) | 0/9 (0%) | 0/9 (0%) | 0/9 (0%) | 0/9 (0%) | 0/9 (0%) | 0/9 (0%) |
| Move And Rename Method (khác file) | 12 | 0/12 (0%) | 0/12 (0%) | 1/11 (9%) | 0/11 (0%) | 5/11 (45%) | 0/12 (0%) | 0/12 (0%) | 0/11 (0%) |
| Move Method (cùng file) | 308 | 0/308 (0%) | 0/307 (0%) | 0/308 (0%) | 0/307 (0%) | 0/308 (0%) | 0/307 (0%) | 0/308 (0%) | 0/307 (0%) |
| Move Method (khác file) | 102 | 3/102 (3%) | 9/102 (9%) | 17/102 (17%) | 12/102 (12%) | 21/102 (21%) | 5/102 (5%) | 4/102 (4%) | 5/101 (5%) |
| **TẤT CẢ** | 1099 | 19/1098 (2%) | 9/430 (2%) | 25/1098 (2%) | 28/1095 (3%) | 26/430 (6%) | 5/430 (1%) | 20/1098 (2%) | 24/1092 (2%) |

Bị loại: lỗi hạ tầng {'A': 1, 'C': 4, 'CFL': 1, 'D': 1, 'B': 1, 'Acand': 1, 'Z': 1, 'BoN': 7}; lỗi gọi API/khác {}

### Ghép cặp, riêng Move khác file

| So sánh | Ý nghĩa | n cặp | base | new | new+ / new− | Δ | p (McNemar) |
|---|---|---|---|---|---|---|---|
| C vs Acand | H1 engine (cùng thông tin) | 113 | 16 | 26 | +14 / −4 | +0.088 | 0.0309 (Holm 0.0927) |
| Acand vs A | H2 thông tin ứng viên | 114 | 8 | 16 | +14 / −6 | +0.070 | 0.1153 (Holm 0.2306) |
| B vs A | H3 quyết định hoàn hảo (chẩn đoán) | 113 | 8 | 19 | +14 / −3 | +0.097 | 0.0127 (Holm 0.0509) |
| C vs CFL | H4 vs vòng phản hồi lỗi | 113 | 10 | 26 | +22 / −6 | +0.142 | 0.0037 (Holm 0.0223) |
| C vs BoN | H4 vs best-of-N | 111 | 12 | 26 | +20 / −6 | +0.126 | 0.0094 (Holm 0.0468) |
| C vs Z | H5 LLM vs heuristic 0-LLM | 113 | 44 | 26 | +2 / −20 | -0.159 | 0.0001 (Holm 0.0010) |
| C vs D | chi phí quyết định của LLM (chẩn đoán) | 113 | 27 | 26 | +5 / −6 | -0.009 | 1.0000 (Holm 1.0000) |
| C vs A | ReStep vs simple prompt | 113 | 8 | 26 | +24 / −6 | +0.159 | 0.0014 (Holm 0.0100) |

## Full 431 Move, giao ước mở rộng (kiểu lồng / cùng file)  (`full_extended`)

### Tỷ lệ thành công (official)

| Nhóm | n | A | Acand | B | C | D | Z | CFL |
|---|---|---|---|---|---|---|---|---|
| Move And Rename Method (cùng file) | 9 | 1/9 (11%) | 1/9 (11%) | 1/9 (11%) | 2/9 (22%) | 1/9 (11%) | 0/9 (0%) | 3/9 (33%) |
| Move And Rename Method (khác file) | 12 | 1/11 (9%) | 0/12 (0%) | 4/11 (36%) | 1/11 (9%) | 5/11 (45%) | 0/12 (0%) | 2/10 (20%) |
| Move Method (cùng file) | 308 | 60/307 (20%) | 146/307 (48%) | 112/308 (36%) | 184/306 (60%) | 188/308 (61%) | 156/306 (51%) | 119/307 (39%) |
| Move Method (khác file) | 102 | 11/102 (11%) | 17/102 (17%) | 19/102 (19%) | 25/102 (25%) | 21/102 (21%) | 45/102 (44%) | 12/102 (12%) |
| **TẤT CẢ** | 431 | 73/429 (17%) | 164/430 (38%) | 136/430 (32%) | 212/428 (50%) | 215/430 (50%) | 201/429 (47%) | 136/428 (32%) |

Bị loại: lỗi hạ tầng {'A': 2, 'C': 3, 'CFL': 3, 'D': 1, 'B': 1, 'Acand': 1, 'Z': 2}; lỗi gọi API/khác {}

### So sánh ghép cặp (official)

| So sánh | Ý nghĩa | n cặp | base | new | new+ / new− | Δ | p (McNemar) |
|---|---|---|---|---|---|---|---|
| C vs Acand | H1 engine (cùng thông tin) | 428 | 164 | 212 | +74 / −26 | +0.112 | 0.0000 (Holm 0.0000) |
| Acand vs A | H2 thông tin ứng viên | 429 | 73 | 164 | +110 / −19 | +0.212 | 0.0000 (Holm 0.0000) |
| B vs A | H3 quyết định hoàn hảo (chẩn đoán) | 428 | 73 | 136 | +94 / −31 | +0.147 | 0.0000 (Holm 0.0000) |
| C vs CFL | H4 vs vòng phản hồi lỗi | 427 | 136 | 212 | +97 / −21 | +0.178 | 0.0000 (Holm 0.0000) |
| C vs Z | H5 LLM vs heuristic 0-LLM | 428 | 201 | 212 | +42 / −31 | +0.026 | 0.2416 (Holm 0.4833) |
| C vs D | chi phí quyết định của LLM (chẩn đoán) | 428 | 215 | 212 | +17 / −20 | -0.007 | 0.7428 (Holm 0.7428) |
| C vs A | ReStep vs simple prompt | 427 | 73 | 212 | +152 / −13 | +0.326 | 0.0000 (Holm 0.0000) |

### Như trên, chỉ bài mà code gốc build được (loại nhiễu môi trường)

| So sánh | Ý nghĩa | n cặp | base | new | new+ / new− | Δ | p (McNemar) |
|---|---|---|---|---|---|---|---|
| C vs Acand | H1 engine (cùng thông tin) | 402 | 164 | 212 | +74 / −26 | +0.119 | 0.0000 (Holm 0.0000) |
| Acand vs A | H2 thông tin ứng viên | 402 | 73 | 164 | +110 / −19 | +0.226 | 0.0000 (Holm 0.0000) |
| B vs A | H3 quyết định hoàn hảo (chẩn đoán) | 401 | 73 | 136 | +94 / −31 | +0.157 | 0.0000 (Holm 0.0000) |
| C vs CFL | H4 vs vòng phản hồi lỗi | 401 | 136 | 212 | +97 / −21 | +0.190 | 0.0000 (Holm 0.0000) |
| C vs Z | H5 LLM vs heuristic 0-LLM | 402 | 201 | 212 | +42 / −31 | +0.027 | 0.2416 (Holm 0.4833) |
| C vs D | chi phí quyết định của LLM (chẩn đoán) | 402 | 215 | 212 | +17 / −20 | -0.007 | 0.7428 (Holm 0.7428) |
| C vs A | ReStep vs simple prompt | 401 | 73 | 212 | +152 / −13 | +0.347 | 0.0000 (Holm 0.0000) |

### Aligned Success

| Nhóm | n | A | Acand | B | C | D | Z | CFL |
|---|---|---|---|---|---|---|---|---|
| Move And Rename Method (cùng file) | 9 | 1/9 (11%) | 1/9 (11%) | 1/9 (11%) | 2/9 (22%) | 1/9 (11%) | 0/9 (0%) | 1/9 (11%) |
| Move And Rename Method (khác file) | 12 | 0/11 (0%) | 0/12 (0%) | 4/11 (36%) | 0/11 (0%) | 5/11 (45%) | 0/12 (0%) | 0/10 (0%) |
| Move Method (cùng file) | 308 | 42/307 (14%) | 105/307 (34%) | 104/308 (34%) | 140/306 (46%) | 188/308 (61%) | 37/306 (12%) | 60/307 (20%) |
| Move Method (khác file) | 102 | 3/102 (3%) | 4/102 (4%) | 19/102 (19%) | 4/102 (4%) | 21/102 (21%) | 5/102 (5%) | 4/102 (4%) |
| **TẤT CẢ** | 431 | 46/429 (11%) | 110/430 (26%) | 128/430 (30%) | 146/428 (34%) | 215/430 (50%) | 42/429 (10%) | 65/428 (15%) |

Bị loại: lỗi hạ tầng {'A': 2, 'C': 3, 'CFL': 3, 'D': 1, 'B': 1, 'Acand': 1, 'Z': 2}; lỗi gọi API/khác {}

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

### rep 1

| Nhóm | n | A | Acand | B | C | D | Z | CFL | BoN |
|---|---|---|---|---|---|---|---|---|---|
| Extract And Move Method | 4 | 0/3 (0%) | 0/0 | 0/4 (0%) | 0/3 (0%) | 0/0 | 0/0 | 1/3 (33%) | 1/3 (33%) |
| Extract Method | 25 | 3/25 (12%) | 0/0 | 4/24 (17%) | 2/24 (8%) | 0/0 | 0/0 | 2/21 (10%) | 4/19 (21%) |
| Inline Method | 3 | 1/3 (33%) | 0/0 | 1/2 (50%) | 1/2 (50%) | 0/0 | 0/0 | 1/2 (50%) | 0/2 (0%) |
| Move Method (cùng file) | 7 | 0/7 (0%) | 0/7 (0%) | 0/7 (0%) | 1/7 (14%) | 0/7 (0%) | 0/7 (0%) | 0/7 (0%) | 0/6 (0%) |
| Move Method (khác file) | 30 | 3/30 (10%) | 5/30 (17%) | 7/28 (25%) | 6/30 (20%) | 7/30 (23%) | 12/30 (40%) | 3/30 (10%) | 5/27 (19%) |
| **TẤT CẢ** | 69 | 7/68 (10%) | 5/37 (14%) | 12/65 (18%) | 10/66 (15%) | 7/37 (19%) | 12/37 (32%) | 7/63 (11%) | 10/57 (18%) |

Bị loại: lỗi hạ tầng {'B': 1, 'BoN': 1}; lỗi gọi API/khác {}

| So sánh | Ý nghĩa | n cặp | base | new | new+ / new− | Δ | p (McNemar) |
|---|---|---|---|---|---|---|---|
| C vs Acand | H1 engine (cùng thông tin) | 37 | 5 | 7 | +5 / −3 | +0.054 | 0.7266 (Holm 1.0000) |
| Acand vs A | H2 thông tin ứng viên | 37 | 3 | 5 | +4 / −2 | +0.054 | 0.6875 (Holm 1.0000) |
| B vs A | H3 quyết định hoàn hảo (chẩn đoán) | 64 | 7 | 12 | +8 / −3 | +0.078 | 0.2266 (Holm 1.0000) |
| C vs CFL | H4 vs vòng phản hồi lỗi | 63 | 7 | 10 | +6 / −3 | +0.048 | 0.5078 (Holm 1.0000) |
| C vs BoN | H4 vs best-of-N | 57 | 10 | 8 | +7 / −9 | -0.035 | 0.8036 (Holm 1.0000) |
| C vs Z | H5 LLM vs heuristic 0-LLM | 37 | 12 | 7 | +1 / −6 | -0.135 | 0.1250 (Holm 1.0000) |
| C vs D | chi phí quyết định của LLM (chẩn đoán) | 37 | 7 | 7 | +1 / −1 | +0.000 | 1.0000 (Holm 1.0000) |
| C vs A | ReStep vs simple prompt | 66 | 6 | 10 | +6 / −2 | +0.061 | 0.2891 (Holm 1.0000) |

### rep 2

_(chưa có dữ liệu cho pilot_original rep 2)_

| So sánh | Ý nghĩa | n cặp | base | new | new+ / new− | Δ | p (McNemar) |
|---|---|---|---|---|---|---|---|

_Bài mà code gốc build được: 962/1099._

## Chi phí

9091 lời gọi API thật, ≈ $19.10 (gpt-4o-mini, giá 0,15/0,60 USD mỗi 1M token)

## Tham chiếu: số đã công bố (GPT-4o-mini, 1.099)

Simple prompt 438 · RAG 451 · Multi-agent 579 (chỉ 345 kiểm chứng được từ dữ liệu Zenodo; 8 repo thiếu) · Codex 151/200 (tập con riêng).


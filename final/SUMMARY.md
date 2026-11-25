# ReStep: kết quả (tạo lúc 2026-11-25 03:20 UTC)

Metric chính `official` = RefactoringMiner phát hiện đúng loại ∧ build + test của benchmark qua. `aligned_success` = official ∧ quyết định (file + lớp đích / đoạn extract) khớp developer.
B và D dùng đáp án của developer: chỉ để chẩn đoán, không phải phương pháp.

## Full 1.099, giao ước gốc (BẢNG CHÍNH, so với paper)  (`full_original`)

### Tỷ lệ thành công (official)

| Nhóm | n | A | Acand | B | C | D | Z | CFL | BoN |
|---|---|---|---|---|---|---|---|---|---|
| Extract And Move Method | 142 | 3/142 (2%) | 0/0 | 3/142 (2%) | 3/142 (2%) | 0/0 | 0/0 | 3/142 (2%) | 7/142 (5%) |
| Extract Method | 441 | 84/440 (19%) | 0/0 | 146/441 (33%) | 86/439 (20%) | 0/0 | 0/0 | 89/440 (20%) | 123/438 (28%) |
| Inline Method | 71 | 9/71 (13%) | 0/0 | 7/71 (10%) | 9/71 (13%) | 0/0 | 0/0 | 9/71 (13%) | 11/70 (16%) |
| Move And Inline Method | 14 | 0/14 (0%) | 0/0 | 0/14 (0%) | 0/14 (0%) | 0/0 | 0/0 | 0/14 (0%) | 0/14 (0%) |
| Move And Rename Method (cùng file) | 9 | 0/9 (0%) | 0/9 (0%) | 0/9 (0%) | 2/9 (22%) | 0/9 (0%) | 0/9 (0%) | 1/9 (11%) | 0/9 (0%) |
| Move And Rename Method (khác file) | 12 | 0/12 (0%) | 2/12 (17%) | 1/11 (9%) | 2/11 (18%) | 5/11 (45%) | 0/12 (0%) | 0/12 (0%) | 3/11 (27%) |
| Move Method (cùng file) | 308 | 12/308 (4%) | 62/307 (20%) | 0/308 (0%) | 150/307 (49%) | 0/308 (0%) | 153/307 (50%) | 46/308 (15%) | 13/307 (4%) |
| Move Method (khác file) | 102 | 8/102 (8%) | 14/102 (14%) | 18/102 (18%) | 24/102 (24%) | 22/102 (22%) | 44/102 (43%) | 10/102 (10%) | 9/101 (9%) |
| **TẤT CẢ** | 1099 | 116/1098 (11%) | 78/430 (18%) | 175/1098 (16%) | 276/1095 (25%) | 27/430 (6%) | 197/430 (46%) | 158/1098 (14%) | 166/1092 (15%) |

Bị loại: lỗi hạ tầng {'A': 1, 'C': 4, 'CFL': 1, 'D': 1, 'B': 1, 'Acand': 1, 'Z': 1, 'BoN': 7}; lỗi gọi API/khác {}

### So sánh ghép cặp (official)

| So sánh | Ý nghĩa | n cặp | base | new | new+ / new− | Δ | p (McNemar) |
|---|---|---|---|---|---|---|---|
| C vs Acand | H1 engine (cùng thông tin) | 429 | 78 | 178 | +116 / −16 | +0.233 | 0.0000 (Holm 0.0000) |
| Acand vs A | H2 thông tin ứng viên | 430 | 20 | 78 | +70 / −12 | +0.135 | 0.0000 (Holm 0.0000) |
| B vs A | H3 quyết định hoàn hảo (chẩn đoán) | 1097 | 116 | 175 | +94 / −35 | +0.054 | 0.0000 (Holm 0.0000) |
| C vs CFL | H4 vs vòng phản hồi lỗi | 1095 | 158 | 276 | +135 / −17 | +0.108 | 0.0000 (Holm 0.0000) |
| C vs BoN | H4 vs best-of-N | 1090 | 165 | 276 | +178 / −67 | +0.102 | 0.0000 (Holm 0.0000) |
| C vs Z | H5 LLM vs heuristic 0-LLM | 429 | 197 | 178 | +17 / −36 | -0.044 | 0.0127 (Holm 0.0127) |
| C vs D | chi phí quyết định của LLM (chẩn đoán) | 429 | 27 | 178 | +157 / −6 | +0.352 | 0.0000 (Holm 0.0000) |
| C vs A | ReStep vs simple prompt | 1095 | 116 | 276 | +169 / −9 | +0.146 | 0.0000 (Holm 0.0000) |

### Như trên, chỉ bài mà code gốc build được (loại nhiễu môi trường)

| So sánh | Ý nghĩa | n cặp | base | new | new+ / new− | Δ | p (McNemar) |
|---|---|---|---|---|---|---|---|
| C vs Acand | H1 engine (cùng thông tin) | 402 | 78 | 178 | +116 / −16 | +0.249 | 0.0000 (Holm 0.0000) |
| Acand vs A | H2 thông tin ứng viên | 403 | 20 | 78 | +70 / −12 | +0.144 | 0.0000 (Holm 0.0000) |
| B vs A | H3 quyết định hoàn hảo (chẩn đoán) | 961 | 113 | 159 | +81 / −35 | +0.048 | 0.0000 (Holm 0.0000) |
| C vs CFL | H4 vs vòng phản hồi lỗi | 960 | 154 | 272 | +135 / −17 | +0.123 | 0.0000 (Holm 0.0000) |
| C vs BoN | H4 vs best-of-N | 956 | 154 | 272 | +178 / −60 | +0.123 | 0.0000 (Holm 0.0000) |
| C vs Z | H5 LLM vs heuristic 0-LLM | 402 | 197 | 178 | +17 / −36 | -0.047 | 0.0127 (Holm 0.0127) |
| C vs D | chi phí quyết định của LLM (chẩn đoán) | 402 | 27 | 178 | +157 / −6 | +0.376 | 0.0000 (Holm 0.0000) |
| C vs A | ReStep vs simple prompt | 960 | 113 | 272 | +168 / −9 | +0.166 | 0.0000 (Holm 0.0000) |

### Aligned Success

| Nhóm | n | A | Acand | B | C | D | Z | CFL | BoN |
|---|---|---|---|---|---|---|---|---|---|
| Extract And Move Method | 142 | 0/142 (0%) | 0/0 | 1/142 (1%) | 0/142 (0%) | 0/0 | 0/0 | 0/142 (0%) | 0/142 (0%) |
| Extract Method | 441 | 37/440 (8%) | 0/0 | 79/441 (18%) | 37/439 (8%) | 0/0 | 0/0 | 40/440 (9%) | 48/438 (11%) |
| Inline Method | 71 | 5/71 (7%) | 0/0 | 4/71 (6%) | 5/71 (7%) | 0/0 | 0/0 | 5/71 (7%) | 5/70 (7%) |
| Move And Inline Method | 14 | 0/14 (0%) | 0/0 | 0/14 (0%) | 0/14 (0%) | 0/0 | 0/0 | 0/14 (0%) | 0/14 (0%) |
| Move And Rename Method (cùng file) | 9 | 0/9 (0%) | 0/9 (0%) | 0/9 (0%) | 0/9 (0%) | 0/9 (0%) | 0/9 (0%) | 0/9 (0%) | 0/9 (0%) |
| Move And Rename Method (khác file) | 12 | 0/12 (0%) | 0/12 (0%) | 1/11 (9%) | 0/11 (0%) | 5/11 (45%) | 0/12 (0%) | 0/12 (0%) | 0/11 (0%) |
| Move Method (cùng file) | 308 | 0/308 (0%) | 0/307 (0%) | 0/308 (0%) | 0/307 (0%) | 0/308 (0%) | 0/307 (0%) | 0/308 (0%) | 0/307 (0%) |
| Move Method (khác file) | 102 | 3/102 (3%) | 9/102 (9%) | 17/102 (17%) | 12/102 (12%) | 21/102 (21%) | 5/102 (5%) | 4/102 (4%) | 5/101 (5%) |
| **TẤT CẢ** | 1099 | 45/1098 (4%) | 9/430 (2%) | 102/1098 (9%) | 54/1095 (5%) | 26/430 (6%) | 5/430 (1%) | 49/1098 (4%) | 58/1092 (5%) |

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

### Ghép cặp, BỎ guava (lệnh build của benchmark có -DskipTests)

| So sánh | Ý nghĩa | n cặp | base | new | new+ / new− | Δ | p (McNemar) |
|---|---|---|---|---|---|---|---|
| C vs Acand | H1 engine (cùng thông tin) | 174 | 8 | 17 | +12 / −3 | +0.052 | 0.0352 (Holm 0.1734) |
| Acand vs A | H2 thông tin ứng viên | 175 | 3 | 8 | +7 / −2 | +0.029 | 0.1797 (Holm 0.5391) |
| B vs A | H3 quyết định hoàn hảo (chẩn đoán) | 797 | 91 | 159 | +87 / −19 | +0.085 | 0.0000 (Holm 0.0000) |
| C vs CFL | H4 vs vòng phản hồi lỗi | 795 | 95 | 106 | +17 / −6 | +0.014 | 0.0347 (Holm 0.1734) |
| C vs BoN | H4 vs best-of-N | 790 | 139 | 106 | +29 / −62 | -0.042 | 0.0007 (Holm 0.0049) |
| C vs Z | H5 LLM vs heuristic 0-LLM | 174 | 14 | 17 | +4 / −1 | +0.017 | 0.3750 (Holm 0.7500) |
| C vs D | chi phí quyết định của LLM (chẩn đoán) | 174 | 14 | 17 | +6 / −3 | +0.017 | 0.5078 (Holm 0.7500) |
| C vs A | ReStep vs simple prompt | 795 | 91 | 106 | +18 / −3 | +0.019 | 0.0015 (Holm 0.0089) |

### Ghép cặp, riêng guava

| So sánh | Ý nghĩa | n cặp | base | new | new+ / new− | Δ | p (McNemar) |
|---|---|---|---|---|---|---|---|
| C vs Acand | H1 engine (cùng thông tin) | 255 | 70 | 161 | +104 / −13 | +0.357 | 0.0000 (Holm 0.0000) |
| Acand vs A | H2 thông tin ứng viên | 255 | 17 | 70 | +63 / −10 | +0.208 | 0.0000 (Holm 0.0000) |
| B vs A | H3 quyết định hoàn hảo (chẩn đoán) | 300 | 25 | 16 | +7 / −16 | -0.030 | 0.0931 (Holm 0.0931) |
| C vs CFL | H4 vs vòng phản hồi lỗi | 300 | 63 | 170 | +118 / −11 | +0.357 | 0.0000 (Holm 0.0000) |
| C vs BoN | H4 vs best-of-N | 300 | 26 | 170 | +149 / −5 | +0.480 | 0.0000 (Holm 0.0000) |
| C vs Z | H5 LLM vs heuristic 0-LLM | 255 | 183 | 161 | +13 / −35 | -0.086 | 0.0021 (Holm 0.0042) |
| C vs D | chi phí quyết định của LLM (chẩn đoán) | 255 | 13 | 161 | +151 / −3 | +0.580 | 0.0000 (Holm 0.0000) |
| C vs A | ReStep vs simple prompt | 300 | 25 | 170 | +151 / −6 | +0.483 | 0.0000 (Holm 0.0000) |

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

## v5: 441 Extract Method, engine Extract (hoán đổi đủ A/Acand/C/D/Z)  (`extract_v5`)

### Tỷ lệ thành công (official)

| Nhóm | n | A | Acand | C | D | Z |
|---|---|---|---|---|---|---|
| Extract Method | 441 | 12/39 (31%) | 18/112 (16%) | 31/112 (28%) | 111/418 (27%) | 129/427 (30%) |
| **TẤT CẢ** | 441 | 12/39 (31%) | 18/112 (16%) | 31/112 (28%) | 111/418 (27%) | 129/427 (30%) |

Bị loại: lỗi hạ tầng {'A': 1, 'Acand': 1, 'C': 1, 'D': 23, 'Z': 14}; lỗi gọi API/khác {'C': 328, 'Acand': 328}

### So sánh ghép cặp (official)

| So sánh | Ý nghĩa | n cặp | base | new | new+ / new− | Δ | p (McNemar) |
|---|---|---|---|---|---|---|---|
| C vs Acand | H1 engine (cùng thông tin) | 112 | 18 | 31 | +14 / −1 | +0.116 | 0.0010 (Holm 0.0039) |
| Acand vs A | H2 thông tin ứng viên | 39 | 12 | 8 | +2 / −6 | -0.103 | 0.2891 (Holm 0.2891) |
| C vs Z | H5 LLM vs heuristic 0-LLM | 112 | 17 | 31 | +14 / −0 | +0.125 | 0.0001 (Holm 0.0006) |
| C vs D | chi phí quyết định của LLM (chẩn đoán) | 110 | 15 | 29 | +16 / −2 | +0.127 | 0.0013 (Holm 0.0039) |
| C vs A | ReStep vs simple prompt | 39 | 12 | 18 | +7 / −1 | +0.154 | 0.0703 (Holm 0.1406) |

### Như trên, chỉ bài mà code gốc build được (loại nhiễu môi trường)

| So sánh | Ý nghĩa | n cặp | base | new | new+ / new− | Δ | p (McNemar) |
|---|---|---|---|---|---|---|---|
| C vs Acand | H1 engine (cùng thông tin) | 99 | 18 | 28 | +11 / −1 | +0.101 | 0.0063 (Holm 0.0190) |
| Acand vs A | H2 thông tin ứng viên | 33 | 12 | 8 | +2 / −6 | -0.121 | 0.2891 (Holm 0.4375) |
| C vs Z | H5 LLM vs heuristic 0-LLM | 99 | 14 | 28 | +14 / −0 | +0.141 | 0.0001 (Holm 0.0006) |
| C vs D | chi phí quyết định của LLM (chẩn đoán) | 98 | 13 | 27 | +16 / −2 | +0.143 | 0.0013 (Holm 0.0052) |
| C vs A | ReStep vs simple prompt | 33 | 12 | 16 | +5 / −1 | +0.121 | 0.2188 (Holm 0.4375) |

### Aligned Success

| Nhóm | n | A | Acand | C | D | Z |
|---|---|---|---|---|---|---|
| Extract Method | 441 | 7/39 (18%) | 13/112 (12%) | 13/112 (12%) | 75/418 (18%) | 11/427 (3%) |
| **TẤT CẢ** | 441 | 7/39 (18%) | 13/112 (12%) | 13/112 (12%) | 75/418 (18%) | 11/427 (3%) |

Bị loại: lỗi hạ tầng {'A': 1, 'Acand': 1, 'C': 1, 'D': 23, 'Z': 14}; lỗi gọi API/khác {'C': 328, 'Acand': 328}

## v5: C và Z KHÔNG dùng RefactoringMiner trong vòng (431 Move, gốc)  (`fair_noRM_original`)

### Tỷ lệ thành công (official)

| Nhóm | n | C | Z |
|---|---|---|---|
| Move And Rename Method (cùng file) | 9 | 2/9 (22%) | 0/9 (0%) |
| Move And Rename Method (khác file) | 12 | 2/11 (18%) | 0/12 (0%) |
| Move Method (cùng file) | 308 | 147/307 (48%) | 153/307 (50%) |
| Move Method (khác file) | 102 | 22/102 (22%) | 23/102 (23%) |
| **TẤT CẢ** | 431 | 173/429 (40%) | 176/430 (41%) |

Bị loại: lỗi hạ tầng {'C': 2, 'Z': 1}; lỗi gọi API/khác {}

### So sánh ghép cặp (official)

| So sánh | Ý nghĩa | n cặp | base | new | new+ / new− | Δ | p (McNemar) |
|---|---|---|---|---|---|---|---|
| C vs Z | H5 LLM vs heuristic 0-LLM | 429 | 176 | 173 | +14 / −17 | -0.007 | 0.7201 (Holm 0.7201) |

### Như trên, chỉ bài mà code gốc build được (loại nhiễu môi trường)

| So sánh | Ý nghĩa | n cặp | base | new | new+ / new− | Δ | p (McNemar) |
|---|---|---|---|---|---|---|---|
| C vs Z | H5 LLM vs heuristic 0-LLM | 402 | 176 | 173 | +14 / −17 | -0.007 | 0.7201 (Holm 0.7201) |

### Aligned Success

| Nhóm | n | C | Z |
|---|---|---|---|
| Move And Rename Method (cùng file) | 9 | 0/9 (0%) | 0/9 (0%) |
| Move And Rename Method (khác file) | 12 | 0/11 (0%) | 0/12 (0%) |
| Move Method (cùng file) | 308 | 0/307 (0%) | 0/307 (0%) |
| Move Method (khác file) | 102 | 12/102 (12%) | 5/102 (5%) |
| **TẤT CẢ** | 431 | 12/429 (3%) | 5/430 (1%) |

Bị loại: lỗi hạ tầng {'C': 2, 'Z': 1}; lỗi gọi API/khác {}

## v5: C và Z KHÔNG dùng RefactoringMiner trong vòng (431 Move, mở rộng)  (`fair_noRM_extended`)

### Tỷ lệ thành công (official)

| Nhóm | n | C | Z |
|---|---|---|---|
| Move And Rename Method (cùng file) | 9 | 2/9 (22%) | 0/9 (0%) |
| Move And Rename Method (khác file) | 12 | 1/11 (9%) | 0/12 (0%) |
| Move Method (cùng file) | 308 | 178/306 (58%) | 156/306 (51%) |
| Move Method (khác file) | 102 | 23/102 (23%) | 24/102 (24%) |
| **TẤT CẢ** | 431 | 204/428 (48%) | 180/429 (42%) |

Bị loại: lỗi hạ tầng {'C': 3, 'Z': 2}; lỗi gọi API/khác {}

### So sánh ghép cặp (official)

| So sánh | Ý nghĩa | n cặp | base | new | new+ / new− | Δ | p (McNemar) |
|---|---|---|---|---|---|---|---|
| C vs Z | H5 LLM vs heuristic 0-LLM | 428 | 180 | 204 | +37 / −13 | +0.056 | 0.0009 (Holm 0.0009) |

### Như trên, chỉ bài mà code gốc build được (loại nhiễu môi trường)

| So sánh | Ý nghĩa | n cặp | base | new | new+ / new− | Δ | p (McNemar) |
|---|---|---|---|---|---|---|---|
| C vs Z | H5 LLM vs heuristic 0-LLM | 402 | 180 | 204 | +37 / −13 | +0.060 | 0.0009 (Holm 0.0009) |

### Aligned Success

| Nhóm | n | C | Z |
|---|---|---|---|
| Move And Rename Method (cùng file) | 9 | 2/9 (22%) | 0/9 (0%) |
| Move And Rename Method (khác file) | 12 | 0/11 (0%) | 0/12 (0%) |
| Move Method (cùng file) | 308 | 135/306 (44%) | 37/306 (12%) |
| Move Method (khác file) | 102 | 4/102 (4%) | 5/102 (5%) |
| **TẤT CẢ** | 431 | 141/428 (33%) | 42/429 (10%) |

Bị loại: lỗi hạ tầng {'C': 3, 'Z': 2}; lỗi gọi API/khác {}

## v5: chạy formatter trước build, 88 bài từng trượt vì định dạng (gốc)  (`fmt_original`)

### Tỷ lệ thành công (official)

| Nhóm | n | A | Acand | B | C | D | Z | CFL | BoN |
|---|---|---|---|---|---|---|---|---|---|
| Extract And Move Method | 4 | 0/4 (0%) | 0/0 | 0/3 (0%) | 0/4 (0%) | 0/0 | 0/0 | 0/4 (0%) | 0/4 (0%) |
| Extract Method | 20 | 5/20 (25%) | 0/0 | 6/20 (30%) | 5/20 (25%) | 0/0 | 0/0 | 5/20 (25%) | 5/20 (25%) |
| Move And Rename Method (cùng file) | 1 | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) |
| Move Method (cùng file) | 63 | 0/62 (0%) | 0/62 (0%) | 0/63 (0%) | 0/63 (0%) | 0/63 (0%) | 0/63 (0%) | 0/62 (0%) | 0/63 (0%) |
| **TẤT CẢ** | 88 | 5/87 (6%) | 0/63 (0%) | 6/87 (7%) | 5/88 (6%) | 0/64 (0%) | 0/64 (0%) | 5/87 (6%) | 5/88 (6%) |

Bị loại: lỗi hạ tầng {'Acand': 1, 'A': 1}; lỗi gọi API/khác {'B': 1, 'CFL': 1}

### So sánh ghép cặp (official)

| So sánh | Ý nghĩa | n cặp | base | new | new+ / new− | Δ | p (McNemar) |
|---|---|---|---|---|---|---|---|
| C vs Acand | H1 engine (cùng thông tin) | 63 | 0 | 0 | +0 / −0 | +0.000 | 1.0000 (Holm 1.0000) |
| Acand vs A | H2 thông tin ứng viên | 62 | 0 | 0 | +0 / −0 | +0.000 | 1.0000 (Holm 1.0000) |
| B vs A | H3 quyết định hoàn hảo (chẩn đoán) | 86 | 5 | 6 | +2 / −1 | +0.012 | 1.0000 (Holm 1.0000) |
| C vs CFL | H4 vs vòng phản hồi lỗi | 87 | 5 | 5 | +0 / −0 | +0.000 | 1.0000 (Holm 1.0000) |
| C vs BoN | H4 vs best-of-N | 88 | 5 | 5 | +0 / −0 | +0.000 | 1.0000 (Holm 1.0000) |
| C vs Z | H5 LLM vs heuristic 0-LLM | 64 | 0 | 0 | +0 / −0 | +0.000 | 1.0000 (Holm 1.0000) |
| C vs D | chi phí quyết định của LLM (chẩn đoán) | 64 | 0 | 0 | +0 / −0 | +0.000 | 1.0000 (Holm 1.0000) |
| C vs A | ReStep vs simple prompt | 87 | 5 | 5 | +0 / −0 | +0.000 | 1.0000 (Holm 1.0000) |

### Như trên, chỉ bài mà code gốc build được (loại nhiễu môi trường)

| So sánh | Ý nghĩa | n cặp | base | new | new+ / new− | Δ | p (McNemar) |
|---|---|---|---|---|---|---|---|
| C vs Acand | H1 engine (cùng thông tin) | 58 | 0 | 0 | +0 / −0 | +0.000 | 1.0000 (Holm 1.0000) |
| Acand vs A | H2 thông tin ứng viên | 57 | 0 | 0 | +0 / −0 | +0.000 | 1.0000 (Holm 1.0000) |
| B vs A | H3 quyết định hoàn hảo (chẩn đoán) | 64 | 1 | 0 | +0 / −1 | -0.016 | 1.0000 (Holm 1.0000) |
| C vs CFL | H4 vs vòng phản hồi lỗi | 64 | 1 | 1 | +0 / −0 | +0.000 | 1.0000 (Holm 1.0000) |
| C vs BoN | H4 vs best-of-N | 65 | 1 | 1 | +0 / −0 | +0.000 | 1.0000 (Holm 1.0000) |
| C vs Z | H5 LLM vs heuristic 0-LLM | 59 | 0 | 0 | +0 / −0 | +0.000 | 1.0000 (Holm 1.0000) |
| C vs D | chi phí quyết định của LLM (chẩn đoán) | 59 | 0 | 0 | +0 / −0 | +0.000 | 1.0000 (Holm 1.0000) |
| C vs A | ReStep vs simple prompt | 64 | 1 | 1 | +0 / −0 | +0.000 | 1.0000 (Holm 1.0000) |

### Aligned Success

| Nhóm | n | A | Acand | B | C | D | Z | CFL | BoN |
|---|---|---|---|---|---|---|---|---|---|
| Extract And Move Method | 4 | 0/4 (0%) | 0/0 | 0/3 (0%) | 0/4 (0%) | 0/0 | 0/0 | 0/4 (0%) | 0/4 (0%) |
| Extract Method | 20 | 2/20 (10%) | 0/0 | 3/20 (15%) | 2/20 (10%) | 0/0 | 0/0 | 2/20 (10%) | 2/20 (10%) |
| Move And Rename Method (cùng file) | 1 | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) |
| Move Method (cùng file) | 63 | 0/62 (0%) | 0/62 (0%) | 0/63 (0%) | 0/63 (0%) | 0/63 (0%) | 0/63 (0%) | 0/62 (0%) | 0/63 (0%) |
| **TẤT CẢ** | 88 | 2/87 (2%) | 0/63 (0%) | 3/87 (3%) | 2/88 (2%) | 0/64 (0%) | 0/64 (0%) | 2/87 (2%) | 2/88 (2%) |

Bị loại: lỗi hạ tầng {'Acand': 1, 'A': 1}; lỗi gọi API/khác {'B': 1, 'CFL': 1}

## v5: chạy formatter trước build, 88 bài từng trượt vì định dạng (mở rộng)  (`fmt_extended`)

### Tỷ lệ thành công (official)

| Nhóm | n | A | Acand | B | C | D | Z | CFL |
|---|---|---|---|---|---|---|---|---|
| Extract And Move Method | 4 | 0/4 (0%) | 0/0 | 0/3 (0%) | 0/4 (0%) | 0/0 | 0/0 | 0/4 (0%) |
| Extract Method | 20 | 5/20 (25%) | 0/0 | 6/20 (30%) | 5/20 (25%) | 0/0 | 0/0 | 5/20 (25%) |
| Move And Rename Method (cùng file) | 1 | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) |
| Move Method (cùng file) | 63 | 0/63 (0%) | 0/61 (0%) | 0/63 (0%) | 0/63 (0%) | 0/63 (0%) | 0/63 (0%) | 0/63 (0%) |
| **TẤT CẢ** | 88 | 5/88 (6%) | 0/62 (0%) | 6/87 (7%) | 5/88 (6%) | 0/64 (0%) | 0/64 (0%) | 5/88 (6%) |

Bị loại: lỗi hạ tầng {'Acand': 2}; lỗi gọi API/khác {'B': 1}

### So sánh ghép cặp (official)

| So sánh | Ý nghĩa | n cặp | base | new | new+ / new− | Δ | p (McNemar) |
|---|---|---|---|---|---|---|---|
| C vs Acand | H1 engine (cùng thông tin) | 62 | 0 | 0 | +0 / −0 | +0.000 | 1.0000 (Holm 1.0000) |
| Acand vs A | H2 thông tin ứng viên | 62 | 0 | 0 | +0 / −0 | +0.000 | 1.0000 (Holm 1.0000) |
| B vs A | H3 quyết định hoàn hảo (chẩn đoán) | 87 | 5 | 6 | +2 / −1 | +0.011 | 1.0000 (Holm 1.0000) |
| C vs CFL | H4 vs vòng phản hồi lỗi | 88 | 5 | 5 | +0 / −0 | +0.000 | 1.0000 (Holm 1.0000) |
| C vs Z | H5 LLM vs heuristic 0-LLM | 64 | 0 | 0 | +0 / −0 | +0.000 | 1.0000 (Holm 1.0000) |
| C vs D | chi phí quyết định của LLM (chẩn đoán) | 64 | 0 | 0 | +0 / −0 | +0.000 | 1.0000 (Holm 1.0000) |
| C vs A | ReStep vs simple prompt | 88 | 5 | 5 | +0 / −0 | +0.000 | 1.0000 (Holm 1.0000) |

### Như trên, chỉ bài mà code gốc build được (loại nhiễu môi trường)

| So sánh | Ý nghĩa | n cặp | base | new | new+ / new− | Δ | p (McNemar) |
|---|---|---|---|---|---|---|---|
| C vs Acand | H1 engine (cùng thông tin) | 57 | 0 | 0 | +0 / −0 | +0.000 | 1.0000 (Holm 1.0000) |
| Acand vs A | H2 thông tin ứng viên | 57 | 0 | 0 | +0 / −0 | +0.000 | 1.0000 (Holm 1.0000) |
| B vs A | H3 quyết định hoàn hảo (chẩn đoán) | 65 | 1 | 0 | +0 / −1 | -0.015 | 1.0000 (Holm 1.0000) |
| C vs CFL | H4 vs vòng phản hồi lỗi | 65 | 1 | 1 | +0 / −0 | +0.000 | 1.0000 (Holm 1.0000) |
| C vs Z | H5 LLM vs heuristic 0-LLM | 59 | 0 | 0 | +0 / −0 | +0.000 | 1.0000 (Holm 1.0000) |
| C vs D | chi phí quyết định của LLM (chẩn đoán) | 59 | 0 | 0 | +0 / −0 | +0.000 | 1.0000 (Holm 1.0000) |
| C vs A | ReStep vs simple prompt | 65 | 1 | 1 | +0 / −0 | +0.000 | 1.0000 (Holm 1.0000) |

### Aligned Success

| Nhóm | n | A | Acand | B | C | D | Z | CFL |
|---|---|---|---|---|---|---|---|---|
| Extract And Move Method | 4 | 0/4 (0%) | 0/0 | 0/3 (0%) | 0/4 (0%) | 0/0 | 0/0 | 0/4 (0%) |
| Extract Method | 20 | 2/20 (10%) | 0/0 | 3/20 (15%) | 2/20 (10%) | 0/0 | 0/0 | 2/20 (10%) |
| Move And Rename Method (cùng file) | 1 | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) | 0/1 (0%) |
| Move Method (cùng file) | 63 | 0/63 (0%) | 0/61 (0%) | 0/63 (0%) | 0/63 (0%) | 0/63 (0%) | 0/63 (0%) | 0/63 (0%) |
| **TẤT CẢ** | 88 | 2/88 (2%) | 0/62 (0%) | 3/87 (3%) | 2/88 (2%) | 0/64 (0%) | 0/64 (0%) | 2/88 (2%) |

Bị loại: lỗi hạ tầng {'Acand': 2}; lỗi gọi API/khác {'B': 1}

### rep 1

| Nhóm | n | A | Acand | B | C | D | Z | CFL | BoN |
|---|---|---|---|---|---|---|---|---|---|
| Extract And Move Method | 37 | 0/37 (0%) | 0/0 | 0/37 (0%) | 0/37 (0%) | 0/0 | 0/0 | 1/37 (3%) | 1/37 (3%) |
| Extract Method | 37 | 6/37 (16%) | 0/0 | 10/37 (27%) | 6/37 (16%) | 0/0 | 0/0 | 6/37 (16%) | 12/37 (32%) |
| Inline Method | 37 | 3/36 (8%) | 0/0 | 3/37 (8%) | 3/36 (8%) | 0/0 | 0/0 | 3/36 (8%) | 3/36 (8%) |
| Move And Inline Method | 4 | 0/4 (0%) | 0/0 | 0/4 (0%) | 0/4 (0%) | 0/0 | 0/0 | 0/4 (0%) | 0/4 (0%) |
| Move And Rename Method (cùng file) | 8 | 1/8 (12%) | 1/7 (14%) | 0/8 (0%) | 2/7 (29%) | 0/8 (0%) | 0/8 (0%) | 1/8 (12%) | 1/8 (12%) |
| Move And Rename Method (khác file) | 3 | 0/3 (0%) | 0/3 (0%) | 0/2 (0%) | 0/2 (0%) | 1/2 (50%) | 0/3 (0%) | 0/2 (0%) | 0/3 (0%) |
| Move Method (cùng file) | 37 | 0/37 (0%) | 3/37 (8%) | 0/37 (0%) | 15/37 (41%) | 0/37 (0%) | 15/37 (41%) | 1/37 (3%) | 1/37 (3%) |
| Move Method (khác file) | 37 | 3/37 (8%) | 5/37 (14%) | 9/36 (25%) | 8/37 (22%) | 9/37 (24%) | 17/37 (46%) | 3/37 (8%) | 6/36 (17%) |
| **TẤT CẢ** | 200 | 13/199 (7%) | 9/84 (11%) | 22/198 (11%) | 34/197 (17%) | 10/84 (12%) | 32/85 (38%) | 15/198 (8%) | 24/198 (12%) |

Bị loại: lỗi hạ tầng {'B': 2, 'BoN': 2, 'A': 1, 'C': 3, 'CFL': 2, 'Acand': 1, 'D': 1}; lỗi gọi API/khác {}

| So sánh | Ý nghĩa | n cặp | base | new | new+ / new− | Δ | p (McNemar) |
|---|---|---|---|---|---|---|---|
| C vs Acand | H1 engine (cùng thông tin) | 83 | 9 | 25 | +19 / −3 | +0.193 | 0.0009 (Holm 0.0044) |
| Acand vs A | H2 thông tin ứng viên | 84 | 4 | 9 | +8 / −3 | +0.060 | 0.2266 (Holm 0.3554) |
| B vs A | H3 quyết định hoàn hảo (chẩn đoán) | 197 | 13 | 22 | +14 / −5 | +0.046 | 0.0636 (Holm 0.2543) |
| C vs CFL | H4 vs vòng phản hồi lỗi | 197 | 15 | 34 | +23 / −4 | +0.096 | 0.0003 (Holm 0.0022) |
| C vs BoN | H4 vs best-of-N | 196 | 24 | 34 | +25 / −15 | +0.051 | 0.1539 (Holm 0.3554) |
| C vs Z | H5 LLM vs heuristic 0-LLM | 83 | 32 | 25 | +4 / −11 | -0.084 | 0.1185 (Holm 0.3554) |
| C vs D | chi phí quyết định của LLM (chẩn đoán) | 83 | 10 | 25 | +17 / −2 | +0.181 | 0.0007 (Holm 0.0044) |
| C vs A | ReStep vs simple prompt | 197 | 13 | 34 | +24 / −3 | +0.107 | 0.0000 (Holm 0.0004) |

### rep 2

| Nhóm | n | A | Acand | B | C | D | Z | CFL | BoN |
|---|---|---|---|---|---|---|---|---|---|
| Extract And Move Method | 37 | 0/37 (0%) | 0/0 | 0/37 (0%) | 0/37 (0%) | 0/0 | 0/0 | 0/37 (0%) | 2/37 (5%) |
| Extract Method | 37 | 7/37 (19%) | 0/0 | 8/37 (22%) | 7/37 (19%) | 0/0 | 0/0 | 8/37 (22%) | 9/37 (24%) |
| Inline Method | 37 | 3/37 (8%) | 0/0 | 4/37 (11%) | 3/37 (8%) | 0/0 | 0/0 | 3/37 (8%) | 5/36 (14%) |
| Move And Inline Method | 4 | 0/4 (0%) | 0/0 | 0/4 (0%) | 0/4 (0%) | 0/0 | 0/0 | 0/4 (0%) | 0/4 (0%) |
| Move And Rename Method (cùng file) | 8 | 0/8 (0%) | 1/8 (12%) | 0/8 (0%) | 2/8 (25%) | 0/8 (0%) | 0/8 (0%) | 1/7 (14%) | 1/8 (12%) |
| Move And Rename Method (khác file) | 3 | 0/3 (0%) | 0/3 (0%) | 1/2 (50%) | 0/2 (0%) | 1/2 (50%) | 0/3 (0%) | 0/2 (0%) | 0/2 (0%) |
| Move Method (cùng file) | 37 | 1/37 (3%) | 5/37 (14%) | 0/37 (0%) | 15/37 (41%) | 0/37 (0%) | 15/37 (41%) | 3/37 (8%) | 3/37 (8%) |
| Move Method (khác file) | 37 | 6/37 (16%) | 7/37 (19%) | 9/37 (24%) | 8/37 (22%) | 9/37 (24%) | 17/37 (46%) | 7/37 (19%) | 6/36 (17%) |
| **TẤT CẢ** | 200 | 17/200 (8%) | 13/85 (15%) | 22/199 (11%) | 35/199 (18%) | 10/84 (12%) | 32/85 (38%) | 22/198 (11%) | 26/197 (13%) |

Bị loại: lỗi hạ tầng {'BoN': 3, 'CFL': 2, 'B': 1, 'C': 1, 'D': 1}; lỗi gọi API/khác {}

| So sánh | Ý nghĩa | n cặp | base | new | new+ / new− | Δ | p (McNemar) |
|---|---|---|---|---|---|---|---|
| C vs Acand | H1 engine (cùng thông tin) | 84 | 13 | 25 | +14 / −2 | +0.143 | 0.0042 (Holm 0.0251) |
| Acand vs A | H2 thông tin ứng viên | 85 | 7 | 13 | +12 / −6 | +0.071 | 0.2379 (Holm 0.5632) |
| B vs A | H3 quyết định hoàn hảo (chẩn đoán) | 199 | 17 | 22 | +13 / −8 | +0.025 | 0.3833 (Holm 0.5632) |
| C vs CFL | H4 vs vòng phản hồi lỗi | 198 | 22 | 35 | +20 / −7 | +0.066 | 0.0192 (Holm 0.0958) |
| C vs BoN | H4 vs best-of-N | 197 | 26 | 35 | +23 / −14 | +0.046 | 0.1877 (Holm 0.5632) |
| C vs Z | H5 LLM vs heuristic 0-LLM | 84 | 32 | 25 | +4 / −11 | -0.083 | 0.1185 (Holm 0.4739) |
| C vs D | chi phí quyết định của LLM (chẩn đoán) | 84 | 10 | 25 | +17 / −2 | +0.179 | 0.0007 (Holm 0.0058) |
| C vs A | ReStep vs simple prompt | 199 | 17 | 35 | +24 / −6 | +0.090 | 0.0014 (Holm 0.0100) |

_Bài mà code gốc build được: 962/1099._

## Chi phí

12607 lời gọi API thật, ≈ $26.85 (gpt-4o-mini, giá 0,15/0,60 USD mỗi 1M token)

_Bản trong `final/` đã bỏ mục "Tham chiếu: số đã công bố" của `summarize.py`: mọi số trong file này là số do nhóm tự chạy và tự chấm._

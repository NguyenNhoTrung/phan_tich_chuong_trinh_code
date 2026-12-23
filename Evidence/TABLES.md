# Bảng số liệu của bài báo, sinh từ dữ liệu từng bài

Tạo bởi `restep_work/make_tables.py` lúc 2026-12-23 15:46 UTC. Không sửa tay file này: sửa dữ liệu hoặc script rồi chạy lại.

Metric `official` = RefactoringMiner đúng loại ∧ build + test của benchmark; AS = official ∧ khớp quyết định của developer. Định nghĩa đếm lấy từ `summarize.py` (cùng nguồn với `Evidence/SUMMARY.md`).

## Bảng 0. Lời giải của developer qua cổng, theo loại

_Nguồn: p1_full3/results.jsonl (dev_official)_

| Nhóm | n | Developer qua | % |
|---|---|---|---|
| Extract Method | 438 | 229 | 52% |
| Move Method, cùng file | 306 | 228 | 75% |
| Move Method, khác file | 101 | 12 | 12% |
| Extract And Move Method | 142 | 5 | 4% |
| Inline Method | 70 | 54 | 77% |
| Move And Rename Method | 17 | 7 | 41% |
| Move And Inline Method | 14 | 0 | 0% |
| **Tổng** | 1.088 | 535 | 49,2% (Wilson 95%: 46,2–52,1%) |

## Bảng 1. Tỷ lệ thành công trên 429 bài Move có đủ các nhánh (427 với giao ước mở rộng)

_Nguồn: full_original, full_extended (rep 0)_

|  | A: LLM–LLM | Acand | B: Dev–LLM | **C: LLM–Engine** | D: Dev–Engine | Z: Heuristic–Engine |
|---|---|---|---|---|---|---|
| S(·), giao ước gốc | 0,046 | 0,181 | 0,044 | 0,415 | 0,063 | 0,458 |
| S(·), giao ước mở rộng | 0,170 | 0,381 | 0,316 | 0,495 | 0,500 | 0,469 |

## Bảng 1 (tiếp). Các đại lượng của thí nghiệm hoán đổi

_Nguồn: Δ của so sánh ghép cặp trên bài Move (McNemar), riêng 1 − S(B) lấy từ Bảng 1_

| Đại lượng | Gốc | Mở rộng | Diễn giải |
|---|---|---|---|
| Lợi ích thông tin ứng viên, S(Acand) − S(A) | +0,135 | +0,212 |  |
| Lợi ích engine khi cùng thông tin, S(C) − S(Acand) | +0,233 | +0,112 |  |
| Lợi ích quyết định hoàn hảo khi LLM tự viết mã, S(B) − S(A) | −0,002 | +0,147 |  |
| Lỗi thực thi thuần của LLM, 1 − S(B) | 0,956 | 0,684 |  |
| Chi phí quyết định của LLM, S(D) − S(C) | −0,352 | +0,007 |  |
| Giá trị LLM so với heuristic, S(C) − S(Z) | −0,044 (p = 0,013) | +0,026 (p = 0,24) |  |

## Bảng 2. Kết quả trên 1.099 bài, cổng strict

_Nguồn: full_original (rep 0)_

| Phương pháp | Thành công | % | Extract | Move | Extract & Move | Inline | Move & Rename | AS |
|---|---|---|---|---|---|---|---|---|
| A: simple prompt (tái lập) | 116 | 10,6 | 84 | 20 | 3 | 9 | 0 | 45 |
| Acand (chỉ Move) | – | – | – | 76 | – | – | 2 | 9 |
| CFL (phản hồi lỗi) | 158 | 14,4 | 89 | 56 | 3 | 9 | 1 | 49 |
| BoN (≤ 3 mẫu) | 166 | 15,2 | 123 | 22 | 7 | 11 | 3 | 58 |
| Z (0-LLM, chỉ Move) | – | – | – | 197 | – | – | 0 | 5 |
| **C: ReStep** | 276 | 25,2 | 86 | 174 | 3 | 9 | 4 | 54 |
| *B: Dev–LLM (chẩn đoán)* | 175 | 15,9 | 146 | 18 | 3 | 7 | 1 | 102 |
| *D: Dev–Engine (chẩn đoán, chỉ Move)* | – | – | – | 22 | – | – | 5 | 26 |

## Bảng 3. So sánh ghép cặp (McNemar chính xác, Holm trên 8 so sánh đã đăng ký)

_Nguồn: full_original (rep 0); hai dòng cuối ngoài đăng ký, p chưa hiệu chỉnh_

| So sánh | n | Thắng / thua | Δ (điểm %) | p (Holm) |
|---|---|---|---|---|
| C vs A | 1.095 | +169 / −9 | +14,6 | < 1e-4 |
| C vs CFL | 1.095 | +135 / −17 | +10,8 | < 1e-4 |
| C vs BoN | 1.090 | +178 / −67 | +10,2 | < 1e-4 |
| C vs Acand (Move) | 429 | +116 / −16 | +23,3 | < 1e-4 |
| Acand vs A (Move) | 430 | +70 / −12 | +13,5 | < 1e-4 |
| C vs Z (Move) | 429 | +17 / −36 | −4,4 | 0,013 |
| BoN vs A (ngoài đăng ký) | 1.092 | +79 / −29 | +4,6 | < 1e-4 |
| CFL vs A (ngoài đăng ký) | 1.098 | +44 / −2 | +3,8 | < 1e-4 |

## Bảng 4. Tách theo vị trí đích của developer (giao ước gốc)

_Nguồn: full_original (rep 0)_

| Nhánh | Không phải Move (668) | Move cùng file (317) | Move khác file (114) |
|---|---|---|---|
| A | 96 (AS 42) | 12 (AS 0) | 8 (AS 3) |
| CFL | 101 (AS 45) | 47 (AS 0) | 10 (AS 4) |
| BoN | 141 (AS 53) | 13 (AS 0) | 12 (AS 5) |
| Acand | – | 62 (AS 0) | 16 (AS 9) |
| Z | – | 153 (AS 0) | 44 (AS 5) |
| **C** | 98 (AS 42) | 152 (AS 0) | 26 (AS 12) |
| D | – | 0 (AS 0) | 27 (AS 26) |
| B | 156 (AS 84) | 0 (AS 0) | 19 (AS 18) |

## Bảng 5. AS trên 1.099 bài, cổng strict

_Nguồn: full_original (rep 0)_

| Phương pháp | Thành công | AS | AS / thành công |
|---|---|---|---|
| A: simple prompt (tái lập) | 116 | 45 | 38,8% |
| CFL | 158 | 49 | 31,0% |
| BoN | 166 | 58 | 34,9% |
| **C: ReStep** | 276 | 54 | 19,6% |
| *B: Dev–LLM (chẩn đoán)* | 175 | 102 | 58,3% |

## Bảng 6. 431 bài Move, giao ước gốc so với giao ước mở rộng

_Nguồn: full_original, full_extended (rep 0), chỉ bài Move_

| Nhánh | Gốc: thành công | Gốc: AS | Mở rộng: thành công | Mở rộng: AS |
|---|---|---|---|---|
| D: Dev–Engine | 27 (6,3%) | 26 | 215 (50,0%) | 215 |
| Z: Heuristic–Engine | 197 (45,8%) | 5 | 201 (46,9%) | 42 |
| **C: ReStep** | 178 (41,5%) | 12 | 212 (49,5%) | 146 |
| Acand: LLM có ứng viên, tự viết mã | 78 (18,1%) | 9 | 164 (38,1%) | 110 |
| B: Dev–LLM | 19 (4,4%) | 18 | 136 (31,6%) | 128 |
| CFL | 57 (13,2%) | 4 | 136 (31,8%) | 65 |
| A: simple prompt | 20 (4,6%) | 3 | 73 (17,0%) | 46 |

## Chi phí: lời gọi LLM mỗi bài (Full 1.099)

_Nguồn: full_original, trường llm_calls_

| Nhánh | Lời gọi LLM / instance | Thành công | Lời gọi / thành công |
|---|---|---|---|
| A | 1,00 | 116 | 9,5 |
| CFL | 1,96 | 158 | 13,7 |
| BoN | 1,99 | 166 | 13,1 |
| **C** | 1,04 | 276 | 4,1 |
| Z, D | 0 | – | 0 |

## Bảng 9. Tỷ lệ thành công chính thức, trung bình (min–max) qua 3 lần chạy (cột giao ước gốc)

_Nguồn: pilot_original rep 0–2_

| Nhánh | Gốc, 200 bài | Mở rộng, 85 bài Move | AS mở rộng (số bài) |
|---|---|---|---|
| A | 7,2% (6,5–8,5) trên 200 bài | _(thiếu dữ liệu)_ | _(thiếu dữ liệu)_ |
| Acand (Move) | 12,6% (10,7–15,3) trên 85 bài | _(thiếu dữ liệu)_ | _(thiếu dữ liệu)_ |
| B | 10,9% (10,6–11,1) trên 199 bài | _(thiếu dữ liệu)_ | _(thiếu dữ liệu)_ |
| CFL | 9,6% (7,6–11,1) trên 200 bài | _(thiếu dữ liệu)_ | _(thiếu dữ liệu)_ |
| BoN | 11,5% (9,1–13,2) trên 198 bài | _(thiếu dữ liệu)_ | _(thiếu dữ liệu)_ |
| **C: ReStep** | 17,0% (16,1–17,6) trên 199 bài | _(thiếu dữ liệu)_ | _(thiếu dữ liệu)_ |
| Z (0-LLM) | 37,6% (37,6–37,6) trên 85 bài | _(thiếu dữ liệu)_ | _(thiếu dữ liệu)_ |
| D (chẩn đoán) | 11,9% (11,9–11,9) trên 84 bài | _(thiếu dữ liệu)_ | _(thiếu dữ liệu)_ |

> Cột mở rộng cần runs/pilot_extended (chưa có trong repo, xem DATA_AVAILABILITY.md).

## Bảng 10. Số lần (trên 3) so sánh ghép cặp có p < 0,05 (cột giao ước gốc)

_Nguồn: pilot_original rep 0–2_

| So sánh | Gốc, official | Mở rộng, official | Mở rộng, AS |
|---|---|---|---|
| C > A | 3/3 (p ≤ 0,0014) | _(thiếu dữ liệu)_ | _(thiếu dữ liệu)_ |
| C > CFL | 3/3 (p ≤ 0,019) | _(thiếu dữ liệu)_ | _(thiếu dữ liệu)_ |
| C > BoN | 1/3 (p ≤ 0,19) | _(thiếu dữ liệu)_ | _(thiếu dữ liệu)_ |
| C > Acand | 3/3 (p ≤ 0,0042) | _(thiếu dữ liệu)_ | _(thiếu dữ liệu)_ |
| C vs Z | Z hơn 1/3 (cả 3 lần cùng chiều Z > C) | _(thiếu dữ liệu)_ | _(thiếu dữ liệu)_ |

> Cột mở rộng cần runs/pilot_extended.

## Bảng 11. Giao ước gốc, tách guava và phần còn lại

_Nguồn: full_original (rep 0)_

|  | A | C (ReStep) | CFL | BoN |
|---|---|---|---|---|
| guava (300) | 25 | 170 | 63 | 26 |
| Không guava (799) | 91 | 106 | 95 | 140 |
| Toàn bộ | 116 | 276 | 158 | 166 |

## Bảng 11 (tiếp). So sánh ghép cặp tách guava

_Nguồn: full_original (rep 0)_

| So sánh ghép cặp | guava | Không guava |
|---|---|---|
| C vs A | +151 / −6 (Δ +48,3, p < 1e-4, n = 300) | +18 / −3 (Δ +1,9, p = 0,0015, n = 795) |
| C vs CFL | +118 / −11 (Δ +35,7, p < 1e-4, n = 300) | +17 / −6 (Δ +1,4, p = 0,035, n = 795) |
| C vs BoN | +149 / −5 (Δ +48,0, p < 1e-4, n = 300) | +29 / −62 (Δ −4,2, p = 0,00071, n = 790) |
| BoN vs A | +12 / −11 (Δ +0,3, p = 1, n = 300) | +67 / −18 (Δ +6,2, p < 1e-4, n = 792) |

## Bảng 11b. Khoảng tin cậy 95% theo cụm dự án

_Nguồn: cluster_bootstrap.run_plan(boot=5000, seed=20261208)_

| So sánh | Δ (điểm %) | p McNemar | CI 95% theo cụm | Số dự án: tăng / giảm | Còn đứng? |
|---|---|---|---|---|---|
| C − A, toàn tập | +14,6 | 2e-39 | [+0,9; +30,9] | 6 / 0 (trên 18) | Có |
| C − CFL, toàn tập | +10,8 | 5e-24 | [+0,6; +22,8] | 5 / 0 (trên 18) | Có |
| C − BoN, toàn tập | +10,2 | 9e-13 | [−7,2; +27,7] | 2 / 7 (trên 18) | **Không** |
| C − A, bỏ guava | +1,9 | 1e-03 | [+0,5; +3,6] | 5 / 0 (trên 17) | Có |
| C − CFL, bỏ guava | +1,4 | 3e-02 | [+0,3; +2,8] | 4 / 0 (trên 17) | Có |
| BoN − C, bỏ guava | +4,2 | 7e-04 | [+1,0; +8,8] | 7 / 1 (trên 17) | Có |
| C − Acand, Move (Δexec, gốc) | +23,3 | 7e-20 | [+1,6; +33,2] | 5 / 0 (trên 11) | Có |
| Acand − A, Move | +13,5 | 4e-11 | [+0,0; +19,3] | 3 / 0 (trên 11) | **Không** |
| C − Z, Move (gốc) | −4,4 | 1e-02 | [−7,5; +5,9] | 2 / 2 (trên 11) | **Không** |
| B − A, Extract | +14,1 | 1e-10 | [+6,3; +22,2] | 12 / 0 (trên 18) | Có |
| C − Acand, Move (mở rộng) | +11,2 | 2e-06 | [+1,3; +15,6] | 4 / 0 (trên 11) | Có |
| C − Z, Move (mở rộng) | +2,6 | 2e-01 | [−1,4; +4,0] | 2 / 1 (trên 11) | **Không** |

## Bảng 12. Giới hạn trên các bài mà lời giải developer qua cổng

_Nguồn: full_original (rep 0) ∩ p1_full3 dev_official_

|  | A | B (chẩn đoán) | C | CFL | BoN |
|---|---|---|---|---|---|
| Developer qua cổng (535) | 102 | 150 | 248 | 143 | 143 |
| Tập kiểm chứng được (271) | 82 | 141 | 89 | 87 | 121 |

## Bảng 9.11a. Số bài thành công chính thức theo ngân sách k, giao ước gốc

_Nguồn: budget_ablation.at_k trên full_original_

| Nhánh | Tập | n | k = 1 | k = 2 | k = 3 |
|---|---|---|---|---|---|
| C | 431 Move | 429 | 176 đến 184 | 176 đến 180 | 178 |
| Z | 431 Move | 430 | 176 | 176 | 197 |
| CFL | 431 Move | 431 | 20 | 52 | 57 |
| C | 1.099 bài | 1.095 | 274 đến 282 | 274 đến 278 | 276 |
| CFL | 1.099 bài | 1.098 | 116 | 151 | 158 |

## Bảng 9.11b. So sánh ghép cặp ở từng k (thắng / thua của C)

_Nguồn: budget_ablation.at_k; Z mở rộng từ gate1_DZ_extended_

| k | C vs CFL, 1.099 bài | C vs Z, Move, giao ước gốc | C vs Z, Move, giao ước mở rộng |
|---|---|---|---|
| 1 | +166 / −8 (n = 1.087, p < 1e-4) | +17 / −17 (n = 421, p = 1) | +42 / −12 (n = 408, p < 1e-4) |
| 2 | +138 / −14 (n = 1.091, p < 1e-4) | +17 / −17 (n = 425, p = 1) | +42 / −12 (n = 413, p < 1e-4) |
| 3 | +135 / −17 (n = 1.095, p < 1e-4) | +17 / −36 (n = 429, p = 0,013) | +42 / −31 (n = 417, p = 0,24) |

> Chưa có BoN: log lượt BoN trên Full không có trong repo (xem bài, mục 9.11).

## Chạy lại hạ tầng (full_original)

_Nguồn: budget_ablation.infra_table_

### Chạy lại hạ tầng, full_original (8792 cặp bài × nhánh)

| Lần chạy cho kết quả hợp lệ đầu tiên | Số cặp |
|---|---|
| 1 | 8379 |
| 2 | 273 |
| 3 | 106 |
| 4 | 17 |
| không hợp lệ sau 3 lần | 17 |

> Không đối chiếu tự động (nhãn hàng khác bài).

## Bảng 13. Số bài đạt theo model (KB11, 198 bài Move)

_Nguồn: kb11_table.main_

### KB11: đổi model (kết quả đo)

Sinh bằng `restep_work/kb11_table.py`. Không sửa tay.

Mẫu 200 bài Move; 198 bài có kết quả hợp lệ ở cả hai nhánh của cả bốn model, từ 46 commit và 10 dự án.
Bị loại: hibernate-search::4c0595551f48dcca939fc3f7d3ea5bcf86dcbe7d_263_274__57_68, junit5::9f6ad01b6d4753a0cb8f6c366371b277d49d035b_93_95__32_34.

Sonnet 5.5 là kết quả thăm dò: câu trả lời tạo ngoài pipeline, không lưu tham số sinh.

#### Tất cả (198 bài)

| Model | A+ | C | C thắng / thua | C − A+ (điểm %) | CI 95% cụm commit | CI 95% cụm dự án | McNemar p |
|---|---|---|---|---|---|---|---|
| gpt-4o-mini | 36 (18,2%) | 74 (37,4%) | +48 / −10 | +19,2 | [+0,9; +37,3] | [+0,0; +28,7] | < 0,0001 |
| GPT-4o | 25 (12,6%) | 81 (40,9%) | +58 / −2 | +28,3 | [+17,0; +38,6] | [+5,1; +41,2] | < 0,0001 |
| Llama 3.3 70B | 5 (2,5%) | 81 (40,9%) | +77 / −1 | +38,4 | [+21,2; +54,7] | [+6,8; +55,2] | < 0,0001 |
| Sonnet 5.5 | 77 (38,9%) | 82 (41,4%) | +26 / −21 | +2,5 | [−5,1; +11,8] | [−0,9; +19,3] | 0,56 |

#### Lời giải của developer đạt (113 bài)

| Model | A+ | C | C thắng / thua | C − A+ (điểm %) | CI 95% cụm commit | CI 95% cụm dự án | McNemar p |
|---|---|---|---|---|---|---|---|
| gpt-4o-mini | 31 (27,4%) | 64 (56,6%) | +42 / −9 | +29,2 | [−3,9; +56,4] | [−25,0; +33,3] | < 0,0001 |
| GPT-4o | 25 (22,1%) | 67 (59,3%) | +44 / −2 | +37,2 | [+25,6; +46,6] | [+25,0; +50,0] | < 0,0001 |
| Llama 3.3 70B | 3 (2,7%) | 69 (61,1%) | +67 / −1 | +58,4 | [+43,5; +76,8] | [+40,0; +66,7] | < 0,0001 |
| Sonnet 5.5 | 73 (64,6%) | 72 (63,7%) | +19 / −20 | −0,9 | [−12,6; +13,3] | [−4,9; +42,9] | 1,00 |

#### guava (108 bài)

| Model | A+ | C | C thắng / thua | C − A+ (điểm %) | CI 95% cụm commit | CI 95% cụm dự án | McNemar p |
|---|---|---|---|---|---|---|---|
| gpt-4o-mini | 29 (26,9%) | 63 (58,3%) | +41 / −7 | +31,5 | [−1,2; +59,8] | – | < 0,0001 |
| GPT-4o | 22 (20,4%) | 65 (60,2%) | +45 / −2 | +39,8 | [+28,7; +51,0] | – | < 0,0001 |
| Llama 3.3 70B | 4 (3,7%) | 63 (58,3%) | +60 / −1 | +54,6 | [+34,9; +75,0] | – | < 0,0001 |
| Sonnet 5.5 | 68 (63,0%) | 66 (61,1%) | +18 / −20 | −1,9 | [−14,0; +12,2] | – | 0,87 |

#### Ngoài guava (90 bài)

| Model | A+ | C | C thắng / thua | C − A+ (điểm %) | CI 95% cụm commit | CI 95% cụm dự án | McNemar p |
|---|---|---|---|---|---|---|---|
| gpt-4o-mini | 7 (7,8%) | 11 (12,2%) | +7 / −3 | +4,4 | [+0,0; +11,7] | [+0,0; +16,2] | 0,34 |
| GPT-4o | 3 (3,3%) | 16 (17,8%) | +13 / −0 | +14,4 | [+5,3; +30,5] | [+2,6; +45,0] | 0,0002 |
| Llama 3.3 70B | 1 (1,1%) | 18 (20,0%) | +17 / −0 | +18,9 | [+7,6; +37,7] | [+3,7; +56,2] | < 0,0001 |
| Sonnet 5.5 | 9 (10,0%) | 16 (17,8%) | +8 / −1 | +7,8 | [+1,0; +18,3] | [+0,0; +26,7] | 0,04 |

#### Chỉ các bài mà bộ đọc đọc được câu trả lời A+

Mỗi model có một tập bài riêng, chọn theo đầu ra của chính nhánh A+, nên không so trực tiếp giữa các model.

| Model (số bài) | A+ | C | C thắng / thua | C − A+ (điểm %) | CI 95% cụm commit | CI 95% cụm dự án | McNemar p |
|---|---|---|---|---|---|---|---|
| gpt-4o-mini (183) | 36 (19,7%) | 70 (38,3%) | +44 / −10 | +18,6 | [+0,0; +37,9] | [−1,4; +28,5] | < 0,0001 |
| GPT-4o (146) | 25 (17,1%) | 65 (44,5%) | +42 / −2 | +27,4 | [+14,3; +37,1] | [+0,0; +36,4] | < 0,0001 |
| Llama 3.3 70B (59) | 5 (8,5%) | 17 (28,8%) | +13 / −1 | +20,3 | [+8,5; +38,0] | [+4,2; +61,3] | 0,0018 |
| Sonnet 5.5 (177) | 77 (43,5%) | 78 (44,1%) | +22 / −21 | +0,6 | [−7,3; +9,3] | [−1,5; +11,1] | 1,00 |

| Model | A+ không đọc được | C đạt trong số đó | Bài C thắng A+ | Trong đó A+ không đọc được |
|---|---|---|---|---|
| gpt-4o-mini | 15/198 | 4 | 48 | 4 |
| GPT-4o | 52/198 | 16 | 58 | 16 |
| Llama 3.3 70B | 139/198 | 64 | 77 | 64 |
| Sonnet 5.5 | 21/198 | 4 | 26 | 4 |

#### Độ nhạy: gpt-4o-mini sau khi chấm lại 7 lượt C

| Model | A+ | C | C thắng / thua | C − A+ (điểm %) | CI 95% cụm commit | CI 95% cụm dự án | McNemar p |
|---|---|---|---|---|---|---|---|
| gpt-4o-mini, chấm lại | 36 (18,2%) | 80 (40,4%) | +51 / −7 | +22,2 | [+4,5; +40,5] | [+3,2; +32,1] | < 0,0001 |

#### So sánh giữa các model trên cùng nhánh (McNemar p, chưa hiệu chỉnh)

| Cặp | A+ | C |
|---|---|---|
| GPT-4o so với gpt-4o-mini | +16 / −27, p 0,13 | +12 / −5, p 0,14 |
| Llama 3.3 70B so với gpt-4o-mini | +1 / −32, p < 0,0001 | +10 / −3, p 0,09 |
| Sonnet 5.5 so với gpt-4o-mini | +52 / −11, p < 0,0001 | +12 / −4, p 0,08 |
| Llama 3.3 70B so với GPT-4o | +5 / −25, p 0,0003 | +4 / −4, p 1,00 |
| Sonnet 5.5 so với GPT-4o | +57 / −5, p < 0,0001 | +5 / −4, p 1,00 |
| Sonnet 5.5 so với Llama 3.3 70B | +74 / −2, p < 0,0001 | +5 / −4, p 1,00 |

#### Số bài qua từng tầng và Aligned Success (198 bài)

| Model | Nhánh | Đọc được | Đúng cấu trúc | RM nhận ra | Build qua | Khớp developer (AS) |
|---|---|---|---|---|---|---|
| gpt-4o-mini | A+ | 183 | 154 | 78 | 36 | 6 |
| gpt-4o-mini | C | 192 | 192 | 174 | 74 | 6 |
| GPT-4o | A+ | 146 | 132 | 51 | 25 | 1 |
| GPT-4o | C | 192 | 192 | 173 | 81 | 8 |
| Llama 3.3 70B | A+ | 59 | 54 | 34 | 5 | 1 |
| Llama 3.3 70B | C | 183 | 182 | 166 | 81 | 8 |
| Sonnet 5.5 | A+ | 177 | 175 | 122 | 77 | 5 |
| Sonnet 5.5 | C | 197 | 179 | 170 | 82 | 8 |

> Không đối chiếu tự động.

## Bảng hoán đổi trên Extract Method (Z, D vs A, B, BoN; mục 9.1)

**THIẾU DỮ LIỆU**: cần `runs/extract_v5` (xem `Evidence/DATA_AVAILABILITY.md`). Không sinh bảng này.

## Bảng không có RefactoringMiner trong vòng (mục 9.10, bảng thứ 2 sau Bảng 12)

**THIẾU DỮ LIỆU**: cần `runs/fair_noRM_original`, `runs/fair_noRM_extended` (xem `Evidence/DATA_AVAILABILITY.md`). Không sinh bảng này.

## Formatter trước build (mục 9.10)

**THIẾU DỮ LIỆU**: cần `runs/fmt_original`, `runs/fmt_extended` (xem `Evidence/DATA_AVAILABILITY.md`). Không sinh bảng này.

## Cột giao ước mở rộng của Bảng 9 và Bảng 10

**THIẾU DỮ LIỆU**: cần `runs/pilot_extended` (xem `Evidence/DATA_AVAILABILITY.md`). Không sinh bảng này.

## Đối chiếu với `Paper/ban_tieng_viet/PAPER_ReStep_final.md`

Mỗi số trong ô của bài phải có trong ô tương ứng do script sinh. Cột p-value không đối chiếu.

- **Bảng 0. Lời giải của developer qua cổng, theo loại**: 9/9 hàng tìm thấy, khớp
- **Bảng 1. Tỷ lệ thành công trên 429 bài Move có đủ các nhánh (427 với giao ước mở rộng)**: 3/3 hàng tìm thấy, khớp
- **Bảng 1 (tiếp). Các đại lượng của thí nghiệm hoán đổi**: 7/7 hàng tìm thấy, khớp
- **Bảng 2. Kết quả trên 1.099 bài, cổng strict**: 9/9 hàng tìm thấy, khớp
- **Bảng 3. So sánh ghép cặp (McNemar chính xác, Holm trên 8 so sánh đã đăng ký)**: 9/9 hàng tìm thấy, khớp
- **Bảng 4. Tách theo vị trí đích của developer (giao ước gốc)**: 9/9 hàng tìm thấy, khớp
- **Bảng 5. AS trên 1.099 bài, cổng strict**: 6/6 hàng tìm thấy, khớp
- **Bảng 6. 431 bài Move, giao ước gốc so với giao ước mở rộng**: 8/8 hàng tìm thấy, khớp
- **Chi phí: lời gọi LLM mỗi bài (Full 1.099)**: 6/6 hàng tìm thấy, khớp
- **Bảng 9. Tỷ lệ thành công chính thức, trung bình (min–max) qua 3 lần chạy (cột giao ước gốc)**: 9/9 hàng tìm thấy, khớp
- **Bảng 10. Số lần (trên 3) so sánh ghép cặp có p < 0,05 (cột giao ước gốc)**: 6/6 hàng tìm thấy, khớp
- **Bảng 11. Giao ước gốc, tách guava và phần còn lại**: 4/4 hàng tìm thấy, khớp
- **Bảng 11 (tiếp). So sánh ghép cặp tách guava**: 5/5 hàng tìm thấy, khớp
- **Bảng 11b. Khoảng tin cậy 95% theo cụm dự án**: 13/13 hàng tìm thấy, khớp
- **Bảng 12. Giới hạn trên các bài mà lời giải developer qua cổng**: 3/3 hàng tìm thấy, khớp
- **Bảng 9.11a. Số bài thành công chính thức theo ngân sách k, giao ước gốc**: 6/6 hàng tìm thấy, khớp
- **Bảng 9.11b. So sánh ghép cặp ở từng k (thắng / thua của C)**: 4/4 hàng tìm thấy, khớp

**Tổng: 0 chỗ lệch.**

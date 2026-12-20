# Khoảng tin cậy theo cụm dự án (bootstrap)

Lấy mẫu lại dự án có hoàn lại, 5000 lần, seed 20261208. Δ = hiệu tỷ lệ thành công official (new − base) trên các cặp có kết quả ở cả hai nhánh. p là McNemar chính xác, coi instance độc lập (như paper). CI cụm chứa 0 nghĩa là kết luận không còn đứng khi tính tương quan theo dự án.

| So sánh | n cặp | base | new | new+ / new− | Δ (điểm %) | p McNemar | CI 95% theo dự án | Số dự án: new hơn / base hơn (trên tổng) | Kết luận còn đứng? |
|---|---|---|---|---|---|---|---|---|---|
| C − A, toàn tập (ReStep vs simple prompt) | 1095 | 116 | 276 | +169 / −9 | +14.6 | 2.2e-39 | [+0.9; +30.9] | 6 / 0 (trên 18) | Có |
| C − CFL, toàn tập | 1095 | 158 | 276 | +135 / −17 | +10.8 | 5.5e-24 | [+0.6; +22.8] | 5 / 0 (trên 18) | Có |
| C − BoN, toàn tập | 1090 | 165 | 276 | +178 / −67 | +10.2 | 8.5e-13 | [-7.2; +27.7] | 2 / 7 (trên 18) | **Không** (CI chứa 0) |
| C − A, bỏ guava | 795 | 91 | 106 | +18 / −3 | +1.9 | 0.0015 | [+0.5; +3.6] | 5 / 0 (trên 17) | Có |
| C − CFL, bỏ guava | 795 | 95 | 106 | +17 / −6 | +1.4 | 0.035 | [+0.3; +2.8] | 4 / 0 (trên 17) | Có |
| BoN − C, bỏ guava | 790 | 106 | 139 | +62 / −29 | +4.2 | 0.00071 | [+1.0; +8.8] | 7 / 1 (trên 17) | Có |
| C − Acand, Move (Δexec, giao ước gốc) | 429 | 78 | 178 | +116 / −16 | +23.3 | 6.7e-20 | [+1.6; +33.2] | 5 / 0 (trên 11) | Có |
| Acand − A, Move (hiệu của danh sách ứng viên) | 430 | 20 | 78 | +70 / −12 | +13.5 | 4.1e-11 | [+0.0; +19.3] | 3 / 0 (trên 11) | **Không** (CI chứa 0) |
| C − Z, Move (LLM vs heuristic) | 429 | 197 | 178 | +17 / −36 | -4.4 | 0.013 | [-7.5; +5.9] | 2 / 2 (trên 11) | **Không** (CI chứa 0) |
| C − Acand, Move bỏ guava | 174 | 8 | 17 | +12 / −3 | +5.2 | 0.035 | [+0.9; +17.6] | 4 / 0 (trên 10) | Có |
| B − A, Extract (quyết định hoàn hảo) | 440 | 84 | 146 | +79 / −17 | +14.1 | 9.9e-11 | [+6.3; +22.2] | 12 / 0 (trên 18) | Có |
| C − Acand, Move, giao ước mở rộng | 428 | 164 | 212 | +74 / −26 | +11.2 | 1.7e-06 | [+1.3; +15.6] | 4 / 0 (trên 11) | Có |
| C − Z, Move, giao ước mở rộng | 428 | 201 | 212 | +42 / −31 | +2.6 | 0.24 | [-1.4; +4.0] | 2 / 1 (trên 11) | **Không** (CI chứa 0) |

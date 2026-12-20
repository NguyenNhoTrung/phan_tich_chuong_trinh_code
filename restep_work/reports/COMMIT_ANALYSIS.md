# Ảnh hưởng của guava và của từng commit

Sinh bằng `restep_work/commit_analysis.py`. Không sửa tay.

## 1. Các bài tập trung ở bao nhiêu commit

| Tập | Số bài | Số commit | Commit lớn nhất (số bài) | 5 commit lớn nhất (% số bài) |
|---|---|---|---|---|
| Toàn bộ | 1099 | 445 | `guava::8689448f` (66) | 21,3% |
| guava | 300 | 23 | `guava::8689448f` (66) | 71,0% |
| Ngoài guava | 799 | 422 | `junit5::926e03c7` (51) | 18,0% |
| Move | 431 | 67 | `guava::8689448f` (66) | 54,3% |
| Move, guava | 255 | 12 | `guava::8689448f` (66) | 80,8% |
| Move, ngoài guava | 176 | 55 | `junit5::926e03c7` (51) | 47,2% |
| Extract Method | 441 | 270 | `commons-lang::5d146cd0` (22) | 16,3% |

## 2. Khoảng tin cậy 95% theo cụm commit

Lấy mẫu lại commit có hoàn lại, 5000 lần, seed 20261220 (đặt lại cho mỗi so sánh). "Trung bình theo commit" cho mỗi commit trọng số bằng nhau.

| So sánh | n cặp | Số commit | Δ (điểm %) | CI 95% cụm commit | Trung bình theo commit | Commit: new hơn / base hơn | CI chứa 0? |
|---|---|---|---|---|---|---|---|
| C − A, toàn tập (ReStep vs simple prompt) | 1095 | 443 | +14,6 | [+4,8; +25,3] | +2,7 | 21 / 5 | Không |
| C − CFL, toàn tập | 1095 | 443 | +10,8 | [+3,6; +18,0] | +1,8 | 19 / 8 | Không |
| C − BoN, toàn tập | 1090 | 438 | +10,2 | [−0,6; +21,8] | −4,6 | 28 / 52 | **Có** |
| C − A, bỏ guava | 795 | 420 | +1,9 | [+0,5; +3,9] | +1,7 | 12 / 3 | Không |
| C − CFL, bỏ guava | 795 | 420 | +1,4 | [−0,1; +3,3] | +1,0 | 11 / 6 | **Có** |
| BoN − C, bỏ guava | 790 | 415 | +4,2 | [+1,5; +7,1] | +5,7 | 48 / 20 | Không |
| C − Acand, Move (Δexec, giao ước gốc) | 429 | 66 | +23,3 | [+4,3; +43,6] | +10,3 | 15 / 3 | Không |
| Acand − A, Move (hiệu của danh sách ứng viên) | 430 | 67 | +13,5 | [+3,8; +25,9] | +5,9 | 11 / 3 | Không |
| C − Z, Move (LLM vs heuristic) | 429 | 66 | −4,4 | [−15,7; +5,1] | +1,0 | 6 / 4 | **Có** |
| C − Acand, Move bỏ guava | 174 | 54 | +5,2 | [+1,3; +12,1] | +9,5 | 8 / 1 | Không |
| B − A, Extract (quyết định hoàn hảo) | 440 | 269 | +14,1 | [+9,0; +19,6] | +15,8 | 58 / 12 | Không |
| C − Acand, Move, giao ước mở rộng | 428 | 66 | +11,2 | [+1,7; +20,9] | +4,9 | 11 / 4 | Không |
| C − Z, Move, giao ước mở rộng | 428 | 66 | +2,6 | [−11,7; +14,7] | −0,6 | 5 / 3 | **Có** |

## 3. Bỏ các commit góp nhiều nhất cho chiều đang thắng (thăm dò)

| So sánh | Δ đủ bài | Bỏ 1 commit | Bỏ 3 commit | Bỏ 5 commit | Số bài bị bỏ (1 / 3 / 5) |
|---|---|---|---|---|---|
| C − A, toàn tập (ReStep vs simple prompt) | +14,6 | +9,5 | +6,2 | +3,7 | 66 / 149 / 206 |
| C − CFL, toàn tập | +10,8 | +7,8 | +4,9 | +2,3 | 66 / 149 / 185 |
| C − BoN, toàn tập | +10,2 | +4,7 | +1,3 | −1,9 | 66 / 134 / 206 |
| C − A, bỏ guava | +1,9 | +1,3 | +0,8 | +0,5 | 7 / 12 / 14 |
| C − CFL, bỏ guava | +1,4 | +0,8 | +0,3 | +0,0 | 7 / 12 / 14 |
| BoN − C, bỏ guava | +4,2 | +3,7 | +3,0 | +2,5 | 12 / 21 / 25 |
| C − Acand, Move (Δexec, giao ước gốc) | +23,3 | +12,4 | +5,8 | +2,2 | 66 / 134 / 156 |
| Acand − A, Move (hiệu của danh sách ứng viên) | +13,5 | +8,2 | +5,8 | +2,1 | 38 / 138 / 192 |
| C − Z, Move (LLM vs heuristic) | −4,4 | +0,0 | +3,7 | +4,0 | 23 / 102 / 107 |
| C − Acand, Move bỏ guava | +5,2 | +4,2 | +2,4 | +1,2 | 7 / 10 / 13 |
| B − A, Extract (quyết định hoàn hảo) | +14,1 | +13,1 | +11,8 | +11,0 | 12 / 18 / 23 |
| C − Acand, Move, giao ước mở rộng | +11,2 | +7,3 | +2,0 | +0,4 | 45 / 134 / 144 |
| C − Z, Move, giao ước mở rộng | +2,6 | −1,3 | −6,6 | −7,8 | 45 / 96 / 122 |

## 4. Bỏ lần lượt từng dự án

| So sánh | Δ đủ bài | Δ nhỏ nhất (bỏ dự án) | Δ lớn nhất (bỏ dự án) | Δ khi bỏ guava |
|---|---|---|---|---|
| C − A, toàn tập (ReStep vs simple prompt) | +14,6 | +1,9 (guava) | +16,5 (pmd) | +1,9 |
| C − CFL, toàn tập | +10,8 | +1,4 (guava) | +12,2 (pmd) | +1,4 |
| C − BoN, toàn tập | +10,2 | −4,2 (guava) | +12,2 (hibernate-search) | −4,2 |
| C − A, bỏ guava | +1,9 | +1,4 (hibernate-search) | +2,2 (pmd) | đã bỏ |
| C − CFL, bỏ guava | +1,4 | +1,0 (hibernate-search) | +1,6 (pmd) | đã bỏ |
| BoN − C, bỏ guava | +4,2 | +3,1 (hibernate-search) | +5,0 (pmd) | đã bỏ |
| C − Acand, Move (Δexec, giao ước gốc) | +23,3 | +5,2 (guava) | +28,4 (junit5) | +5,2 |
| Acand − A, Move (hiệu của danh sách ứng viên) | +13,5 | +2,9 (guava) | +16,4 (junit5) | +2,9 |
| C − Z, Move (LLM vs heuristic) | −4,4 | −5,4 (junit5) | +1,7 (guava) | +1,7 |
| C − Acand, Move bỏ guava | +5,2 | +3,0 (javaparser) | +9,3 (junit5) | đã bỏ |
| B − A, Extract (quyết định hoàn hảo) | +14,1 | +12,1 (commons-io) | +16,1 (pmd) | +14,3 |
| C − Acand, Move, giao ước mở rộng | +11,2 | +4,6 (guava) | +13,6 (junit5) | +4,6 |
| C − Z, Move, giao ước mở rộng | +2,6 | +0,0 (guava) | +3,1 (junit5) | +0,0 |

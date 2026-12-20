# P4b: mọi phương pháp chấm bằng cùng một harness, hai cổng

- **strict**: `compileCommand` của benchmark (build + chạy test; riêng guava lệnh benchmark đã có `-DskipTests`).
- **lenient**: không chạy test, đỏ thì thử lại với style check tắt (Gradle: đúng chuỗi lệnh `compile_experiment.py:40` của paper; Maven: `-DskipTests`, rồi tắt checkstyle/spotless/enforcer/pmd).
- Cả hai cổng đều cần RefactoringMiner phát hiện đúng loại. Số tính trên 1.099 instance (bài không có đầu ra = thất bại, như paper).
- `published`: cờ thành công trong file kết quả Zenodo. `không dựng lại được`: đầu ra agent lưu không đủ để ghép (thiếu mã method trong log, file bị lược `// ...`, thiếu package), tính là thất bại ở cả hai cổng.
- AS = thành công ∧ quyết định khớp developer (Inline chưa có metric nên AS = 0).

| Phương pháp | có đầu ra | published | không dựng lại được | **strict** | lenient | AS strict | AS lenient | chưa chấm (strict/lenient) |
|---|---|---|---|---|---|---|---|---|
| pub:simple_gpt-4o-mini | 876 | 398 | 0 | **191** (17.4%) | 386 (35.1%) | 24 | 34 | 8/9 |
| pub:simple_deepseek-chat | 866 | 415 | 0 | **0** (0.0%) | 0 (0.0%) | 0 | 0 | 866/866 |
| pub:rag_gpt-4o-mini | 702 | 208 | 217 | **44** (4.0%) | 109 (9.9%) | 2 | 6 | 220/219 |
| pub:ma_gpt-4o-mini | 697 | 337 | 185 | **74** (6.7%) | 182 (16.6%) | 8 | 20 | 186/187 |
| pub:agent_gpt-4o | 1087 | 670 | 388 | **104** (9.5%) | 212 (19.3%) | 12 | 23 | 394/395 |
| our:A | 1098 | - | 0 | **116** (10.6%) | 326 (29.7%) | 19 | 37 | 0/10 |
| our:Acand | 430 | - | 0 | **78** (7.1%) | 0 (0.0%) | 9 | 0 | 0/430 |
| our:B | 1098 | - | 0 | **54** (4.9%) | 0 (0.0%) | 24 | 0 | 0/1098 |
| our:C | 1095 | - | 0 | **276** (25.1%) | 497 (45.2%) | 28 | 49 | 0/12 |
| our:CFL | 1098 | - | 0 | **157** (14.3%) | 0 (0.0%) | 20 | 0 | 0/1098 |
| our:Z | 430 | - | 0 | **197** (17.9%) | 0 (0.0%) | 5 | 0 | 0/430 |
| our:D | 430 | - | 0 | **27** (2.5%) | 0 (0.0%) | 26 | 0 | 0/430 |

## Theo loại refactoring (strict / lenient / published)

| Phương pháp | Extract Method | Move Method | Extract And Move Method | Inline Method | Move And Rename Method | Move And Inline Method |
|---|---|---|---|---|---|---|
| pub:simple_gpt-4o-mini | 113 / 263 / 267 | 29 / 37 / 42 | 4 / 30 / 33 | 44 / 55 / 55 | 1 / 1 / 1 | 0 / 0 / 0 |
| pub:simple_deepseek-chat | 0 / 0 / 302 | 0 / 0 / 31 | 0 / 0 / 30 | 0 / 0 / 52 | 0 / 0 / 0 | 0 / 0 / 0 |
| pub:rag_gpt-4o-mini | 42 / 101 / 130 | 0 / 0 / 21 | 0 / 0 / 42 | 2 / 8 / 9 | 0 / 0 / 4 | 0 / 0 / 2 |
| pub:ma_gpt-4o-mini | 63 / 164 / 187 | 0 / 0 / 55 | 0 / 0 / 71 | 11 / 18 / 18 | 0 / 0 / 5 | 0 / 0 / 1 |
| pub:agent_gpt-4o | 76 / 182 / 307 | 7 / 7 / 197 | 0 / 0 / 98 | 21 / 23 / 45 | 0 / 0 / 14 | 0 / 0 / 9 |
| our:A | 84 / 239 / - | 20 / 34 / - | 3 / 31 / - | 9 / 20 / - | 0 / 2 / - | 0 / 0 / - |
| our:Acand | - | 76 / 0 / - | - | - | 2 / 0 / - | - |
| our:B | 25 / 0 / - | 18 / 0 / - | 3 / 0 / - | 7 / 0 / - | 1 / 0 / - | 0 / 0 / - |
| our:C | 86 / 240 / - | 174 / 200 / - | 3 / 31 / - | 9 / 20 / - | 4 / 6 / - | 0 / 0 / - |
| our:CFL | 88 / 0 / - | 56 / 0 / - | 3 / 0 / - | 9 / 0 / - | 1 / 0 / - | 0 / 0 / - |
| our:Z | - | 197 / 0 / - | - | - | 0 / 0 / - | - |
| our:D | - | 22 / 0 / - | - | - | 5 / 0 / - | - |

## Bài paper ghi 'success': qua cổng nào

| Phương pháp | published success | qua strict | qua lenient | không dựng lại được |
|---|---|---|---|---|
| pub:simple_gpt-4o-mini | 398 | 185 | 340 | 0 |
| pub:simple_deepseek-chat | 415 | 0 | 0 | 0 |
| pub:rag_gpt-4o-mini | 208 | 34 | 81 | 15 |
| pub:ma_gpt-4o-mini | 337 | 60 | 130 | 71 |
| pub:agent_gpt-4o | 670 | 86 | 180 | 181 |

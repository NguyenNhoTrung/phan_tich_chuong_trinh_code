# Báo cáo Đọc tay (Manual Review & Inter-Rater Agreement)

- **Người chấm 1:** Tuoi Nguyen (49 mục)
- **Người chấm 2:** Nguyen (51 mục)
- **Số mục (tầng × ca) chấm chung:** 51
- **Đồng thuận thô:** 47/51 (92.2%)
- **Cohen's κ toàn tập:** **0.880** (rất tốt (almost perfect))
- **Theo ca duy nhất:** 43/47 (91.5%), p_e = 0.362, κ = **0.867** (CI 95% bootstrap theo ca, 10000 lần, seed 0: 0.72–0.97)
- **Bỏ ca có KHÔNG_RÕ:** 30/32 (93.8%), κ = 0.862
- **Lớp lỗi (theo ca duy nhất):** 40/47 (85.1%), κ = 0.795

## 1. Thống kê theo tầng

| Tầng | n chung | Đồng thuận | κ | HỢP_LÝ (A1) | HỢP_LÝ (A2) | Cả hai HỢP_LÝ |
|---|---|---|---|---|---|---|
| disagree_ok | 10 | 9/10 (90%) | 0.821 | 2/10 | 3/10 | 2/10 |
| C_win | 10 | 10/10 (100%) | 1.000 | 4/10 | 4/10 | 4/10 |
| agree_fail | 10 | 10/10 (100%) | 1.000 | 7/10 | 7/10 | 7/10 |
| C_loss | 9 | 9/9 (100%) | 1.000 | 7/9 | 7/9 | 7/9 |
| A_fail_move | 10 | 9/10 (90%) | 0.750 | 1/10 | 0/10 | 0/10 |
| inline_mis | 2 | 0/2 (0%) | 0.000 | 0/2 | 2/2 | 0/2 |

## 2. Tỷ lệ HỢP_LÝ trên tầng `disagree_ok` (mục tiêu chính của đọc tay)

- Cả hai người chấm đồng thuận `HỢP_LÝ`: **2/10 (20.0%)** (Wilson 95% CI: 5.7%–51.0%)

## 3. Các ca bất đồng khi chấm độc lập (4 mục)

| Tầng | Instance ID | Tuoi Nguyen | Nguyen |
|---|---|---|---|
| disagree_ok | `javaparser::fa213729c4da1fe0a4e06fbb5360c92a3b7c1267_70_79__644_653` | KHÔNG_RÕ | HỢP_LÝ |
| A_fail_move | `guava::ceee251339806a7c06274708c93ae15cd2c2f05c_862_874__705_717` | HỢP_LÝ | KHÔNG_RÕ |
| inline_mis | `commons-io::a43d2fa2f74211881eaeb4188dfe330f905c8342_49_51__44_46_45_47` | KHÔNG_HỢP_LÝ | HỢP_LÝ |
| inline_mis | `hibernate-search::7340d5e3553f69f655aa71a003f99f5d05abbeec_69_74__60_65_76_80` | KHÔNG_HỢP_LÝ | HỢP_LÝ |

## 4. Phân bố lớp lỗi (theo Tuoi Nguyen)

- `execution_compile`: 9
- `grounding_hallucination`: 8
- `rm_miss_or_mismatch`: 5
- `contract_mismatch`: 4
- `other`: 3
- `execution_test_fail`: 1

## 5. Sau đối chiếu (không dùng để tính κ)

| Người chấm | Tầng | Instance ID | Nhãn độc lập | Nhãn sau đối chiếu |
|---|---|---|---|---|
| Tuoi Nguyen | disagree_ok | `javaparser::fa213729c4da1fe0a4e06fbb5360c92a3b7c1267_70_79__644_653` | KHÔNG_RÕ | HỢP_LÝ |
| Tuoi Nguyen | A_fail_move | `guava::ceee251339806a7c06274708c93ae15cd2c2f05c_862_874__705_717` | HỢP_LÝ | KHÔNG_RÕ |
| Tuoi Nguyen | inline_mis | `commons-io::a43d2fa2f74211881eaeb4188dfe330f905c8342_49_51__44_46_45_47` | KHÔNG_HỢP_LÝ | HỢP_LÝ |
| Tuoi Nguyen | inline_mis | `hibernate-search::7340d5e3553f69f655aa71a003f99f5d05abbeec_69_74__60_65_76_80` | KHÔNG_HỢP_LÝ | HỢP_LÝ |

- Còn bất đồng: 0 mục

| Tầng | n | HỢP_LÝ (A1) | HỢP_LÝ (A2) | Cả hai HỢP_LÝ |
|---|---|---|---|---|
| disagree_ok | 10 | 3/10 | 3/10 | 3/10 |
| C_win | 10 | 4/10 | 4/10 | 4/10 |
| agree_fail | 10 | 7/10 | 7/10 | 7/10 |
| C_loss | 9 | 7/9 | 7/9 | 7/9 |
| A_fail_move | 10 | 0/10 | 0/10 | 0/10 |
| inline_mis | 2 | 2/2 | 2/2 | 2/2 |

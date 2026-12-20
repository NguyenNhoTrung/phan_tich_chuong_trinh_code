# Code: mã nguồn, công cụ và gói tái lập

| Cần | Đọc |
|---|---|
| Cài đặt | [`INSTALL.md`](INSTALL.md) |
| Tái lập: ví dụ nhỏ, phát lại từ dữ liệu đã lưu, chạy trực tiếp | [`REPRODUCE.md`](REPRODUCE.md) |
| Lệnh chi tiết của từng cổng thí nghiệm | [`RUNBOOK.md`](RUNBOOK.md) |
| Đối chiếu mô tả phương pháp với mã (`file:dòng`) | [`DAC_TA_THEO_CODE.md`](DAC_TA_THEO_CODE.md) |
| Pipeline engine | [`ReStep_Engine_Pipeline.md`](ReStep_Engine_Pipeline.md) |

Mọi lệnh chạy từ thư mục `Code/`.

## 1. Gói chính: `restep_pilot/` (harness, engine, thống kê)

| Tệp | Vai trò |
|---|---|
| `harness.py` | Cổng chấm: ghép đầu ra → RefactoringMiner → build + test; phân loại lỗi hạ tầng, chạy lại ≤ 3 lần |
| `engine.py` | Engine Move tất định (static-delegate) |
| `engine_extract.py`, `engine_ei.py` | Engine Extract / Extract-and-Inline |
| `arms.py` | Định nghĩa 8 nhánh A, Acand, B, C, D, Z, CFL, BoN |
| `llm.py`, `models.py`, `check_model.py` | Gọi model, bảng model (giá/endpoint), kiểm tra endpoint phục vụ đúng model |
| `prompts.py` | Dựng prompt theo loại refactoring (kể cả dạng dựng lại cho 37,8% instance thiếu prompt) |
| `metrics.py` | `official`, `aligned_success` (AS v2 cho Extract/Inline) |
| `stats.py` | McNemar chính xác, Holm, Wilson |
| `stopping.py` | Tiêu chí dừng S1/S2 (ngân sách, INFRA, đổi model giữa chừng) |
| `sampling.py`, `repo.py`, `jsrc.py`, `config.py`, `bench.py`, `prewarm.py` | Lấy mẫu phân tầng, thao tác repo/worktree, JDK/Maven, nạp benchmark, build trước |
| `cli.py`, `__main__.py` | Giao diện dòng lệnh (`python -m restep_pilot …`) |
| `tests/` | 4 bộ test offline (`test_offline`, `test_contract`, `test_models`, `test_stopping`) |

## 2. Thực nghiệm và phân tích: `restep_work/`

- `runs/<tên lượt>/results.jsonl` — bản ghi từng-instance (xem [`../Evidence/DATA_AVAILABILITY.md`](../Evidence/DATA_AVAILABILITY.md)).
- `summarize.py` — sinh mọi bảng tỷ lệ/so sánh (→ `../Evidence/SUMMARY.md`).
- `cluster_bootstrap.py` — khoảng tin cậy theo cụm dự án (mục 9.8/11.4). **Chỉ dùng thư viện chuẩn.**
- `commit_analysis.py`: ảnh hưởng của guava và của từng commit (tiểu luận 5.8.9), chỉ dùng thư viện chuẩn.
- `make_tables.py`: sinh mọi bảng và đối chiếu từng ô với bài tiếng Việt.
- `kb11_table.py`: bảng đo được của thí nghiệm đa model (mục 9.12), chỉ dùng thư viện chuẩn.
- `kb7_table.py`, `run_kb7_models.sh`: mã chạy đa model qua pipeline, không dùng cho kết quả nào trong bài.
- `budget_ablation.py` — ngân sách vòng lặp k = 1, 2, 3 (mục 9.11).
- `replay_stops.py` — phát lại tiêu chí dừng trên log đã lưu.
- `run_*.sh` — kịch bản chạy từng cổng; `setup_linux.sh` — cài JDK/Maven + clone 18 repo.
- `ids_*.txt` — danh sách instance của từng cổng/mẫu.

## 3. Khác

- `replay.sh`: tính lại bốn báo cáo thống kê và so với bản trong repo.
- `experiments/phan_vi_du_field_lift.py`: phản ví dụ của engine Move (tiểu luận 4.6.3).
- `experiments/manual_review_*`: công cụ, nhãn và điểm đọc tay.
- `de_bai_200_bai.zip`: 400 đề gửi cho model khác trong KB11.
- Baseline: CFL và BoN do nhóm tự cài, nằm trong `restep_pilot/arms.py`. Simple prompt lấy từ SWE-Refactor (Zenodo v4).

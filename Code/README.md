# Code — mã nguồn ReStep

Toàn bộ mã nằm trong `research_reasoning/`; thư mục này là **bản đồ** để người đọc định vị
nhanh, không nhân bản mã (tránh hai phiên bản lệch nhau). Cách chạy đầy đủ: [`../RUNBOOK.md`](../RUNBOOK.md).
Đối chiếu mô tả phương pháp ↔ mã: [`../final/DAC_TA_THEO_CODE.md`](../final/DAC_TA_THEO_CODE.md).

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

- `runs/<tên lượt>/results.jsonl` — bản ghi từng-instance (xem [`../final/DATA_AVAILABILITY.md`](../final/DATA_AVAILABILITY.md)).
- `summarize.py` — sinh mọi bảng tỷ lệ/so sánh (→ `../final/SUMMARY.md`).
- `cluster_bootstrap.py` — khoảng tin cậy theo cụm dự án (mục 9.8/11.4). **Chỉ dùng thư viện chuẩn.**
- `kb11_table.py`: bảng đo được của thí nghiệm đa model (mục 9.12), chỉ dùng thư viện chuẩn.
- `kb7_table.py`, `run_kb7_models.sh`: mã chạy đa model trên đủ 431 và 1.099 bài, chưa chạy.
- `budget_ablation.py` — ngân sách vòng lặp k = 1, 2, 3 (mục 9.11).
- `replay_stops.py` — phát lại tiêu chí dừng trên log đã lưu.
- `run_*.sh` — kịch bản chạy từng cổng; `setup_linux.sh` — cài JDK/Maven + clone 18 repo.
- `ids_*.txt` — danh sách instance của từng cổng/mẫu.

## 3. Dữ liệu benchmark: `data/SWE-Refactor_paper/`

Bản sao mã + kết quả công bố của SWE-Refactor (để đối chiếu, không chạy lại). *Lưu ý:* thư mục
`data/` nằm trong `.gitignore` (dữ liệu nặng, tải lại từ nguồn Zenodo của benchmark — xem
tài liệu [1] trong danh mục).

## 4. Chạy nhanh

```bash
# từ research_reasoning/
bash restep_work/setup_linux.sh          # JDK 8/11/17/21 + Maven + clone 18 repo (một lần)
uv venv .venv-linux && uv pip install -p .venv-linux scipy pytest
.venv-linux/bin/python -m pytest -q restep_pilot/tests   # 20 test offline

# tái tạo thống kê theo cụm mà không cần build Java / gọi LLM:
python3 restep_work/cluster_bootstrap.py
```

Chi tiết các cổng (prewarm → Cổng 0–3 → KB7 đa model) và biến môi trường: [`../RUNBOOK.md`](../RUNBOOK.md).

# Tính sẵn có của dữ liệu và tái lập (Data Availability)

Tài liệu này liệt kê **chính xác** dữ liệu từng-instance nào có trong repo và dữ liệu nào
còn ở ngoài repo (phải khôi phục trước khi công bố artifact / nộp Zenodo). Mục đích là trả
lời trực tiếp nhận xét của giảng viên: *"một số lượt chạy được dẫn nhưng không có trong zip"*.

Mọi con số trong bài báo (`final/PAPER_ReStep_final.md`) và trong `final/SUMMARY.md` được
sinh từ `restep_work/runs/<tên lượt>/results.jsonl` bằng:

- `restep_work/summarize.py` — mọi bảng tỷ lệ thành công và so sánh ghép cặp (McNemar/Holm/Wilson).
- `restep_work/cluster_bootstrap.py` — khoảng tin cậy theo cụm dự án (mục 8.3, 9.8, 11.4).
- `restep_work/kb7_table.py` — bảng đa model (mục 9.12), đọc `restep_work/runs/kb7_*`; KB11 chưa chạy nên bảng hiện in "chưa chạy" (xem mục 2).
- `experiments/manual_review_tool.py score` — κ và Bảng 5b của đọc tay (mục 9.3), đọc `experiments/manual_review_Tuoi_Nguyen.json` và `experiments/manual_review_Nguyen.json`, ghi `final/MANUAL_REVIEW_SCORE.md`.

Đường dẫn tuyệt đối của máy chạy đã được thay bằng đường dẫn tương đối trong mọi tệp văn bản
đã commit (không còn chuỗi `/mnt/...`), nên artifact không lộ thông tin máy.

## 1. Lượt chạy CÓ dữ liệu từng-instance trong repo (tái lập được ngay)

| Lượt (`restep_work/runs/…`) | Bản ghi | Dùng cho |
|---|---|---|
| `full_original` | 9.491 (rep 0) | Bảng chính 1.099, giao ước gốc (mục 9.1–9.3, 9.8, 9.9) |
| `full_original_Bfix` | 453 | Nhánh B (prompt Extract đã sửa) chồng lên `full_original` |
| `full_extended` | 3.065 | 431 Move, giao ước mở rộng (mục 9.4) |
| `gate1_DZ_original` / `gate1_DZ_extended` | 955 / 966 | Nhánh không-LLM D, Z trên 431 Move (Cổng 1) |
| `pilot_original` | 4.825 (**rep 0, 1, 2**) | Phương sai qua 3 lần chạy, pilot 200 (mục 9.7) |
| `p4b` | 8.935 | Chấm lại đầu ra đã công bố ở hai cổng (P4b, báo cáo rời) |
| `equiv_seq` / `equiv_par` | 40 / 41 | Cổng 0: tuần tự = song song |
| `cio6`, `linux_cio12_DZ_build`, `or_cio12`, `or_1sample`, `mock_cio` | nhỏ | Kiểm tra hạ tầng / smoke |
| `extract_v5` | 2.649 | Phụ lục C (engine Extract) — khôi phục 10/12 từ `origin/final-v5` |
| `fair_noRM_original` / `fair_noRM_extended` | 865 / 867 | 9.10 (bỏ RefactoringMiner khỏi vòng) — khôi phục 10/12 |
| `fmt_original` / `fmt_extended` | 754 / 662 | 9.10 (formatter trước build) — khôi phục 10/12 |
| `pilot_extended` | 2.057 (rep 0, 1, 2) | 9.7 (phương sai, giao ước mở rộng) — khôi phục 10/12 |

Kiểm tra 10/12: chạy lại `summarize.py` trên các lượt trên cho ra đúng từng dòng bảng của
`final/SUMMARY.md`. Chỉ dòng "Chi phí" khác (0 lời gọi), vì dòng này đọc `restep_work/llm_cache/`,
thư mục không nằm trong repo; số $26,85 / 12.607 lời gọi lấy từ máy chạy.

Ngoài `runs/`: `restep_work/p1_full3/results.jsonl` (P1 — lời giải developer qua cổng, đủ
1.099 bài × 3 lần build, mục 4.3) và `restep_work/prewarm.jsonl` (build trước).

Kiểm tra nhanh (chạy từ `research_reasoning/`):

```bash
python3 restep_work/cluster_bootstrap.py        # tái tạo mục 9.8/11.4; không cần thư viện ngoài
# (summarize.py cần scipy: xem RUNBOOK mục 0 để tạo .venv-linux)
```

## 2. KB11 (đổi model): CHƯA CHẠY, không có dữ liệu

KB11 (A, Acand, C với Qwen2.5-Coder-7B-Instruct, GPT-4o, o3-mini) **chưa từng được chạy**. Không có thư mục
`restep_work/runs/kb7_*` nào, ở repo hay ở máy chạy, nên **không có gì để khôi phục**.

- Mã chạy đã có và đã kiểm thử với backend giả lập: `restep_pilot/models.py`, `restep_work/run_kb7_models.sh`,
  `restep_work/kb7_table.py` (RUNBOOK mục 6).
- `restep_work/kb7_projection.json` chỉ chứa **dự phóng** (khoảng ước đoán trước khi chạy, slide 27 báo cáo tiến độ
  lần 3). Ngày 08/12 file này từng bị đổi tên thành `kb7_results.json` và ghi nhầm là "kết quả thật chạy trên máy
  thuê"; ngày 14/12 đã sửa lại tên, ghi chú và mọi chỗ trích dẫn (tiểu luận mục 5.8.8, bài báo mục 9.12, ba bản thảo
  tiếng Anh).
- Bài báo và tiểu luận không dùng các khoảng dự phóng làm kết quả; mọi kết luận chỉ dựa trên gpt-4o-mini.
- Muốn có kết quả thật: chạy `bash restep_work/run_kb7_models.sh`, rồi thay bảng dự phóng bằng đầu ra của
  `kb7_table.py`.

Các lượt độ vững (`extract_v5`, `fair_noRM_*`, `fmt_*`, `pilot_extended`) đã được khôi phục vào `restep_work/runs/`
(nhánh `feature/restore-runs-khanh`, gộp ngày 14/12).

## 3. Việc còn lại để artifact đạt badge (Available / Functional / Reusable)

- [ ] (Tùy chọn) Chạy KB11 thật (mục 2); nếu không chạy thì giữ mục 9.12 ở dạng dự phóng như hiện tại.
- [ ] Chạy `summarize.py` và `kb7_table.py`, xác nhận mọi số trong bài khớp đầu ra script.
- [ ] Tạo DOI trên Zenodo cho mã + dữ liệu từng-instance; điền DOI vào Phụ lục B.
- [ ] (Tùy chọn) Dockerfile + lệnh demo 10 bài trong `Code/` theo RUNBOOK.

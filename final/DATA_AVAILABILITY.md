# Tính sẵn có của dữ liệu và tái lập (Data Availability)

Tài liệu này liệt kê **chính xác** dữ liệu từng-instance nào có trong repo và dữ liệu nào
còn ở ngoài repo (phải khôi phục trước khi công bố artifact / nộp Zenodo). Mục đích là trả
lời trực tiếp nhận xét của giảng viên: *"một số lượt chạy được dẫn nhưng không có trong zip"*.

Mọi con số trong bài báo (`final/PAPER_ReStep_final.md`) và trong `final/SUMMARY.md` được
sinh từ `restep_work/runs/<tên lượt>/results.jsonl` bằng:

- `restep_work/summarize.py` — mọi bảng tỷ lệ thành công và so sánh ghép cặp (McNemar/Holm/Wilson).
- `restep_work/cluster_bootstrap.py` — khoảng tin cậy theo cụm dự án (mục 8.3, 9.8, 11.4).
- `restep_work/kb11_table.py`: bảng đa model (mục 9.12), ghi `restep_work/reports/KB11_models.md` (xem mục 2).
- `experiments/manual_review_tool.py score` — κ và Bảng 5b của đọc tay (mục 9.3), đọc `experiments/manual_review_Tuoi_Nguyen.json` và `experiments/manual_review_Nguyen.json`, ghi `final/MANUAL_REVIEW_SCORE.md`.

Đường dẫn máy chạy trong các tệp văn bản đã được thay: thư mục gốc repo thành đường dẫn tương đối, thư mục home thành `~`,
đoạn bị cắt cụt thành `...`. Trong JSONL chỉ các trường thông báo lỗi thay đổi. Các commit cũ trong lịch sử git vẫn còn đường dẫn gốc.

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

## 2. KB11 (đổi model): đã chạy trên 200 bài Move, nhánh Acand và C

| Lượt (`restep_work/runs/…`) | Model | Số cặp (bài, nhánh) | Ghi chú |
|---|---|---|---|
| `gpt4o-full-002` | GPT-4o | 400 | OpenRouter, OpenAI phục vụ |
| `kb11_llama70b` | Llama 3.3 70B | 400 | OpenRouter, CoreWeave fp16 phục vụ |
| `kb11_sonnet55` | Sonnet 5.5 | 400 | Câu trả lời lấy ngoài pipeline, chấm bằng `score_external.py`; không ghi tham số sinh |
| `kb11_sonnet55_rm` | Sonnet 5.5 | 400 | Chỉ chấm đến tầng RefactoringMiner, không dùng trong bài |
| `kb11_gpt4omini_chamlai` | gpt-4o-mini | 8 | Chấm lại 7 lượt C bị nghi và 1 đối chứng, chỉ dùng cho độ nhạy |

- Chưa chạy: nhánh A, 231 bài Move còn lại, các loại refactoring khác, Qwen2.5-Coder-7B và o3-mini. Vì vậy
  `kb7_table.py` (đọc `runs/kb7_*`) vẫn in "chưa chạy".

Các lượt độ vững (`extract_v5`, `fair_noRM_*`, `fmt_*`, `pilot_extended`) nằm ở `restep_work/runs/`.

## 3. Việc còn lại để artifact đạt badge (Available / Functional / Reusable)

- [ ] (Tùy chọn) Mở rộng KB11 ra đủ 431 bài Move và thêm nhánh A (mục 2).
- [ ] Chạy `summarize.py` và `kb11_table.py`, xác nhận mọi số trong bài khớp đầu ra script.
- [ ] Tạo DOI trên Zenodo cho mã + dữ liệu từng-instance; điền DOI vào Phụ lục B.
- [ ] (Tùy chọn) Dockerfile + lệnh demo 10 bài trong `Code/` theo RUNBOOK.

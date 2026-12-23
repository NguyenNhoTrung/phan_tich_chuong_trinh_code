# Tính sẵn có của dữ liệu và tái lập (Data Availability)

Tài liệu này liệt kê dữ liệu từng bài có trong repo, dữ liệu nằm ngoài repo và cách lấy.

Mọi con số trong bài báo (`Paper/ban_tieng_viet/PAPER_ReStep_final.md`) và trong `Evidence/SUMMARY.md` được
sinh từ `Code/restep_work/runs/<tên lượt>/results.jsonl` bằng:

- `Code/restep_work/summarize.py` — mọi bảng tỷ lệ thành công và so sánh ghép cặp (McNemar/Holm/Wilson).
- `Code/restep_work/cluster_bootstrap.py` — khoảng tin cậy theo cụm dự án (mục 8.3, 9.8, 11.4).
- `Code/restep_work/kb11_table.py`: bảng đa model (mục 9.12), ghi `Code/restep_work/reports/KB11_models.md` (xem mục 2).
- `Code/experiments/manual_review_tool.py score` — κ và Bảng 5b của đọc tay (mục 9.3), đọc `Code/experiments/manual_review_Tuoi_Nguyen.json` và `Code/experiments/manual_review_Nguyen.json`, ghi `Evidence/MANUAL_REVIEW_SCORE.md`.

Đường dẫn máy chạy trong các tệp văn bản đã được thay: thư mục gốc repo thành đường dẫn tương đối, thư mục home thành `~`,
đoạn bị cắt cụt thành `...`. Trong JSONL chỉ các trường thông báo lỗi thay đổi. Các commit cũ trong lịch sử git vẫn còn đường dẫn gốc.

## 1. Lượt chạy CÓ dữ liệu từng-instance trong repo (tái lập được ngay)

| Lượt (`Code/restep_work/runs/…`) | Bản ghi | Dùng cho |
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
`Evidence/SUMMARY.md`. Chỉ dòng "Chi phí" khác (0 lời gọi), vì dòng này đọc `Code/restep_work/llm_cache/`,
thư mục không nằm trong repo; số $26,85 / 12.607 lời gọi lấy từ máy chạy.

Ngoài `runs/`: `Code/restep_work/p1_full3/results.jsonl` (P1 — lời giải developer qua cổng, đủ
1.099 bài × 3 lần build, mục 4.3), `Code/restep_work/prewarm.jsonl` (build trước) và
`Evidence/VERIFIABLE_271.txt` (mã của 271 bài kiểm chứng được, sinh bởi `Code/restep_work/verifiable_subset.py`).

Kiểm tra nhanh (chạy từ `Code/`):

```bash
python3 restep_work/cluster_bootstrap.py        # tái tạo mục 9.8/11.4; không cần thư viện ngoài
# (summarize.py cần scipy: xem RUNBOOK mục 0 để tạo .venv-linux)
```

## 2. KB11 (đổi model): đã chạy trên 200 bài Move, nhánh Acand và C

| Lượt (`Code/restep_work/runs/…`) | Model | Số cặp (bài, nhánh) | Ghi chú |
|---|---|---|---|
| `gpt4o-full-002` | GPT-4o | 400 | OpenRouter, OpenAI phục vụ (temperature 0, seed 7) |
| `kb11_llama70b` | Llama 3.3 70B | 400 | OpenRouter, CoreWeave fp16 phục vụ (temperature 0, seed 7) |
| `kb11_sonnet55` | Claude Sonnet 5.5 | 400 | **Thăm dò:** câu trả lời tạo ngoài pipeline (`tra_loi_sonnet55.zip`), không lưu tham số sinh (temperature/seed), chấm trên harness của nhóm bằng `score_external.py` |
| `kb11_sonnet55_rm` | Claude Sonnet 5.5 | 400 | Bản chấm tới bậc RefactoringMiner của lượt `kb11_sonnet55` |
| `kb11_gpt4omini_chamlai` | gpt-4o-mini | 8 | Chấm lại 7 lượt C bị nghi và 1 đối chứng, chỉ dùng cho độ nhạy |

Lượt `kb11_sonnet55` từng bị tạm loại ở commit `c27d7c5` (20/12/2026) vì câu trả lời được tạo ngoài pipeline và không lưu tham số sinh (khi đó bài báo PDF bản arXiv và slide PDF vẫn còn số này). Ngày 23/12/2026 (commit `b196e99`), nhóm khôi phục lượt này vào `runs/` và báo cáo thống nhất trong mọi bản kèm nhãn **thăm dò** để đảm bảo minh bạch. Số quan sát được trên 198 bài Move hợp lệ ở cả 4 model: Acand 77/198 (38,9%) so với C 82/198 (41,4%), +2,5 điểm %, p = 0,56 (chỉ câu đọc được, 177 bài: 77 vs 78, +0,6 điểm %, p = 1,00).

- Chưa chạy: nhánh A, 231 bài Move còn lại, các loại refactoring khác; chạy lại Sonnet 5.5 trong cùng pipeline với tham số và log thô đầy đủ.

Các lượt độ vững (`extract_v5`, `fair_noRM_*`, `fmt_*`, `pilot_extended`) nằm ở `Code/restep_work/runs/`.

## 3. Dữ liệu không có trong repo

| Dữ liệu | Vì sao | Cách lấy |
|---|---|---|
| Gói SWE-Refactor (đề bài, prompt, RefactoringMiner 3.0.10) | Dữ liệu của tác giả khác, 233 MB | Zenodo v4, DOI [10.5281/zenodo.23194601](https://doi.org/10.5281/zenodo.23194601), tệp `SWE-Refactor.zip`, MD5 `1490e8c840c52a26355d701831f32baf`; xem [`Code/INSTALL.md`](../Code/INSTALL.md) |
| 18 kho mã Java | Lớn, có giấy phép riêng | `Code/restep_work/setup_linux.sh` clone từ GitHub, commit ghi trong từng bài |
| `llm_cache/` (câu trả lời LLM thô và số token) | Chỉ có trên máy chạy | Không công bố. Mã LLM sinh ra và kết quả chấm vẫn có trong `results.jsonl`. Số lời gọi 12.607 và chi phí $26,85 đọc từ cache này, nên người ngoài không tính lại được |

## 4. Việc chưa làm

- `extract_v5`: 112/441 bài hợp lệ, 1 lỗi hạ tầng, 328/441 bài của C và của Acand lỗi HTTP 400, chưa chạy lại. Bài không báo cáo hai nhánh này.
- Chưa có DOI Zenodo cho mã và dữ liệu của nhóm.

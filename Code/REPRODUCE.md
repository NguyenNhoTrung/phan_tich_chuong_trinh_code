# Tái lập

Cài đặt trước theo [`INSTALL.md`](INSTALL.md). Mọi lệnh chạy từ `Code/`. Có ba mức, từ nhẹ đến nặng.

## Mức 1. Ví dụ nhỏ

Chạy engine Move trên hai lớp Java nhỏ. Hai ví dụ này cũng là hai phản ví dụ của nhóm về bảo toàn hành vi.

```bash
python experiments/phan_vi_du_field_lift.py      # cần JDK (tự tìm ở JAVA_HOME, PATH, Homebrew), vài giây
```

Kết quả mong đợi: nâng field in ra 1 trước và 0 sau refactoring; khởi tạo tĩnh in ra `42` trước và `Target init / 42` sau. Cả hai đều kết thúc bằng `Hành vi ĐỔI`.

## Mức 2. Phát lại (Replay) từ dữ liệu đã lưu

Không gọi LLM, không build Java.

```bash
bash replay.sh        # khoảng 3 giây, chỉ cần Python
```

Script tính lại bốn báo cáo từ `restep_work/runs/*/results.jsonl` và so từng byte với bản trong repo. Kết quả mong đợi là bốn dòng `KHỚP`, kèm kết quả chính: ReStep 276 so với simple prompt 116 bài, +169 / −9, +14,6 điểm %.

Khi đã có gói SWE-Refactor:

```bash
python -I restep_work/make_tables.py --strict    # sinh mọi bảng, mã thoát 1 nếu có ô lệch với bài tiếng Việt
python restep_work/summarize.py                  # bảng tỷ lệ và McNemar, so với ../Evidence/SUMMARY.md
python experiments/phan_vi_du_field_lift.py --dem    # đếm lời giải có nâng field không final
```

So với `../Evidence/SUMMARY.md`, đầu ra của `summarize.py` chỉ khác ở thời điểm tạo, dòng chi phí (thiếu `llm_cache`) và mục số đã công bố.

| Kết quả trong bài | Lệnh | Tệp đối chiếu |
|---|---|---|
| Bảng thành công, McNemar, Holm, Wilson | `summarize.py`, `make_tables.py` | `../Evidence/SUMMARY.md`, `../Evidence/TABLES.md` |
| CI theo cụm dự án | `cluster_bootstrap.py` (seed 20261208) | `restep_work/reports/CLUSTER_BOOTSTRAP.md` |
| Ảnh hưởng của guava và commit | `commit_analysis.py` (seed 20261220) | `restep_work/reports/COMMIT_ANALYSIS.md` |
| Ngân sách vòng lặp | `budget_ablation.py` | `restep_work/reports/BUDGET_ABLATION.md` |
| Đổi model (KB11) | `kb11_table.py` (seed 20261220) | `restep_work/reports/KB11_models.md` |
| Danh sách 271 bài kiểm chứng được | `verifiable_subset.py` | `../Evidence/VERIFIABLE_271.txt` |
| Cohen's κ | `experiments/manual_review_tool.py score --a1 experiments/manual_review_Tuoi_Nguyen.json --a2 experiments/manual_review_Nguyen.json` (seed 0) | `../Evidence/MANUAL_REVIEW_SCORE.md` |

## Mức 3. Chạy trực tiếp (Live)

Lệnh từng cổng ở [`RUNBOOK.md`](RUNBOOK.md). Cấu hình của các lượt chính:

| Tham số | Giá trị |
|---|---|
| Model | `gpt-4o-mini-2024-07-18` qua OpenRouter |
| Sinh | temperature 0 (BoN 0,8), seed 7, `max_tokens` 4096 |
| ReStep | k = 5 ứng viên, B = 3 lời gọi LLM, V = 3 lần kiểm tra |
| Prompt | Đọc từ gói SWE-Refactor cho 684 bài, dựng lại bằng `restep_pilot/prompts.py` cho 415 bài |
| Chi phí thí nghiệm chính | 12.607 lời gọi gpt-4o-mini, khoảng $26,85 |
| Build | 3 đến 25 phút mỗi lần chấm, tùy dự án |
| KB11, GPT-4o | `openai/gpt-4o` qua OpenRouter (OpenAI phục vụ); temperature 0, seed 7, `max_tokens` 4096; 415 lời gọi, 3.393.641 token vào, 114.570 token ra, khoảng $9,6 |
| KB11, Llama 3.3 70B | `meta-llama/llama-3.3-70b-instruct` qua OpenRouter (CoreWeave, fp16); cùng tham số; 418 lời gọi, khoảng 3,2 triệu token vào, 0,1 triệu token ra, khoảng $2,5 |
| Tổng chi phí API | Khoảng $39 |

Số lời gọi của KB11 là số câu trả lời đã lưu: 400 đề đợt 1 cộng đề đợt 2 của nhánh C (15 với GPT-4o, 18 với Llama). Token đọc từ `restep_work/runs/<lượt>/THONG_TIN_MODEL.txt`; log của Llama thiếu khoảng 34 đề đầu. Chi phí KB11 là ước tính theo đơn giá mỗi triệu token: GPT-4o $2,5 vào và $10 ra, Llama $0,71 cả hai chiều. Chưa đối chiếu với hóa đơn OpenRouter.

Nhánh D và Z không gọi LLM, nên chấm lại được mà không tốn phí API. Chạy lại nhánh có LLM có thể cho kết quả khác một chút: API không bảo đảm tất định, và 22 bài có test chập chờn.

## Chưa tái lập được

- Số lời gọi và chi phí: cần `llm_cache/`, chỉ có trên máy chạy.
- Nhánh C và Acand với engine Extract (`extract_v5`): 328/441 bài mỗi nhánh lỗi HTTP 400, nên không có kết quả trong bài.

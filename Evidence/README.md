# Hồ sơ kiểm chứng

## 1. Bảng khẳng định và bằng chứng

Trạng thái: **Đã kiểm chứng** là tính lại được từ dữ liệu trong repo và khớp bài. **Thăm dò** là tính lại được, nhưng phân tích không nằm trong đăng ký trước. **Chưa tái lập** là thiếu dữ liệu để người ngoài tính lại. **Dự kiến** là chưa chạy.

Cột bảng ghi theo tiểu luận (TL) và bài báo tiếng Anh (BB). Chương trình nằm trong `Code/restep_work/`, dữ liệu trong `Code/restep_work/runs/`, trừ khi ghi khác.

| STT | Khẳng định khoa học | Bảng/hình | Dữ liệu nguồn | Chương trình tái lập | Trạng thái |
|---|---|---|---|---|---|
| 1 | Giao ước đầu ra không biểu diễn được lựa chọn của developer ở 317/431 bài Move | TL 5.2, BB 4.2 | Gói SWE-Refactor | `make_tables.py` | Đã kiểm chứng |
| 2 | Lời giải của developer qua cổng ở 535/1.088 bài (49,2%) | TL Bảng 5.5b, BB Bảng 1 | `Code/restep_work/p1_full3/` | `make_tables.py` | Đã kiểm chứng |
| 3 | 300 bài guava không chạy test; chỉ 271 bài vừa qua cổng vừa có test | TL 5.2, BB 4.4 | Gói SWE-Refactor, `p1_full3/`; mã bài ở `VERIFIABLE_271.txt` | `make_tables.py`, `verifiable_subset.py` | Đã kiểm chứng |
| 4 | Move, cùng ứng viên: engine hơn LLM viết mã +23,3 điểm % (giao ước gốc), +11,2 (mở rộng) | TL Bảng 5.6, BB Bảng 5 | `full_original`, `full_extended` | `summarize.py`, `cluster_bootstrap.py` | Đã kiểm chứng |
| 5 | Extract: biết trước quyết định đúng giúp LLM +14,1 điểm % | TL 5.3, BB 9.1 | `full_original`, `full_original_Bfix` | `summarize.py`, `cluster_bootstrap.py` | Đã kiểm chứng |
| 6 | ReStep đạt 276, simple prompt 116, CFL 158, BoN 166 bài | TL Bảng 5.7, BB Bảng 7 | `full_original` | `summarize.py`, `replay.sh` | Đã kiểm chứng |
| 7 | ReStep hơn BoN trên toàn tập | TL Bảng 5.13b, BB Bảng 16 | `full_original` | `cluster_bootstrap.py` | Đúng theo McNemar, **không đứng vững** khi tính cụm dự án hoặc commit |
| 8 | Ngoài guava, BoN hơn ReStep 4,2 điểm % | TL 5.8.2, BB Bảng 14 | `full_original` | `cluster_bootstrap.py` | Thăm dò |
| 9 | Chỉ 20–39% thành công của nhánh LLM khớp developer; ReStep 19,6% | TL Bảng 5.10, BB Bảng 10 | `full_original` | `summarize.py` | Đã kiểm chứng |
| 10 | Giao ước mở rộng: ReStep ngang heuristic về cổng (212 và 201), hơn về đồng thuận (146 và 42) | TL Bảng 5.11, BB Bảng 12 | `full_extended`, `gate1_DZ_extended` | `summarize.py` | Đã kiểm chứng |
| 11 | Hai người đọc tay đồng thuận, κ = 0,87 | TL Bảng 5.10b, BB Bảng 11 | `Code/experiments/manual_review_*.json` | `manual_review_tool.py score` | Đã kiểm chứng |
| 12 | Lợi ích trên Move dồn vào ít commit | TL Bảng 5.13l, 5.13m, BB Bảng 15 | `full_original`, `full_extended` | `commit_analysis.py` | Thăm dò |
| 13 | KB11 trên 198 bài Move với 4 model (gpt-4o-mini, GPT-4o, Llama 3.3 70B và lượt thăm dò Sonnet 5.5); có bảng chỉ gồm câu đọc được (`64/77` bài C thắng với Llama rơi vào câu không đọc được; xem `DATA_AVAILABILITY.md` mục 2) | TL Bảng 5.13i–5.13k, BB Bảng 17–18 | `gpt4o-full-002`, `kb11_*` | `kb11_table.py` | Thăm dò |
| 14 | Kết luận giữ khi bỏ RefactoringMiner khỏi vòng hoặc thêm formatter | TL Bảng 5.13f, BB 9.10 | `fair_noRM_*`, `fmt_*` | `summarize.py` | Thăm dò |
| 15 | Engine Move có hai phản ví dụ đổi hành vi: nâng field không `final` và khởi tạo tĩnh lớp đích | TL 4.6.3, BB 6.1 | Hai phản ví dụ chạy thật | `Code/experiments/phan_vi_du_field_lift.py` | Đã kiểm chứng |
| 16 | Thí nghiệm chính: 12.607 lời gọi, khoảng $26,85 (chưa gồm khoảng $12 của KB11) | TL 5.7, BB 9.5 | `llm_cache/` trên máy chạy | `summarize.py` | Chưa tái lập |
| 17 | Engine Extract với LLM quyết định (nhánh C, Acand) | – | `extract_v5`: 328/441 bài mỗi nhánh lỗi HTTP 400 | – | Dự kiến, bài không báo cáo |
| 18 | KB11 trên đủ 431 bài Move, thêm nhánh A | – | – | `kb11_cham.py` | Dự kiến, bài không báo cáo |

## 2. Các điểm rà soát

| Điểm | Trả lời |
|---|---|
| Quy mô mẫu, đơn vị độc lập | 1.099 bài từ 445 commit, 18 dự án. Các bài cùng commit và cùng dự án không độc lập, nên có CI theo cụm cả hai mức |
| Tách tập phát triển, hiệu chỉnh, đánh giá | Trọng số của bộ xếp hạng đặt trước, không chỉnh theo kết quả. **Không có tập đánh giá giữ kín riêng.** Pilot 200 bài lấy từ chính 1.099 bài |
| Đáp án chuẩn | Commit của developer. Chính commit này chỉ qua cổng ở 49,2% bài, và không phải lựa chọn hợp lý duy nhất. Vì vậy Aligned Success đo đồng thuận, không đo độ đúng |
| Tính độc lập của kiểm chứng | RefactoringMiner nằm cả trong vòng của C, Z và trong cổng chấm. Đã chạy lại với vòng không có RefactoringMiner (khẳng định 14). Người đọc tay là thành viên nhóm |
| Thiếu dữ liệu, quá giờ, lỗi hạ tầng | Lỗi hạ tầng chạy lại tối đa 3 lần, còn lỗi thì loại: A 1, Acand 1, B 1, C 4, D 1, Z 1, CFL 1, BoN 7 bài. Lỗi biên dịch, lỗi test và quá giờ lặp lại tính là thất bại |
| Khoảng tin cậy, kích thước ảnh hưởng | Wilson 95% cho tỷ lệ; chênh lệch tính bằng điểm % kèm số bài thắng/thua; bootstrap 5.000 lần |
| So sánh nhiều lần | Holm trên 8 so sánh đã đăng ký. Phân tích nhóm con không hiệu chỉnh và ghi là thăm dò |
| Nhất quán số liệu | Từng ô bảng của bản tiếng Việt đối chiếu bằng `make_tables.py --strict`. Tiểu luận, ba bản tiếng Anh và slide bảo vệ được rà và dựng lại đồng bộ ngày 23/12/2026 |

## 3. Tệp trong thư mục

| Tệp | Nội dung |
|---|---|
| [`SUMMARY.md`](SUMMARY.md) | Mọi tỷ lệ và so sánh, sinh bằng `summarize.py` |
| [`TABLES.md`](TABLES.md) | Các bảng của bài, sinh bằng `make_tables.py` |
| [`DATA_AVAILABILITY.md`](DATA_AVAILABILITY.md) | Lượt chạy nào có trong repo, dữ liệu nào ở ngoài |
| [`VERIFIABLE_271.txt`](VERIFIABLE_271.txt) | Mã của 271 bài kiểm chứng được (developer qua cổng, dự án có chạy test), sinh bằng `Code/restep_work/verifiable_subset.py` |
| [`PREREGISTRATION.md`](PREREGISTRATION.md) | Kế hoạch chốt ngày 15/11/2026 và nhật ký thay đổi |
| [`MANUAL_REVIEW.md`](MANUAL_REVIEW.md), [`MANUAL_REVIEW_SCORE.md`](MANUAL_REVIEW_SCORE.md), [`MANUAL_REVIEW_DISAGREE_OK_BO_SUNG.md`](MANUAL_REVIEW_DISAGREE_OK_BO_SUNG.md) | Mẫu, điểm và phần bổ sung của đọc tay |
| [`../Code/restep_work/reports/`](../Code/restep_work/reports/) | Báo cáo của từng script thống kê |

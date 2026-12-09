# ReStep: bộ tài liệu bản cuối (25/11/2026)

Thư mục này gom các file markdown bản cuối. Các file gốc ở thư mục cha **không bị sửa**; mọi thay đổi chỉ nằm trong `final/`.

## Nội dung

| File | Là gì |
|---|---|
| `PAPER_ReStep_final.md` | **Paper bản cuối.** Hợp nhất `PAPER_ReStep_v4_draft.md` (nháp 18/11), `PAPER_ReStep_final.md` (bản mở rộng có công trình liên quan, 18/11), kết quả v5 (24–25/11) và một lượt đối chiếu mô tả phương pháp với mã nguồn |
| `SUMMARY.md` | Bảng số tự động, tạo lại ngày 25/11 bằng `restep_work/summarize.py`, gồm các run v5 (`extract_v5`, `fair_noRM_*`, `fmt_*`) |
| `DAC_TA_THEO_CODE.md` | Đặc tả từng nhánh, engine, giao ước, thang kiểm tra, metric, thống kê, có trích `file:dòng`, cùng danh sách điểm dễ mô tả sai và lỗi tiềm ẩn trong code |
| `ReStep_Engine_Pipeline.md` + `.png` | Pipeline engine và cách chạy, đã bổ sung engine Extract và các lưu ý từ code |
| `PREREGISTRATION.md` | Kế hoạch đăng ký trước, thêm 3 dòng nhật ký thay đổi cho 24–25/11 |
| `MANUAL_REVIEW.md` | Mẫu đọc tay (6 tầng, có ô ghi nhãn), đã được 2 người chấm độc lập |
| `MANUAL_REVIEW_SCORE.md` | Kết quả đọc tay: κ = 0,87 trên 47 ca, số theo tầng, nhãn cuối cùng; sinh bằng `experiments/manual_review_tool.py score` |
| `tham_khao/` | Ghi chú công trình liên quan (4 file) và ghi chú mở rộng engine sang loại khác |

## Nguồn gốc số liệu

Không con số kết quả nào lấy từ kết quả chạy của paper SWE-Refactor. Mọi đầu ra LLM do nhóm tự gọi (`gpt-4o-mini-2024-07-18` qua OpenRouter), mọi bước chấm (RefactoringMiner + build + test, P1, AS, thống kê) do harness của nhóm chạy. Từ gói của paper chỉ lấy **đầu vào**: 1.099 instance, văn bản prompt (khoảng 72% đọc từ file kết quả simple prompt đã công bố, chỉ lấy trường `prompt`), mã ghép đầu ra và RefactoringMiner. Số tự báo cáo của paper (438/1.099…) chỉ được nhắc để giải thích vì sao không so sánh trực tiếp. Chi tiết: paper, mục 8.1, bảng "Nguồn gốc dữ liệu". Mục "số đã công bố" ở cuối `SUMMARY.md` đã được bỏ khỏi bản trong thư mục này.

## Làm báo cáo cần những file gì

**Bắt buộc (đều có trong `final/`):**

| Dùng cho | File |
|---|---|
| Nội dung báo cáo | `PAPER_ReStep_final.md` |
| Kiểm tra từng con số trong bảng | `SUMMARY.md` (mọi bảng của bài lấy từ đây hoặc từ các lệnh ở Phụ lục A, B) |
| Hình pipeline | `ReStep_Engine_Pipeline.png` (mô tả kèm theo trong `ReStep_Engine_Pipeline.md`) |
| Phụ lục phương pháp, trả lời câu hỏi "code làm gì" | `DAC_TA_THEO_CODE.md` |
| Chứng minh đăng ký trước và nhật ký thay đổi | `PREREGISTRATION.md` |

**Nên kèm khi nộp (để người chấm tái lập được, nằm ngoài `final/`):** mã nguồn `restep_pilot/`, script `restep_work/summarize.py` và `restep_work/run_v5_*.sh`, kết quả từng bài `restep_work/runs/{full_original, full_original_Bfix, full_extended, gate1_DZ_original, gate1_DZ_extended, extract_v5, fair_noRM_original, fair_noRM_extended, fmt_original, fmt_extended, pilot_original, pilot_extended, equiv_seq, equiv_par}/results.jsonl`, `restep_work/p1_full3/results.jsonl`, và `RUNBOOK.md`. Không nộp `.env` (chứa khóa API) và các thư mục nặng (`repos/`, `build_cache/`, `llm_cache/`, `jdks/`).

**Phải cập nhật trước khi trình bày (đang dùng số ngày 18/11, chưa chép vào đây):** slide `ReStep_PhuongPhapLuan.pptx` / `ReStep_PhuongPhapLuan_slides.html`, kịch bản `ReStep_KichBan_TrinhBay.md`, `ReStep_Script_10phut.html`, `ReStep_Script_15phut.html`, `ReStep_ChenhLech_va_CauHoi.html`. Các số cần sửa: 47,3% → 49,2%; AS 10–16% → 20–39%; thêm phần guava (mục 9.8) và tập 271 bài (mục 9.9).

**Không dùng cho báo cáo:** `PAPER_ReStep_v4_draft.md` và `PAPER_ReStep_final.md` ở thư mục cha (bản 18/11, đã được thay bằng bản trong đây; đã xóa khỏi repo, xem lại bằng `git show 4dcea3b:<tên file>`), `restep_work/reports/SUMMARY.md` (bản 24/11, chưa có v5), `reports/PAPER_backup_*.md`.

## Thay đổi chính so với bản 18/11

1. **Định vị lại:** đóng góp chính là kiểm toán oracle; ReStep là công cụ đo cho thí nghiệm hoán đổi, không phải "phương pháp tốt nhất".
2. **P1 đủ 1.099 bài:** developer qua cổng 535/1.088 = 49,2% (thay cho 47,3% trên mẫu 100).
3. **Guava:** cả 300 bài có `-DskipTests`; 151/169 bài C thắng A là guava. Ngoài guava, C chỉ hơn A +1,9 điểm % và **BoN hơn C** (+62/−29, p = 0,0007). Mục 9.8 mới.
4. **Tập kiểm chứng được 271 bài** (developer qua cổng, trừ guava): BoN 121 > C 89. Mục 9.9 mới.
5. **AS sửa metric** (Extract v2, Inline SiteMatch): AS/thành công là 20–39% (thay cho 10–16%); ReStep thấp nhất (19,6%).
6. **RQ2 tách ba khâu cho Move:** grounding (A → Acand, +13,5), thực thi (Acand → C, +23,3), giao ước (A chọn đích cùng file ở 173/317 bài Move cùng file).
7. **Extract:** D, Z với engine Extract đủ tập. Ở Extract, engine không hơn LLM khi đã biết quyết định (D 111 < B 136); quyết định là nút thắt. H3 bị bác bỏ ở Extract.
8. **Độ vững (mục 9.10):** bỏ RefactoringMiner khỏi vòng lặp của C chỉ mất 5–8 bài, C vẫn hơn Acand +22,1; formatter trước build không đổi kết luận.
9. **Sửa mô tả theo code:** C dùng tối đa 2 lời gọi; C trùng A ở 618/668 bài không có engine (do bộ nhớ đệm LLM); Cổng 0 khác thật 3/40 (không phải 5/40); lộ tên developer ở dự phòng Move And Rename; harness dùng RefactoringMiner 3.0.10.
10. Chi phí cập nhật: khoảng $26,9 (thêm khoảng $0,06 cho v5).

## Việc còn mở (chưa làm, cần người quyết định)

- **`extract_v5` chưa xong cho C và Acand:** 328/441 bài mỗi nhánh lỗi OpenRouter HTTP 400 ("Request path cannot be relayed"). Paper chỉ đưa vào Phụ lục C như kết quả sơ bộ. Chạy lại lệnh `run_v5_phase2b.sh` (bỏ qua bài đã xong) sẽ lấp phần thiếu.
- **37 bản ghi D/Z của `extract_v5` lỗi khóa Gradle** (hibernate-orm, jadx). Một tiến trình Gradle daemon từ 24/11 (PID 4094916) vẫn còn chạy; nên dừng nó trước khi chạy lại.
- **Chấm lại lỗi hạ tầng chưa có tác dụng:** cần `RESTEP_NO_BUILD_CACHE=1` để build lại thật 69 bản ghi.
- **Đọc tay:** phân xử 2 ca bất đồng. Thẻ trong `MANUAL_REVIEW.md` (bản đã chấm, giữ nguyên) chỉ hiển thị lớp LLM chọn, khác lớp engine nộp ở 2/10 ca disagree_ok; `restep_work/manual_review.py` đã sửa để in cả hai cho lượt đọc sau.
- **Slide và kịch bản trình bày** (`ReStep_KichBan_TrinhBay.md`, `.pptx`, `.html` ở thư mục cha) vẫn dùng số ngày 18/11 (ví dụ 47,3%, AS 10–16%) và chưa có phần guava. Chúng không được chép vào đây vì đã lỗi thời.

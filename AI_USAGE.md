# Sử dụng công cụ AI

## 1. LLM là đối tượng nghiên cứu

gpt-4o-mini, GPT-4o và Llama 3.3 70B được gọi qua OpenRouter để giải bài trong benchmark; ngoài ra có một lượt thăm dò với Claude Sonnet 5.5 (câu trả lời tạo ngoài pipeline, không lưu tham số sinh). Đầu ra của chúng là dữ liệu thí nghiệm. Cấu hình, số lời gọi và chi phí ở [`Code/REPRODUCE.md`](Code/REPRODUCE.md).

## 2. AI hỗ trợ làm bài

Nhóm dùng trợ lý LLM, trong đó có Claude của Anthropic.

| Việc | AI làm gì | Cách kiểm tra |
|---|---|---|
| Tìm và tóm tắt tài liệu | Gợi ý bài, soạn ghi chú tổng quan | Đối chiếu tên, tác giả, nơi đăng với arXiv, Crossref và trang hội nghị (`Reference/README.md` mục 7) |
| Viết và sửa mã | Hỗ trợ viết harness, engine, script thống kê | 45 test; kiểm tra chạy tuần tự bằng chạy song song; chạy lời giải developer ba lần qua cổng |
| Số liệu | Không sinh số. Số được tính từ bản ghi từng bài | `make_tables.py --strict`, `replay.sh` |
| Biên tập tiếng Việt, tiếng Anh | Viết nháp, rút gọn, dịch | Đối chiếu số với script; thành viên phụ trách từng phần đọc lại theo bảng phân công |
| Hoàn thiện ngày 20/12/2026 (Claude Code) | Sửa số lệch; viết `commit_analysis.py`, phản ví dụ và mục 4.6 của tiểu luận; soạn tài liệu trong kho và slide bảo vệ; sắp xếp lại thư mục | Chạy lại test và script phát lại; phản ví dụ chạy bằng `javac`/`java`; commit có ghi đồng tác giả là Claude |
| Hoàn thiện góp ý lần 3 ngày 23/12/2026 | Khôi phục lượt thăm dò Sonnet 5.5, thêm bảng KB11 câu đọc được, `VERIFIABLE_271.txt`, phản ví dụ khởi tạo tĩnh, khôi phục Archive và slide tiến độ gốc kèm trang đính chính, trích dẫn 2 bài mới về định dạng/bộ đọc, đồng bộ và dựng lại toàn bộ PDF/PPTX | Đối chiếu bộ đọc với mã gốc `SWE-Refactor.zip`; chạy `bash Code/replay.sh`, `make_tables.py --strict`, `Report/src/ghep.py`, `pytest`; kiểm tra trực quan các slide và PDF sau khi dựng |
| Rà soát ngày 25/12/2026 (Claude Code) | Đối chiếu kho với bản góp ý lần 3; sửa script phản ví dụ để tự tìm JDK, màu tiêu đề slide 14–15, thêm câu lưu ý 59/198 trước Bảng 5.13i, sửa câu ở Tóm tắt | `replay.sh`, `make_tables.py --strict`, `pytest`, chạy lại hai phản ví dụ, xem lại các trang đã dựng |

Nhãn đọc tay do hai thành viên gán. AI không được dùng làm người chấm, và không đứng tên tác giả.

Nhóm chịu trách nhiệm về toàn bộ nội dung.

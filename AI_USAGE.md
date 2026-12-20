# Sử dụng công cụ AI

## 1. LLM là đối tượng nghiên cứu

gpt-4o-mini, GPT-4o, Llama 3.3 70B và Sonnet 5.5 được gọi để giải bài trong benchmark. Đầu ra của chúng là dữ liệu thí nghiệm. Cấu hình, số lời gọi và chi phí ở [`Code/REPRODUCE.md`](Code/REPRODUCE.md).

## 2. AI hỗ trợ làm bài

Nhóm dùng trợ lý LLM, trong đó có Claude của Anthropic.

| Việc | AI làm gì | Cách kiểm tra |
|---|---|---|
| Tìm và tóm tắt tài liệu | Gợi ý bài, soạn ghi chú tổng quan | Đối chiếu tên, tác giả, nơi đăng với arXiv, Crossref và trang hội nghị (`Reference/README.md` mục 7) |
| Viết và sửa mã | Hỗ trợ viết harness, engine, script thống kê | 50 test; kiểm tra chạy tuần tự bằng chạy song song; chạy lời giải developer ba lần qua cổng |
| Số liệu | Không sinh số. Số được tính từ bản ghi từng bài | `make_tables.py --strict`, `replay.sh` |
| Biên tập tiếng Việt, tiếng Anh | Viết nháp, rút gọn, dịch | Đối chiếu số với script; thành viên phụ trách từng phần đọc lại theo bảng phân công |
| Hoàn thiện ngày 20/12/2026 (Claude Code) | Sửa số lệch; viết `commit_analysis.py`, phản ví dụ và mục 4.6 của tiểu luận; soạn tài liệu trong kho và slide bảo vệ; sắp xếp lại thư mục | Chạy lại test và script phát lại; phản ví dụ chạy bằng `javac`/`java`; commit có ghi đồng tác giả là Claude |

Nhãn đọc tay do hai thành viên gán. AI không được dùng làm người chấm, và không đứng tên tác giả.

## 3. Sự cố liên quan đến số liệu

Bản ngày 08 và 09/12/2026 từng trình bày khoảng **dự phóng** của thí nghiệm đổi model (KB11) như kết quả đo. Diễn biến và cách sửa ở [`REVIEW_RESPONSE.md`](REVIEW_RESPONSE.md) mục 2. Từ đó, bảng kết quả chỉ nhận số có bản ghi từng bài trong `Code/restep_work/runs/`.

Nhóm chịu trách nhiệm về toàn bộ nội dung.

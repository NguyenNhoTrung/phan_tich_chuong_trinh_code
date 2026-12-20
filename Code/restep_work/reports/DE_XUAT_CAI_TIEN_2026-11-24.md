# Đề xuất làm paper mạnh hơn (24/11)

Mọi số dưới đây tính từ `runs/full_original` (rep 0), `runs/full_original_Bfix` và `p1_full3`. Không chạy gì thêm.

## A. Phát hiện cần xử lý trước (đổi cách đọc kết quả chính)

### A1. Mức tăng của ReStep tập trung gần như hết ở guava, dự án chạy `-DskipTests`

| | A | C (ReStep) | CFL | BoN |
|---|---|---|---|---|
| Toàn bộ 1.099 | 116 | 276 | 157 | 166 |
| Bỏ guava (≈ 795 bài) | 91 | 106 | 94 | **140** |

- C hơn A: 169 bài; **151 trong số đó là guava**. Ngoài guava, C hơn A 18 / thua 3 (p = 0,0015), tức chỉ +1,9 điểm %.
- Ngoài guava, **BoN hơn C**: 62 thắng / 29 thua, p = 0,0007.
- Paper hiện chỉ có một dòng ở 11.2 nói guava bỏ test. Cần bảng phân tầng theo guava / không guava trong mục 9.2
  và sửa phần Tóm tắt và Kết luận cho khớp.

### A2. Tập "hợp lệ" (developer qua cổng ổn định 3/3, không guava): 271 bài

Gồm 222 Extract, 19 Inline, chỉ 25 bài Move. Trên tập này: A 82, C 89, CFL 86, **BoN 121**.
Kết luận: phần Move của benchmark gần như không kiểm chứng được bằng test. Đây là phát hiện oracle mạnh,
nhưng nó cũng có nghĩa RQ3 không thể viết là "ReStep tốt nhất" một cách tổng quát.

### A3. Thất bại của A trên Move phần lớn KHÔNG phải do "viết mã"

Tầng thất bại của A trên 431 bài Move: struct 278 (trong đó 189 bài *chọn đích cùng file*, 89 bài *file đích không tồn tại*),
build 53, RM 47, parse 33, đạt 20.
- Trên 317 bài Move cùng file, A chọn đích cùng file 173 lần. Tức LLM muốn làm **đúng như developer** nhưng giao ước chặn.
  Đây là bằng chứng mạnh cho RQ1, nên đưa vào.
- 89 bài "file không tồn tại" là lỗi **grounding** (bịa lớp đích), không phải lỗi viết mã.
- Nên tách RQ2 thành 3 khâu: grounding (A→Acand, +13,5 điểm), quyết định, thực thi (Acand→C, +23,3 điểm).
  Acand thua chủ yếu ở RM (173) và build (83), nên **C − Acand mới là phép đo "thực thi" sạch**. Viết lại câu
  "AI hỏng chủ yếu khi viết mã" theo hướng này.

### A4. Trần của bộ sinh ứng viên

Lớp của developer chỉ nằm trong tập ứng viên khả thi ở **67/431 bài Move** (15,5%), vì giao ước gốc loại các lớp cùng file.
Cần báo cáo con số này cạnh AS của C.

### A5. Cột B trong SUMMARY.md là prompt cũ (lỗi)

Ở `full_original` B đạt 54, ở `full_original_Bfix` B Extract đạt 146/438. Paper đã dùng Bfix, nhưng `summarize.py` chưa ghép.

## B. Cải tiến chỉ cần phân tích, không chạy thêm (0 USD)

| # | Việc | Công | Tác dụng |
|---|---|---|---|
| B1 | Bảng phân tầng guava / không guava cho mọi so sánh (A1) | 1 giờ | bắt buộc, chặn phản biện nặng nhất |
| B2 | Bảng tầng thất bại theo nhánh, tách RQ2 thành grounding / quyết định / thực thi (A3) | 2 giờ | RQ2 chặt hơn |
| B3 | Đếm A chọn cùng file có đúng lớp của developer không (từ `fields`/`raw` đã lưu) | 1–2 giờ | bằng chứng RQ1 |
| B4 | Công bố tập con "SWE-Refactor-Valid" (A2) và kèm danh sách id | 1 giờ | đóng góp tái sử dụng được |
| B5 | Thống kê có cụm theo dự án: leave-one-project-out, cluster bootstrap | 2 giờ | trả lời "do một dự án?" |
| B6 | Độ nhạy AS theo ngưỡng Jaccard 0,6 / 0,7 / 0,8 / 0,9 | 30 phút | |
| B7 | Ghép Bfix vào summarize (A5) | 30 phút | nhất quán số liệu |
| B8 | Đường chi phí–hiệu quả: thành công theo số lời gọi / USD / phút build | 1 giờ | RQ5 |

## C. Thí nghiệm bổ sung và thời gian ước lượng

Thời gian tính theo số giây máy mỗi (bài × nhánh) đo trên Full thật: A 138, B 91, C 148, CFL 168, BoN 286, Acand 113, Z 28.
Thời gian thực ≈ n × giây ÷ (số worker × 0,8). Hệ số 0,8 lấy từ lượt BoN Full: ước 5,5 giờ, thực tế 6,75 giờ ở 16 worker.
Chi phí theo lượt BoN Full: khoảng $4,7 cho 1.099 bài (≈ $0,0017 mỗi lời gọi gpt-4o-mini).

| # | Thí nghiệm | Quy mô | Giờ (16 worker) | USD | Ưu tiên |
|---|---|---|---|---|---|
| C1 | Chấm lại 69 bản ghi build lỗi hạ tầng (`--recheck-build-logs`) | 69 bản ghi | ~1 | 0 | cao |
| C2 | Công bằng: C **không** vòng kiểm RM (`--max-verify 1`), so với A | 431 Move | ~1,4 | ~0,3 | cao |
| C3 | Chuẩn hóa định dạng (chạy `spotless:apply` trước build) cho MỌI nhánh, không gọi LLM | junit5, hibernate-search, checkstyle | 1–2 (+2–3 giờ code) | 0 | cao |
| C4 | Model thứ hai (vd DeepSeek-V3) cho thiết kế hoán đổi A, Acand, B, C | 431 Move | ~4,6 | ~2–4 | trung bình–cao |
| C4' | Như C4 nhưng chỉ Move không guava | 181 bài | ~1,9 | ~1 | phương án nhanh |
| C5 | Full chạy thêm 2 lần (A, C, CFL) | 2 × 1.099 | ~22 | ~3 | thấp: không kịp hạn |
| C5' | Thay bằng 2 lần trên mẫu 300 bài phân tầng | 2 × 300 | ~6 | ~1 | trung bình |
| C6 | Engine cho Extract | — | 2–3 ngày code | — | để "hướng tiếp" |

Ghi chú C3: ngoài guava, 53/74 lần build trượt của C ở junit5 là lỗi spotless (định dạng), 9 lần ở checkstyle là lỗi luật style.
Định dạng không đổi hành vi, nên áp cho mọi nhánh là công bằng. Đây có thể là cải tiến engine rẻ nhất.

Trước khi chạy dài, có thể chạy thử 20–30 bài với `--workers 16` để đo lại giây/bài trên máy đang có tải.

## D. Đề xuất định vị lại paper

Đóng góp mạnh nhất và ít bị phản bác nhất là **kiểm toán oracle**: giao ước không biểu diễn được lời giải,
developer chỉ qua 49,2%, guava không chạy test, AS chỉ 12–21%, và tập hợp lệ chỉ có 271 bài.
Nên để ReStep đóng vai **công cụ đo** (thí nghiệm hoán đổi), không phải "phương pháp tốt nhất".
Kết luận "engine gỡ nút thắt thực thi ở Move" vẫn đứng được qua C − Acand (+23,3 điểm), nhưng phải nói rõ là đo dưới cổng
mà phần lớn bài Move không chạy test.

## E. Kế hoạch theo hạn (chốt code 25–26/11, hết chạy thí nghiệm 27/11)

- Hôm nay, 24/11: B1, B2, B7 (phân tích), chạy C1 và C2 song song (~1,5 giờ máy).
- 25/11: code C3 rồi chạy (~4 giờ); chạy C4' hoặc C4 qua đêm (~2–5 giờ); B3–B6.
- 26–27/11: C5' nếu còn máy; sửa paper và slide theo A1–A4.

# Phân công review tiểu luận

Nguồn tiểu luận được tách thành 22 tệp trong `tieuluan_src/phan/`. Mỗi tệp có một người phụ trách, và chỉ người đó sửa tệp. Người review ghi góp ý trên pull request, không sửa trực tiếp.

## Ai phụ trách tệp nào

| Người phụ trách | Tệp trong `tieuluan_src/phan/` | Nội dung | Người review |
|---|---|---|---|
| Nguyễn Nho Trung | `00_dinh_dang_va_bia`, `01_tom_tat`, `02_muc_luc_danh_muc`, `10_chuong1`, `61_ket_luan`, `81_phu_luc_b`, `82_phu_luc_c` | Bìa, lời cam kết, Tóm tắt, mục lục, Chương 1, mục 6.1, Phụ lục B và C | Lê Đình Quân |
| Nguyễn Nho Dũng | `20_chuong2`, `70_tai_lieu_tham_khao` | Chương 2, danh mục tài liệu | Phạm Duy Khánh |
| Lê Đình Quân | `52_rq1_kiem_toan_oracle`, `5A_thao_luan` | Mục 5.2, mục 5.10 | Dương Tiến Đạt |
| Dương Tiến Đạt | `30_chuong3`, `40_chuong4`, `51_thiet_lap`, `80_phu_luc_a` | Chương 3, Chương 4, mục 5.1, Phụ lục A | Nguyễn Phúc Nguyên |
| Nguyễn Thu Tươi | `55_56_rq4_noi_giao_uoc` | Mục 5.5, mục 5.6 | Nguyễn Nho Trung |
| Nguyễn Phúc Nguyên | `53_54_rq2_rq3`, `57_58_chi_phi_do_vung`, `59_gia_thuyet` | Mục 5.3, 5.4, 5.7, 5.8.1 đến 5.8.7, 5.9 | Nguyễn Thu Tươi |
| Phạm Duy Khánh | `588_kb11_model_khac`, `5B_de_doa`, `62_huong_phat_trien` | Mục 5.8.8, 5.11, 6.2 | Nguyễn Nho Dũng |

Tên tệp trong bảng bỏ đuôi `.html`.

## Cách làm

1. Lấy bản mới nhất và tạo nhánh riêng, ví dụ với Dũng:

   ```bash
   git switch main && git pull && git switch -c tieuluan/dung
   ```

2. Sửa các tệp của mình trong `tieuluan_src/phan/`.
3. Ghép và kiểm tra (trên Windows dùng `python` thay cho `python3`). Script báo tên tệp bị lỗi. Mở `tieuluan_src/tieuluan.html` bằng trình duyệt để xem.

   ```bash
   python3 tieuluan_src/ghep.py
   ```

4. Commit các tệp trong `phan/` của mình, push nhánh và mở pull request vào `main`. Chọn người review theo bảng trên.
5. Người review ghi góp ý trên pull request. Người phụ trách tự sửa theo góp ý.
6. Trung merge các pull request, chạy lại `ghep.py`, dựng PDF và commit PDF.

## Quy tắc để không ảnh hưởng đến nhau

- Không commit `tieuluan_src/tieuluan.html` (tệp ghép, đã có trong `.gitignore`).
- Không commit PDF trong nhánh cá nhân. Hai nhánh cùng sửa PDF thì git không gộp được.
- Muốn sửa phần của người khác thì nhắn người phụ trách, hoặc ghi góp ý trên pull request của họ.
- Giữ nguyên `id="..."` và các thẻ `<section>`, `</section>` ở đầu và cuối tệp. Một số cặp thẻ mở ở tệp này và đóng ở tệp khác.
- Đổi tiêu đề mục, thêm hoặc bỏ bảng, hình: báo Trung để sửa mục lục trong `02_muc_luc_danh_muc`. Nếu hai nơi lệch nhau, `ghep.py` báo lỗi.
- Không tự đánh lại số bảng, hình hay số tài liệu `[n]`. Các phần khác đang dẫn theo số hiện tại. Cần tài liệu mới thì báo Dũng thêm vào cuối danh mục.

## Số liệu dùng chung

Các số sau xuất hiện ở nhiều tệp. `ghep.py` không kiểm tra số liệu, nên nếu phát hiện một số sai thì báo cả nhóm trước khi sửa, để các phần cùng đổi.

| Số | Ý nghĩa | Phần gốc | Cũng có ở |
|---|---|---|---|
| 116/1.099 | Simple prompt qua cổng strict | 52 | 01, 10, 53_54, 55_56, 57_58, 59, 61 |
| 535/1.088 (49,2%) | Lời giải developer qua cổng | 52 | 01, 02, 10, 57_58, 59, 61 |
| 271 bài | Tập kiểm chứng được | 52 | 01, 02, 10, 57_58, 5A, 5B, 61, 62 |
| 37,8% | Prompt dựng lại | 51 | 52 |
| 276/1.095 | ReStep qua cổng strict | 53_54 | 01, 10, 55_56, 57_58, 59, 61 |
| +23,3 | C − Acand, giao ước gốc | 53_54 | 01, 10, 57_58, 59, 5A, 61 |
| +11,2 | C − Acand, giao ước mở rộng | 53_54 | 10, 55_56, 57_58, 59, 5A, 61 |
| +14,1 | B − A, Extract Method | 53_54 | 10, 57_58, 59, 5A, 61, 62 |
| 20–39%, 19,6% | Tỷ lệ khớp developer | 55_56 | 01, 10, 61 |
| κ = 0,87 | Đồng thuận đọc tay | 55_56 | 01, 5B, 61, 62 |
| 26,9 USD | Chi phí API | 51 | 57_58, 61 |

## Việc review cho mọi phần

- [ ] Số trong lời văn khớp với bảng cùng mục và với bản ghi trong `restep_work/`
- [ ] Mỗi bảng, hình được nhắc trong lời văn và câu nhận xét đúng với số trong bảng
- [ ] Trích dẫn `[n]` đúng tài liệu và tài liệu nói đúng điều câu văn viết
- [ ] Kết luận không rộng hơn dữ liệu: ghi rõ giao ước gốc hay mở rộng, toàn tập hay ngoài guava
- [ ] `python3 tieuluan_src/ghep.py` báo "Không có lỗi"

## Điểm cần xem riêng ở từng phần

| Người phụ trách | Điểm cần xem |
|---|---|
| Trung | Ngày ký trên lời cam kết còn ghi 09/12/2026; số trong Tóm tắt và mục 6.1 khớp Chương 5; Phụ lục C ghi đúng phần việc từng người |
| Dũng | Mục 2.1 chưa ghi ngày tìm tài liệu; số tài liệu qua từng bước lọc khớp nhật ký tìm kiếm |
| Quân | Mục 5.2.1 ghi đủ các khác biệt với bài báo gốc (cổng chấm, OpenRouter, prompt dựng lại); giọng văn mục 5.10 |
| Đạt | Mục 5.1.1 về prompt dựng lại (415 bài); công thức mục 3.3 khớp các đại lượng ở Bảng 5.6; lệnh ở Phụ lục A chạy được |
| Tươi | Bảng 5.10b khớp `final/MANUAL_REVIEW_SCORE.md`; Bảng 5.11 khớp `final/SUMMARY.md` |
| Nguyên | Bảng 5.7, 5.8, 5.13, 5.13b khớp `final/SUMMARY.md` và `restep_work/reports/CLUSTER_BOOTSTRAP.md`; kết luận ở Bảng 5.14 |
| Khánh | Bảng 5.13i khớp `restep_work/reports/KB11_models.md`; Bảng 5.16 và mục 6.2 nói đúng phạm vi KB11 |

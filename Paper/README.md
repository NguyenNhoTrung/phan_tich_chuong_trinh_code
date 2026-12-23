# Bài báo

| Tệp | Nội dung |
|---|---|
| [`BaiBao_ReStep_arXiv.pdf`](BaiBao_ReStep_arXiv.pdf) | Bài báo tiếng Anh, **bản chính thức được ưu tiên** |
| [`latex/`](latex/) | Mã nguồn LaTeX của bài báo. Nguồn nội dung duy nhất cho cả ba bản |
| [`icsme2027/`](icsme2027/) | **Bản nháp chưa gửi** theo khuôn ICSME 2027 Research Track (IEEEtran, ẩn danh): `main.tex` và PDF |
| [`jss/`](jss/) | **Bản nháp chưa gửi** theo khuôn Journal of Systems and Software (elsarticle): `main.tex`, `highlights.txt` và PDF |
| [`ban_tieng_viet/PAPER_ReStep_final.md`](ban_tieng_viet/PAPER_ReStep_final.md) | Bản tiếng Việt chi tiết. `make_tables.py` đối chiếu từng ô bảng của bản này với dữ liệu |

Dựng lại PDF (cần [tectonic](https://tectonic-typesetting.github.io)):

```bash
./Paper/latex/build.sh        # bản arXiv
./Paper/dung_noi_nop.sh       # bản ICSME 2027 và JSS
```

Hai bản ICSME và JSS lấy khuôn từ lịch sử kho (trước commit `646c7a3`) và dùng nội dung hiện tại trong `latex/`. Cả hai là bản nháp chuẩn bị sẵn, **chưa gửi** hội nghị/tạp chí nào; nhóm đã bỏ toàn bộ đoạn đánh dấu tiếng Việt. Việc còn lại trước khi nộp thật:

- ICSME: hiện 13 trang (thân bài kết thúc ở trang 11, cần rút gọn về ≤ 10 trang thân bài khi chuẩn bị nộp thật); tạo link dữ liệu ẩn danh (`anonymous.4open.science`) thay cho câu chờ trong mục *Data Availability*.
- JSS: hiện 42 trang (mức khuyến khích dưới 36); bổ sung DOI Zenodo khi phát hành chính thức.
- Không nộp hai nơi cùng lúc.

Bài chưa gửi arXiv hay hội nghị, tạp chí nào. Nhóm chỉ gửi sau khi thống nhất với giảng viên về nội dung và tư cách tác giả.

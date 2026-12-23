# Slide

| Tệp | Nội dung |
|---|---|
| [`ReStep_Bao_ve_KHMT01.pdf`](ReStep_Bao_ve_KHMT01.pdf), [`.pptx`](ReStep_Bao_ve_KHMT01.pptx) | Slide bảo vệ, có ghi chú cho người trình bày trong bản PPTX |
| `ReStep_Bao_cao_tien_do_lan_1.pptx`, `lan_2.pptx` | Slide tiến độ lần 1 và 2: **bản gốc lưu trữ lịch sử**, không chỉnh sửa |
| `ReStep_Bao_cao_tien_do_lan_3.pptx` | Bản gốc báo cáo ngày 25/11/2026 (khôi phục từ commit `c65e96c`), có **trang đính chính ở slide 1 (ngày 23/12/2026)** chỉ rõ bảng KB11 dự phóng ở slide 28–29 và bản thay thế chính thức |
| `ReStep_Bao_cao_tien_do_lan_4.pptx` | Bản gốc báo cáo ngày 09/12/2026 (khôi phục từ commit `c65e96c`), có **trang đính chính ở slide 1 (ngày 23/12/2026)** chỉ rõ bảng KB11 dự phóng ở slide 4–6, 9 và bản thay thế chính thức |
| [`nguon_slide_tien_do/`](nguon_slide_tien_do/) | Nguồn của slide tiến độ |
| `Template_Bao_cao_cuoi_ky.pptx` | Mẫu slide |

## Kịch bản demo

Chạy từ thư mục gốc của repo. Thử trước trên máy trình chiếu.

| Bước | Lệnh | Kết quả | Cần |
|---|---|---|---|
| 1. Tái lập kết quả chính | `bash Code/replay.sh` | Bốn dòng `KHỚP`; ReStep 276 so với simple prompt 116 bài | Python ≥ 3.10 |
| 2. Chạy engine và xem hai phản ví dụ | `python3 Code/experiments/phan_vi_du_field_lift.py` | In mã trước và sau cho cả nâng field (`1 → 0`) và khởi tạo tĩnh (`42 → Target init / 42`), cả hai đều `Hành vi ĐỔI` | Thêm JDK |
| 3. Xem bằng chứng của một khẳng định | Mở [`../Evidence/README.md`](../Evidence/README.md) | Từ khẳng định đến dữ liệu và script | – |

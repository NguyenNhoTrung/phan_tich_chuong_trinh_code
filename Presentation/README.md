# Slide

| Tệp | Nội dung |
|---|---|
| [`ReStep_Bao_ve_KHMT01.pdf`](ReStep_Bao_ve_KHMT01.pdf), [`.pptx`](ReStep_Bao_ve_KHMT01.pptx) | Slide bảo vệ, có ghi chú cho người trình bày trong bản PPTX |
| `ReStep_Bao_cao_tien_do_lan_1.pptx` đến `lan_4.pptx` | Slide tiến độ, giữ để minh chứng. Số liệu trong đó có thể đã cũ |
| [`nguon_slide_tien_do/`](nguon_slide_tien_do/) | Nguồn của slide tiến độ |
| `Template_Bao_cao_cuoi_ky.pptx` | Mẫu slide |

## Kịch bản demo

Chạy từ thư mục gốc của repo. Thử trước trên máy trình chiếu.

| Bước | Lệnh | Kết quả | Cần |
|---|---|---|---|
| 1. Tái lập kết quả chính | `bash Code/replay.sh` | Bốn dòng `KHỚP`; ReStep 276 so với simple prompt 116 bài | Python ≥ 3.10 |
| 2. Chạy engine và xem phản ví dụ | `python3 Code/experiments/phan_vi_du_field_lift.py` | In mã trước và sau, `Hành vi ĐỔI` | Thêm JDK |
| 3. Xem bằng chứng của một khẳng định | Mở [`../Evidence/README.md`](../Evidence/README.md) | Từ khẳng định đến dữ liệu và script | – |

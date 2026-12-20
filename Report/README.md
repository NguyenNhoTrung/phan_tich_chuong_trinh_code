# Báo cáo tiểu luận

| Tệp | Nội dung |
|---|---|
| [`TieuLuan_ReStep_KHMT01_IT5440.pdf`](TieuLuan_ReStep_KHMT01_IT5440.pdf) | Báo cáo chính thức |
| [`src/phan/`](src/phan/) | Nguồn chỉnh sửa được (HTML), mỗi phần một tệp |
| [`src/build_pdf.sh`](src/build_pdf.sh) | Ghép các phần, kiểm tra liên kết và dựng PDF |

Dựng lại (cần Chrome hoặc Chromium, và [uv](https://docs.astral.sh/uv/) để điền số trang mục lục):

```bash
./Report/src/build_pdf.sh
```

Kiểm tra liên kết và tham chiếu mà không dựng PDF: `python3 Report/src/ghep.py --kiem`.

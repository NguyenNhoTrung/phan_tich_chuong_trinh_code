# Cài đặt

Mọi lệnh chạy từ thư mục `Code/`.

## 1. Cần gì cho việc nào

| Việc | Python | JDK | Maven | Gói SWE-Refactor | 18 kho Java | Khóa API |
|---|---|---|---|---|---|---|
| Phát lại thống kê (`replay.sh`) | ≥ 3.10 | – | – | – | – | – |
| Phản ví dụ của engine | ≥ 3.10 | ≥ 8 (đã thử 17) | – | – | – | – |
| Bộ test | ≥ 3.10, scipy, pytest | – | – | 3 test cần, thiếu thì tự bỏ qua | – | – |
| Sinh mọi bảng (`make_tables.py`, `summarize.py`) | ≥ 3.10, scipy | – | – | Có | – | – |
| Chấm lại hoặc chạy mới | ≥ 3.10, scipy | 8, 11, 17, 21 | 3.9.9 | Có | Có | Có (trừ nhánh D, Z) |

Phiên bản thư viện khóa trong `uv.lock`: scipy (≥ 1.11), pytest (≥ 8). Công cụ chấm: RefactoringMiner 3.0.10, JDK Temurin.

## 2. Cài phần Python

```bash
git clone https://github.com/NguyenNhoTrung/phan_tich_chuong_trinh_code.git
cd phan_tich_chuong_trinh_code/Code
python3 -m venv .venv && . .venv/bin/activate
pip install "scipy>=1.11" "pytest>=8"
python -m pytest -q restep_pilot/tests experiments/test_manual_review.py
```

Kết quả mong đợi: `47 passed, 3 skipped` khi chưa có gói SWE-Refactor, `50 passed` khi đã có.

## 3. Gói dữ liệu SWE-Refactor

Nguồn: Zenodo v4, DOI [10.5281/zenodo.23194601](https://doi.org/10.5281/zenodo.23194601), tệp `SWE-Refactor.zip` (233 MB, MD5 `1490e8c840c52a26355d701831f32baf`). Tải tệp từ trang Zenodo, kiểm tra MD5, giải nén, rồi đặt biến trỏ tới thư mục chứa `pure_refactoring_data.json`:

```bash
export SWEREF_PAPER=/duong/dan/toi/thu_muc_chua_pure_refactoring_data
```

## 4. Môi trường build Java (chỉ khi chấm lại hoặc chạy mới)

```bash
bash restep_work/setup_linux.sh     # Linux: JDK 8/11/17/21 + Maven 3.9.9 + clone 18 kho, không cần sudo
cp .env.example .env                # điền OPENROUTER_API_KEY nếu gọi LLM; .env không được commit
```

macOS: xem chú thích JDK trong `.env.example`.

## 5. Đã kiểm tra ở đâu

| Môi trường | Đã kiểm tra |
|---|---|
| Linux (theo `RUNBOOK.md`) | Các lượt chạy chính với gpt-4o-mini |
| macOS 26.5 (Apple Silicon), Python 3.12.14, scipy 1.18.1, pytest 9.2.0 | Clone sạch, venv mới: test, `replay.sh`, phản ví dụ, `make_tables.py --strict` (20/12/2026) |
| Máy của một thành viên khác | Chưa có biên bản |

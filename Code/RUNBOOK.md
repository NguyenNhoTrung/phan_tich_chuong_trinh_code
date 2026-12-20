# ReStep: cách chạy toàn bộ thí nghiệm (Linux)

Giao thức và lý do của từng bước: [`../Evidence/PREREGISTRATION.md`](../Evidence/PREREGISTRATION.md). Mọi lệnh chạy từ thư mục `Code/`.

## 0. Cài đặt môi trường (một lần, không cần sudo)

```bash
bash restep_work/setup_linux.sh          # JDK 8/11/17/21 (Temurin) + Maven 3.9.9 + clone đầy đủ 18 repo
uv venv .venv-linux && uv pip install -p .venv-linux scipy pytest
PY=.venv-linux/bin/python
$PY -m pytest -q restep_pilot/tests      # mọi test phải qua; 3 test tự bỏ qua nếu thiếu gói SWE-Refactor
```

`config.py` tự dùng `restep_work/jdks/linux/*` và `restep_work/tools/maven` khi đường dẫn JDK trong `.env` không tồn tại
(vd `.env` của máy macOS). Không cần sửa `.env`.

Biến môi trường:

| Biến | Mặc định | Ý nghĩa |
|---|---|---|
| `RESTEP_SLOTS` | 4 | số worktree song song mỗi project (mỗi nhóm `build` / `rm`) |
| `RESTEP_POOL` | (trống) | nhóm worktree riêng cho một lượt chạy (vd kiểm tra tuần tự) |
| `RESTEP_BUILD_TIMEOUT` | 3600 | giây |
| `RESTEP_T0` | 0 | T0 (epoch giây) cho `--total-usd`; nên đặt bằng thời điểm bắt đầu đợt chạy có ngân sách chung |
| `RESTEP_TIMEOUT_REAL_RATIO` | 0.33 | S1.2: tỷ lệ của giới hạn build dùng để coi quá giờ lặp lại là thất bại thật |

## 1. Build trước (tải thư viện, phát hiện commit không build được)

```bash
RESTEP_SLOTS=16 $PY -m restep_pilot.prewarm --per-commit --workers 96
```
Chạy lại cùng lệnh để làm lại các cặp lỗi (cặp đã OK sẽ bỏ qua). Kết quả: `restep_work/prewarm.jsonl`.

## 2. Cổng 0: harness có đáng tin không

```bash
# P1: commit thật của developer, RM + build/test 3 lần (test chập chờn)
RESTEP_SLOTS=16 $PY -m restep_pilot p1 --ids-file restep_work/ids_full1099.txt --repeats 3 --workers 40
# P4: chấm lại đầu ra simple prompt đã công bố (yêu cầu khớp RM >= 95%)
$PY -m restep_pilot audit-harness --ids-file restep_work/ids_p4_60.txt --level rm
# Tuần tự = song song (yêu cầu: khác = 0)
RESTEP_POOL=seq RESTEP_SLOTS=1 $PY -m restep_pilot run --name equiv_seq --ids-file restep_work/ids_equiv20.txt \
    --arms D,Z --level build --workers 1 --backend mock
RESTEP_SLOTS=16 $PY -m restep_pilot run --name equiv_par --ids-file restep_work/ids_equiv20.txt \
    --arms D,Z --level build --workers 16 --backend mock
$PY -m restep_pilot compare-runs --a equiv_seq --b equiv_par
```

## 3. Cổng 1: engine không LLM trên 431 Move

```bash
$PY -m restep_pilot ranker --contract original --ids-file restep_work/move_all431.txt   # P3 + Recall@k
$PY -m restep_pilot ranker --contract extended --ids-file restep_work/move_all431.txt
for c in original extended; do
  RESTEP_SLOTS=16 $PY -m restep_pilot run --name gate1_DZ_$c --contract $c --ids-file restep_work/move_all431.txt \
      --arms D,Z --level build --workers 24 --backend mock
  $PY -m restep_pilot report --name gate1_DZ_$c --contract $c --metric official --compare "Z>D"
done
```

## 4. Cổng 2: Pilot 200, mọi nhánh, 3 lần (tốn LLM, ~vài USD)

```bash
$PY -m restep_pilot sample --n 37   # restep_work/pilot_order_v2.json: 37/tầng (loại × dạng Move) = 200 instance
for c in original extended; do for r in 0 1 2; do
  RESTEP_SLOTS=16 $PY -m restep_pilot run --name pilot_$c --contract $c --n 37 --rep $r \
      --arms A,Acand,B,C,D,Z,CFL,BoN --level build --inner-level rm --budget 3 --max-verify 3 \
      --workers 24 --max-usd 20
done; done
$PY -m restep_pilot report --name pilot_original --contract original --metric official \
    --compare "Acand>C,A>Acand,A>B,CFL>C,BoN>C,Z>C"
```

## 5. Cổng 3: Full

Như Cổng 2 với `--ids-file restep_work/ids_full1099.txt`, nhánh `A,Acand,C,CFL` (+`BoN` nếu ngân sách cho phép), `--rep 0`,
thêm `--total-usd 20 --since $RESTEP_T0`. Xong thì chạy `gate-check` (mục Tiêu chí dừng).

## 6. KB11: đổi model (GPT-4o, Llama 3.3 70B, Sonnet 5.5)

Mục đích: xem engine viết mã có còn hơn LLM tự viết khi đổi model không. Mẫu 200 bài Move, nhánh Acand và C, cùng giao thức với
`full_original`: giao ước gốc, k = 5, `--budget 3 --max-verify 3`, rep 0.

```bash
unzip de_bai_200_bai.zip -d goi      # 400 đề; <GOI> dưới đây là thư mục vừa giải nén
# 1. Lấy câu trả lời: chạy chay.py trong <GOI> (bản gốc: restep_work/kb11_chay.py)
export BASE_URL=https://openrouter.ai/api/v1 MODEL=openai/gpt-4o API_KEY=...
python3 chay.py
# 2. Build và chấm bằng harness của nhóm
$PY restep_work/kb11_cham.py kiem-tra --goi <GOI>
$PY restep_work/kb11_cham.py cham     --goi <GOI> --ten <model>
# 3. Sinh bảng
python3 restep_work/kb11_table.py > restep_work/reports/KB11_models.md
```

Hướng dẫn đầy đủ: `restep_work/HUONG_DAN_CHAY.md`. Câu trả lời của Sonnet 5.5 lấy ngoài pipeline và chấm bằng
`restep_work/score_external.py`. Thư mục từng lượt chạy: `../Evidence/DATA_AVAILABILITY.md` mục 2.

## 7. Sinh mọi bảng của bài báo và đối chiếu số

Không gọi LLM, không build. Cần venv ở mục 0 và gói dữ liệu SWE-Refactor (`SWEREF_PAPER`).

```bash
$PY -I restep_work/make_tables.py            # ghi restep_work/reports/TABLES.md, in các ô lệch với bài
$PY -I restep_work/make_tables.py --strict   # mã thoát 1 nếu bài còn số không khớp dữ liệu
```

Bảng nào thiếu lượt chạy từng bài được ghi "THIẾU DỮ LIỆU". Các lượt độ vững đã khôi phục (14/12); Bảng 13 (KB11)
sinh riêng bằng `python3 restep_work/kb11_table.py > restep_work/reports/KB11_models.md`.

## Tiêu chí dừng (mục 9, 24/11/2026)

`run` dừng nhận việc mới, dừng các việc đang chạy ở lời gọi LLM kế tiếp, và thoát với mã 3 khi gặp một trong các điều kiện:

| Mã | Điều kiện | Tùy chọn |
|---|---|---|
| S2.1 | Chi phí cộng dồn từ T0 (đọc `llm_cache`) chạm trần | `--total-usd 20 --since $RESTEP_T0` |
| S2.2 | Chi phí của lượt này chạm trần | `--max-usd` |
| S2.3 | INFRA > 20% trong 200 lần chạy đầu gần nhất | `--infra-threshold`, `--infra-window` (`--infra-threshold 1` để tắt) |
| S2.4 | Model API trả về đổi giữa lượt, hoặc không chứa chuỗi mong đợi | `--expect-served` |
| AuthError | Key sai hoặc hết credit | |

Ở mức từng bài: lỗi API được chạy lại tối đa `--max-error-retries` lần (HTTP 400 không chạy lại), và build quá giờ ở mọi lần thử được ghi thành thất bại thật nếu bản build tham chiếu chạy nhanh (S1.2). Hàng đợi mặc định xáo trộn theo `--order-seed`, nên cắt giữa chừng vẫn còn một mẫu ngẫu nhiên.

Kiểm tra cổng sau khi chạy (mã thoát 1 nếu không đạt):

```bash
$PY -m restep_pilot gate-check --name full_original,full_original_Bfix   # Cổng 3 + điều kiện Cổng 4 (H1)
$PY restep_work/replay_stops.py full_original                             # phát lại tiêu chí dừng trên log đã lưu
```

## Ghi chú vận hành

- Lượt chạy bị ngắt: chạy lại đúng lệnh; bản ghi đã xong được bỏ qua, bản ghi `infra_error` được thử lại (tối đa 3 lần).
- Log build đầy đủ của mọi build thất bại: `restep_work/build_logs/<project>/<hash>.log` (đường dẫn có trong `message`).
- Không chạy hai lượt **cùng `--name`** đồng thời.

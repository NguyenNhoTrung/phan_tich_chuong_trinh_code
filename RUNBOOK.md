# ReStep: cách chạy toàn bộ thí nghiệm (Linux)

Giao thức và lý do của từng bước: `PREREGISTRATION.md`. Mọi lệnh chạy từ thư mục `research_reasoning/`.

## 0. Cài đặt môi trường (một lần, không cần sudo)

```bash
bash restep_work/setup_linux.sh          # JDK 8/11/17/21 (Temurin) + Maven 3.9.9 + clone đầy đủ 18 repo
uv venv .venv-linux && uv pip install -p .venv-linux scipy pytest
PY=.venv-linux/bin/python
$PY -m pytest -q restep_pilot/tests      # 20 test offline phải qua
```

`config.py` tự dùng `restep_work/jdks/linux/*` và `restep_work/tools/maven` khi đường dẫn JDK trong `.env` không tồn tại
(vd `.env` của máy macOS). Không cần sửa `.env`.

Biến môi trường:

| Biến | Mặc định | Ý nghĩa |
|---|---|---|
| `RESTEP_SLOTS` | 4 | số worktree song song mỗi project (mỗi nhóm `build` / `rm`) |
| `RESTEP_POOL` | (trống) | nhóm worktree riêng cho một lượt chạy (vd kiểm tra tuần tự) |
| `RESTEP_BUILD_TIMEOUT` | 3600 | giây |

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

Như Cổng 2 với `--ids-file restep_work/ids_full1099.txt`, nhánh `A,Acand,C,CFL` (+`BoN` nếu ngân sách cho phép), `--rep 0`.

## Ghi chú vận hành

- Lượt chạy bị ngắt: chạy lại đúng lệnh; bản ghi đã xong được bỏ qua, bản ghi `infra_error` được thử lại (tối đa 3 lần).
- Log build đầy đủ của mọi build thất bại: `restep_work/build_logs/<project>/<hash>.log` (đường dẫn có trong `message`).
- Không chạy hai lượt **cùng `--name`** đồng thời.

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

## 6. KB7: đổi model (Qwen2.5-Coder-7B, GPT-4o, o3-mini)

Mục đích: xem kết luận ở Move (engine viết mã hơn LLM tự viết khi cùng danh sách lớp) có giữ với model yếu hơn và
mạnh hơn gpt-4o-mini không. Cùng giao thức với `full_original`: giao ước gốc, `--level build --inner-level rm
--budget 3 --max-verify 3 --rep 0`.

```bash
$PY -m restep_pilot models                    # bảng model: id gửi lên, giá, endpoint
$PY -m restep_pilot.check_model --kb7         # BẮT BUỘC trước khi chạy: endpoint có phục vụ đúng model không
DRY=1 bash restep_work/run_kb7_models.sh      # in các lệnh sẽ chạy, không gọi LLM
PY=$PY bash restep_work/run_kb7_models.sh     # chạy thật: 3 model × {431 Move: A, Acand, C; 1.099: A, C}
$PY restep_work/kb7_table.py > restep_work/reports/KB7_models.md
```

Chạy từng phần: `MODELS="gpt-4o" SETS="move" bash restep_work/run_kb7_models.sh`. Kết quả từng bài:
`restep_work/runs/kb7_<qwen7b|gpt4o|o3mini>_<move|full>/results.jsonl`.

| Việc | Cách làm |
|---|---|
| Thêm hoặc sửa model | `restep_pilot/models.py` (khóa, id gửi lên, giá, model suy luận hay không) |
| Id hoặc giá trên OpenRouter khác bảng | `RESTEP_ROUTE_<KEY>=...`, `RESTEP_PRICE_<KEY>=vào,ra` trong `.env` (xem `.env.example`) |
| Chạy Qwen cục bộ (vLLM, Ollama) | `RESTEP_BASEURL_QWEN2_5_CODER_7B_INSTRUCT=http://localhost:8000/v1`; khi đó giá tính là 0 |
| Trần chi phí mỗi lượt | mặc định trong `cap_for` của script; ghi đè bằng `MAX_USD=...` |

Lưu ý khi đọc kết quả:

- **o3-mini là model suy luận:** không nhận `temperature` và `seed`. Nhánh BoN (nếu chạy thêm) chỉ đa dạng nhờ không
  đặt seed, nên không so trực tiếp với BoN ở temperature 0,8 của các model khác.
- **Qwen 7B không dùng `response_format=json_object`:** nhánh C dựa vào prompt để nhận JSON. Tỷ lệ C rơi về đường dự
  phòng vì JSON hỏng phải báo cáo riêng (trường `route` trong bản ghi).
- **Model không có giá thì `run` từ chối chạy** khi có `--max-usd`/`--total-usd` (trước đây trần chi phí lặng lẽ vô
  hiệu). Thêm giá, hoặc `--allow-unpriced` nếu chấp nhận.
- **Bảng chỉ có số khi có lượt chạy ở `restep_work/runs/`.** `kb7_table.py` in "chưa chạy" cho model chưa có bản ghi
  từng bài và "dở x/n" cho lượt chạy dở. Các khoảng trong `restep_work/kb7_results.json` là **kết quả thật** (mức
  thấp–cao qua các lần chạy của cùng nhánh); trong repo này ghi lại các số tổng hợp dưới đây, và chỉ dùng được cho
  `--summary`, không cho so sánh ghép cặp.

## 7. Sinh mọi bảng của bài báo và đối chiếu số

Không gọi LLM, không build. Cần venv ở mục 0 và gói dữ liệu SWE-Refactor (`SWEREF_PAPER`).

```bash
$PY -I restep_work/make_tables.py            # ghi restep_work/reports/TABLES.md, in các ô lệch với bài
$PY -I restep_work/make_tables.py --strict   # mã thoát 1 nếu bài còn số không khớp dữ liệu
```

Bảng nào thiếu lượt chạy từng bài (extract_v5, fair_noRM_*, fmt_*, pilot_extended, kb7_*) được ghi "THIẾU DỮ LIỆU";
khôi phục theo `final/DATA_AVAILABILITY.md` rồi chạy lại.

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

# ReStep Engine: pipeline chi tiết và cách dùng

Nov 18, 2026 · @Nguyễn Kim Cường · cập nhật 25/11/2026 (thêm engine Extract, đối chiếu với mã nguồn)

## Tổng quan

Engine là chương trình viết tay, không gọi LLM, chuyển một method sang lớp đích theo công thức cố định *static-delegate*. Trong ReStep, LLM chỉ chọn lớp đích; engine viết mã. Code: `restep_pilot/engine.py` (khoảng 430 dòng), được gọi từ `restep_pilot/arms.py`.

- **Phạm vi:** Move Method và Move And Rename Method (`engine.py`); Extract Method khi bật cờ `--extract-engine` (`engine_extract.py`, mặc định tắt để các run cũ không bị trộn). Inline, Extract And Move, Move And Inline chưa có engine, nên đi đường LLM tự viết: nhánh C gửi đúng prompt của A và, do khóa bộ nhớ đệm LLM không gồm tên nhánh, nhận lại đúng câu trả lời đã lưu của A (618/668 bài ở `full_original`).
- **Đầu vào:** một instance SWE-Refactor (method gốc, file nguồn, commit trước refactoring) và một lớp đích.
- **Đầu ra:** đúng ba trường của định dạng prompt gốc — đường dẫn file đích, method đã chuyển, method gốc sau sửa. Nhờ vậy đầu ra engine được chấm bằng cùng harness với đầu ra LLM.
- **Trên 1.099 bài (Full, giao ước gốc):** 346 bài đi đường engine, 85 bài rơi về dự phòng LLM, 668 bài là loại chưa có engine.

## Pipeline end-to-end của nhánh C

Mỗi bài Move đi qua sáu bước; chỉ bước 3 gọi LLM, trừ khi rơi về dự phòng (hàm `arm_C`, `arms.py`).

![Nhánh C (ReStep) · 6 bước, 1 vòng thử, 1 đường dự phòng](ReStep_Engine_Pipeline.png)

Vòng thử đếm số lần gọi bộ kiểm tra: ứng viên bị engine từ chối ở bước 4 không tốn lượt. Kiểm tra trong vòng dừng ở RefactoringMiner, không build, không test.

## Bước 1 — Liệt kê và chấm điểm ứng viên

Hàm `enumerate_candidates` (`engine.py:355`) trả về danh sách lớp đích đã sắp theo điểm, không gọi LLM. Danh sách file Java đọc ở commit trước refactoring (`repo.list_java_files`), lớp con lấy từ `repo.subclasses_of`.

**Loại ngay:** chính file nguồn; file khác module; file test khi method ở mã chính; `package-info.java`, `module-info.java`; lớp không có dấu hiệu nào dưới đây.

**Điểm** = tổng trọng số × giá trị dấu hiệu (`DEFAULT_WEIGHTS`, `engine.py:324`):

| Dấu hiệu | Giá trị | Trọng số |
| --- | --- | --- |
| Lớp test của một lớp mà method nhắc tới (method ở mã test) | 0/1 | 3,0 |
| Method gọi sang lớp đó (`invokedMethodSet`) | 0/1 | 2,5 |
| Kiểu tham số | 0/1 | 2,0 |
| Lớp cha | 0/1 | 2,0 |
| Kiểu của field mà method dùng | 0/1 | 1,5 |
| Lớp con | 0/1 | 1,5 |
| Số lần tên lớp xuất hiện trong thân method | 0–5 | 1,0 |
| Kiểu trả về | 0/1 | 0,8 |
| Cùng package | 0/1 | 0,7 |
| Tên kết thúc bằng Utils, Helper, Support | 0/1 | 0,6 |
| Cặp test cùng từ gốc với lớp nguồn | 0/1 | 0,5 |
| *Chỉ luật mở rộng:* lớp bao ngoài cùng file | 0/1 | 1,0 |
| *Chỉ luật mở rộng:* lớp lồng cùng file | 0/1 | 1,0 |

Hai trọng số cùng file được ghi là tiên nghiệm, không chỉnh trên benchmark. Hòa điểm thì sắp theo đường dẫn rồi tên kiểu, nên kết quả tất định.

**Độ chính xác của bộ xếp hạng** (431 bài Move, so với lớp đích của lập trình viên): Recall@1 = 0,10 và Recall@5 = 0,17 ở giao ước gốc; 0,20 và 0,66 ở giao ước mở rộng. Chạy lại bằng lệnh `ranker` (mục Cách chạy).

## Bước 2 — Lọc tiền điều kiện

Hàm `_feasible` (`arms.py`) chạy thử `engine.sd_move` trên tối đa 15 ứng viên điểm cao nhất và giữ tối đa k = 5 ứng viên khả thi. Danh sách này dùng chung cho C và Acand, nên hai nhánh nhận cùng thông tin. Ứng viên chỉ vướng trùng tên (`name_clash_in_target`) vẫn được giữ, vì Move And Rename có thể đổi tên để tránh.

Các lý do từ chối của `sd_move` (`engine.py:109`), mỗi lý do được ghi lại để đếm:

| Nhóm | Mã lý do | Ý nghĩa |
| --- | --- | --- |
| Nguồn | `constructor`, `abstract`, `interface_abstract` | Method không chuyển được thành static |
| Nguồn | `uses_super`, `this_ctor_call` | Phụ thuộc vào kế thừa hoặc constructor của lớp cũ |
| Nguồn | `static_uses_instance`, `anonymous_class_with_self` | Không viết lại được `this` cho đúng |
| Đích | `target type not found`, `target_is_annotation` | Không có kiểu nhận hợp lệ |
| Đích | `same_class`, `name_clash_in_target` | Chuyển vào chính nó, hoặc trùng tên và số tham số |
| Đích | `main_to_test` | Không chuyển mã chính sang mã test |
| Truy cập | `inaccessible_field_write`, `inaccessible_method` | Ghi vào field, hoặc gọi method, mà lớp đích không truy cập được |
| Truy cập | `source_class_not_visible` | Lớp đích không nhìn thấy lớp nguồn để nhận tham số `self` |

Một số trường hợp không bị từ chối mà chỉ gắn cờ để build quyết định: `static_in_inner_class` (chỉ hợp lệ từ Java 16), `cross_module`, `was_override`, `dropped_synchronized`, `inherited_member_guess`. Trên 431 bài Move, lớp đích của lập trình viên qua được tiền điều kiện ở 313 bài.

## Bước 3 — Biến đổi static-delegate

Khi tiền điều kiện qua, `sd_move` dựng method mới ở lớp đích và thay thân method cũ bằng một lời gọi chuyển tiếp. Không chỗ gọi nào trong dự án bị sửa.

Ví dụ chuyển `Order.discount()` sang `PricePolicy`, với `policy` cùng package và `total` là private:

```java
// Trước
class Order {
    PricePolicy policy;
    private double total;
    double discount() { return policy.rate() * total; }
}

// Sau — lớp đích
class PricePolicy {
    public static double discount(pkg.Order self, double total) {
        return self.policy.rate() * total;
    }
}

// Sau — lớp nguồn
class Order {
    PricePolicy policy;
    private double total;
    double discount() {
        return pkg.PricePolicy.discount(this, total);
    }
}
```

Quy tắc viết lại, theo thứ tự code áp dụng:

1. Tham chiếu tới thành viên instance của lớp cũ (kể cả `this`) thành `self.x`, và thêm tham số đầu `A self`.
2. Thành viên static của lớp cũ thành `pkg.A.x`.
3. Field lớp đích không truy cập được nhưng chỉ được đọc: nâng thành tham số, truyền giá trị từ chỗ gọi delegate.
4. Method helper private: truyền qua method reference (`this::helper`) với kiểu functional interface phù hợp; cờ `lifted_private_method`.
5. Thứ tự tham số: `self`, tham số gốc, field được nâng, helper được nâng, varargs cuối cùng.
6. Giữ javadoc, `throws`, tham số kiểu generic, và một số annotation (`@SuppressWarnings`, `@Deprecated`, `@Nullable`…); bỏ `synchronized`.
7. Delegate gọi lớp đích bằng tên đầy đủ có package, nên không phải thêm import vào lớp cũ.
8. Lớp đích được thêm import cho các kiểu lồng và static import mà method dùng; nếu cùng file thì không thêm.
9. Move And Rename: dùng `new_name` do LLM trả về cho method ở lớp đích.

Kết quả là `Fields(target_file_path, moved_code, refactored_code, extra_target_imports, target_type)`. Harness ghép `moved_code` vào trước dấu `}` cuối của kiểu đích, giống cách ghép đầu ra LLM.

## Bước 4–5 — Vòng kiểm tra, chấm cuối, dự phòng

Hàm `_engine_try` (`arms.py`) duyệt ứng viên theo thứ tự LLM xếp, gọi `sd_move`, rồi kiểm tra đầu ra bằng `harness.verify(up_to="rm")`. Ứng viên đầu tiên qua thì dừng; tối đa `--max-verify` = 3 lần gọi bộ kiểm tra.

Thang kiểm tra của harness (`harness.py`), dừng ở tầng đầu tiên trượt:

| Tầng | Kiểm tra | Thời gian | Trong vòng | Chấm cuối |
| --- | --- | --- | --- | --- |
| L0 parse | Tách được các khối, ngoặc cân | \~0 s | Có | Có |
| L1 struct | File đích tồn tại, method `public static`, có lời gọi sang | \~0 s | Có | Có |
| L2 rm | RefactoringMiner phát hiện đúng loại | 5–30 s | Có | Có |
| L3 build | `compileCommand` của benchmark: build + test | 3–25 phút | Không | Có |

- **Chấm cuối** (`_finish`): chạy lại đủ L0–L3 với `--level build`, giống nhau cho mọi nhánh; đồng thời tính `aligned` (khớp lớp đích của lập trình viên) và `aligned_success`.
- **Dự phòng:** nếu không ứng viên nào qua và còn ngân sách gọi LLM (`--budget` = 3), LLM tự viết mã bằng prompt gốc kèm lớp đích nó đã xếp đầu (nếu không có ứng viên khả thi nào thì là top-1 của heuristic). Vì vậy C dùng tối đa 2 lời gọi LLM. Đầu ra này đi thẳng vào chấm cuối, không qua vòng kiểm tra; `route = "fallback"`.
- **Loại chưa có engine:** một lời gọi LLM với đúng prompt của A; `route = "no_engine"`. Kết quả trùng A (xem Tổng quan).

Các nhánh khác dùng engine theo cách sau:

| Nhánh | Ai chọn lớp đích | Ứng viên được thử | Vòng kiểm tra | Lời gọi LLM |
| --- | --- | --- | --- | --- |
| C (ReStep) | LLM xếp hạng tối đa 5 ứng viên khả thi | Theo thứ tự LLM | Tối đa 3 lần | 1, thêm 1 nếu dự phòng |
| Z | Thuật toán xếp hạng bước 1 | 10 ứng viên đầu, theo điểm | Tối đa 3 lần | 0 |
| D | Lời giải của lập trình viên | 1 (lớp đích thật) | Không | 0 |
| Acand | LLM, có cùng danh sách ứng viên của C | Không dùng engine | Không | 1 |

Lưu ý khi so sánh: C và Z có vòng kiểm tra bằng RefactoringMiner, còn D và Acand thì không. Vì vậy C so với Acand đổi cùng lúc hai thứ: người viết mã và việc được thử lại. Lượt `fair_noRM_*` (24/11) tách hai yếu tố này: chạy C và Z với `--inner-level struct --max-verify 1`, C chỉ mất 5 bài (gốc, 178 → 173) và 8 bài (mở rộng, 212 → 204), và vẫn hơn Acand +22,1 điểm % ở giao ước gốc. Lợi ích của C so với Acand vì vậy đến từ người viết mã, không phải từ vòng thử.

## Engine Extract (`engine_extract.py`, cờ `--extract-engine`)

Thêm ngày 24/11. Cùng công thức: liệt kê ứng viên tất định, LLM xếp hạng, engine thực thi, vòng kiểm tra ≤ 3 lần tới RefactoringMiner.

1. **Ứng viên** (`fragments`): mọi dãy câu lệnh liên tiếp trong mọi khối, dài tối đa 60 câu lệnh, trừ đoạn bằng toàn bộ thân method. Không tách bên trong `switch`.
2. **Khả thi** (`analyze`):
   - không có `break`/`continue` thoát khỏi đoạn, không có `yield`;
   - `return` chỉ được phép nếu đoạn là đuôi của khối cấp cao nhất (lời gọi thành `return m(...)`);
   - biến vào có kiểu biết được (không `var`, không tham số lambda không khai kiểu, không multi-catch);
   - tối đa một giá trị ra, và biến ra khai báo ngoài đoạn phải đã có khởi tạo.
3. **Thực thi** (`apply`): method mới `private` (thêm `static` nếu method gốc static), giữ type params và `throws`, đặt ngay sau method gốc; tên trùng thì thêm hậu tố số.
4. **Các nhánh:** C nhận danh sách k đoạn kèm số dòng, LLM trả ranking và một tên mới; Acand nhận cùng danh sách trong prompt gốc và tự viết mã; Z thử 10 đoạn đầu theo heuristic `score` với tên `do<LờiGọiĐầuTiên>`; D chọn đoạn khả thi có Jaccard câu lệnh lớn nhất với đoạn developer (ngưỡng ≥ 0,5) và dùng tên của developer.
5. **Kết quả** (`runs/extract_v5`, 441 bài): D 111/418, Z 129/427 thành công chính thức; AS D 75, Z 11. C và Acand mới có 112/441 bài do lỗi HTTP 400 của OpenRouter (xem Phụ lục C của paper).
6. **Lưu ý:** hàm `best_match` có docstring nói dùng cho D nhưng là mã chết; `self.loops` có cả `switch`, nên `continue` trong `switch` nhắm vòng lặp ngoài đoạn có thể bị chấp nhận sai.

## Cách chạy

Mọi lệnh chạy từ thư mục `research_reasoning/` (chi tiết trong `RUNBOOK.md`).

1. **Cài môi trường một lần:** JDK 8/11/17/21, Maven, clone 18 repo, rồi chạy 20 test offline.

```bash
bash restep_work/setup_linux.sh
uv venv .venv-linux && uv pip install -p .venv-linux scipy pytest
PY=.venv-linux/bin/python
$PY -m pytest -q restep_pilot/tests
```

2. **Build trước** để tải thư viện và bắt commit không build được: `RESTEP_SLOTS=16 $PY -m restep_pilot.prewarm --per-commit --workers 96`.
3. **Kiểm tra bộ xếp hạng và tiền điều kiện, không tốn LLM:**

```bash
$PY -m restep_pilot ranker --contract original --ids-file restep_work/move_all431.txt
```

4. **Chạy engine không LLM (D, Z)** với `--backend mock`:

```bash
RESTEP_SLOTS=16 $PY -m restep_pilot run --name gate1_DZ_original --contract original \
    --ids-file restep_work/move_all431.txt --arms D,Z --level build --workers 24 --backend mock
```

5. **Chạy ReStep (C)** cần `OPENROUTER_API_KEY` trong `.env`:

```bash
RESTEP_SLOTS=16 $PY -m restep_pilot run --name full_original --contract original \
    --ids-file restep_work/ids_full1099.txt --arms A,Acand,C,CFL --level build --inner-level rm \
    --budget 3 --max-verify 3 --k 5 --rep 0 --workers 16 --max-usd 15
```

6. **Báo cáo:** `$PY -m restep_pilot report --name full_original --contract original --metric official --compare "Acand>C,A>C,Z>C"`.

Tham số quan trọng:

| Tham số | Mặc định | Tác dụng |
| --- | --- | --- |
| `--contract` | original | `extended` cho phép đích là kiểu lồng hoặc cùng file |
| `--k` | 5 | Số ứng viên khả thi đưa cho LLM |
| `--max-verify` | 3 | Số lần gọi bộ kiểm tra trong vòng |
| `--budget` | 3 | Trần lời gọi LLM mỗi bài |
| `--inner-level` | rm | Tầng dừng của vòng kiểm tra |
| `--level` | rm | Tầng chấm cuối; dùng `build` cho cổng chính thức |
| `--compile-only` | tắt | Chấm cuối chỉ compile, không chạy test |
| `--backend` | openrouter | `mock` cho nhánh không gọi LLM |
| `RESTEP_SLOTS` | 4 | Số worktree song song mỗi dự án |

**Đầu ra:** `restep_work/runs/<name>/results.jsonl` (mỗi dòng một bài × một nhánh), `config.json`, `usage_rep<r>.json`; log build lỗi ở `restep_work/build_logs/`. Chạy lại đúng lệnh thì bỏ qua bài đã xong và thử lại bài lỗi hạ tầng. Không chạy hai lượt cùng `--name` đồng thời.

Trường cần đọc trong một bản ghi nhánh C:

- `route`: `engine`, `fallback` hoặc `no_engine`.
- `llm_choice`, `rationale`, `new_name`: quyết định của LLM.
- `engine_log`: từng ứng viên đã thử, lý do từ chối hoặc kết quả kiểm tra trong vòng, cờ.
- `n_feasible`, `gold_in_feasible`: số ứng viên khả thi, và lớp đích của lập trình viên có nằm trong đó không.
- `passed`, `level_reached`, `official`, `aligned_success`: kết quả chấm cuối.
- `llm_calls`, `n_verify`, `verify_seconds`: chi phí.

## Giới hạn và lưu ý khi diễn giải

- **Không sửa chỗ gọi, không xóa method cũ.** Build ít vỡ, nhưng kết quả khác refactoring thật của lập trình viên, vốn thường xóa method cũ và cập nhật nơi gọi.
- **Đầu ra luôn cùng một hình dạng** mà RefactoringMiner nhận ra ổn định. Mức tăng từ A lên C phản ánh việc khớp giao ước của bộ chấm, cộng vòng thử lại, chưa chắc là viết mã tốt hơn nói chung.
- **Engine Extract chỉ bao phủ 324/441 đoạn của developer** (vướng `return` giữa đoạn, nhiều hơn một giá trị ra). Inline và các loại kết hợp đi đường LLM, nên ReStep ở các loại này trùng A.
- **Không xử lý:** constructor, method abstract, method gọi `super` hoặc `this(...)`, method ghi vào field private của lớp cũ.
- **Tham chiếu không phân giải được** (thành viên kế thừa, hằng từ interface) được đoán thành `self.x` với cờ `inherited_member_guess`, hoặc để build báo lỗi.
- **`static` trong lớp lồng không static** chỉ hợp lệ từ Java 16; engine không chặn mà để compile quyết định.
- **Bộ xếp hạng yếu:** Recall@1 chỉ 0,10 (gốc) và 0,20 (mở rộng), nên Z là mốc so sánh thấp. Trọng số cùng file (1,0) thấp hơn nhiều dấu hiệu khác, dù 75% bài Move có đích cùng file.
- **Dự phòng không qua vòng kiểm tra,** nên 85 bài đi đường này có cơ hội qua thấp hơn đường engine.
- **Lộ tên của developer ở dự phòng của Move And Rename:** khi LLM không trả `new_name`, `decision_block` dùng tên mới của developer (`prompts.py:173`). Ảnh hưởng tối đa vài bài trong 21 bài Move And Rename.
- **`--recheck-build-logs` cần tắt bộ nhớ đệm build** (`RESTEP_NO_BUILD_CACHE=1`); nếu không, bản ghi build thất bại đã được lưu đệm sẽ nhận lại đúng kết quả cũ.
- **Guava (300 bài) có `-DskipTests`** trong lệnh của benchmark, nên với guava tầng L3 chỉ là compile. 151/169 bài C thắng A là guava.

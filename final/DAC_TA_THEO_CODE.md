# Đặc tả ReStep theo mã nguồn (restep_pilot/ + restep_work/summarize.py)

Mọi đường dẫn tương đối với `research_reasoning/`. Trích dẫn dạng `file:dòng`. Tài liệu chỉ mô tả, không sửa mã.

---

## 0. Tham số mặc định (RunCfg, `arms.py:44-55`; CLI `cli.py:647-670`)

| Tham số | Mặc định | Ý nghĩa |
|---|---|---|
| `level` | `rm` (mọi run chính dùng `--level build`) | tầng chấm cuối |
| `inner_level` | `rm` | tầng kiểm tra trong vòng lặp (C, Z, CFL, BoN) |
| `k` | 5 | số ứng viên đưa cho LLM (C, Acand) |
| `budget` B | 3 | trần số lời gọi LLM/instance (C, CFL, BoN) |
| `max_verify` V | 3 | trần số lần gọi bộ kiểm tra trong vòng/instance |
| `bon_temperature` | 0.8 | |
| `allow_fallback` | True (không có cờ CLI để tắt) | |
| `contract` | `original` | `original` hoặc `extended` |

Hai cờ toàn cục: `arms.EXTRACT_ENGINE` (bật bằng `--extract-engine`, `cli.py:217`) và `harness.FORMAT_BEFORE_BUILD` (bật bằng `--format-before-build`, `cli.py:216`).
Các loại có engine: `ENGINE_TYPES = Move Method, Move And Rename Method, Extract Method` (`arms.py:36`). Riêng Extract Method chỉ được tính là có engine khi `EXTRACT_ENGINE` bật (`arms.py:40-41`).

---

## 1. Các nhánh (arms.py)

Mọi nhánh dùng chung prompt nền `_prompt` (`arms.py:89-93`): prompt đã lưu của bản chạy simple-prompt GPT-4o-mini được công bố nếu có (`prompts.py:32-40`), nếu không thì dựng lại từ template của paper theo dạng đa số (bỏ khối Call Relationship, `prompts.py:43-57`). Project Structure là các file .java có chứa 3 thành phần đầu của đường dẫn file nguồn (`repo.py:197-202`). Prompt dài hơn 470.000 ký tự thì khối Project Structure bị cắt xuống còn khoảng 400.000 ký tự, giữ các file gần file nguồn nhất (`prompts.py:95-138`). Cuối cùng mọi nhánh đều qua `_finish` (`arms.py:63-74`): chạy `harness.verify` tới `cfg.level`, tính `alignment` và `aligned_success = official ∧ aligned`.

### 1.1 Move Method / Move And Rename Method (engine `engine.py`)

| Nhánh | LLM nhận gì | Ai quyết định | Ai thực thi | Số lời gọi LLM | Kiểm tra trong vòng |
|---|---|---|---|---|---|
| **A** (`:102-107`) | prompt nền | LLM | LLM | 1 | 0 |
| **Acand** (`:110-127`) | prompt nền + khối "Candidate target classes (already checked…)" gồm tối đa k ứng viên khả thi, chèn trước "Instructions:" (`prompts.py:153-157, 218-220`). Nếu không có ứng viên khả thi thì prompt **y hệt A** | LLM | LLM | 1 | 0 |
| **B** (`:130-137`) | prompt nền + khối "Decision (already made…)": đường dẫn file đích của developer (`filePathAfter`). Với contract extended có thêm lớp đích, với Move And Rename có thêm tên mới (`prompts.py:160-196`) | developer | LLM | 1 | 0 (chỉ chẩn đoán) |
| **C = ReStep** (`:243-295`) | system `DECIDE_SYSTEM` + `decide_prompt`: loại refactoring, lớp nguồn, mã method, danh sách k ứng viên (cùng văn bản với Acand, `prompts.py:141-150, 229-240`). JSON mode. Trả về `{"ranking":[…], "new_name", "rationale"}` | LLM (xếp hạng) | engine `sd_move` | ≤ 2 (decide + fallback) | ≤ V, ở `inner_level` |
| **D** (`:203-221`) | không gọi LLM | developer (`d.target_path`, tên mới, contract extended thì có `d.target_class`) | engine | 0 | 0 (một lần chạy) |
| **Z** (`:224-238`) | không gọi LLM | heuristic xếp hạng (`enumerate_candidates`) | engine | 0 | ≤ V |
| **CFL** (`:411-430`) | prompt nền, rồi hội thoại nhiều lượt. Mỗi lượt trượt thì thêm `cfl_feedback(stage, message)`: tên tầng trượt đầu tiên và tối đa 2000 ký tự thông điệp lỗi (`prompts.py:243-245`) | LLM | LLM | ≤ min(B, V) = 3 | ≤ 3, ở `inner_level` (gọi với `compile_only=True`, nhưng inner=rm nên không build) |
| **BoN** (`:433-452`) | prompt nền, N mẫu độc lập, T = 0.8, seed = None, `rep = rep*100+i` | LLM | LLM | ≤ min(B, V) = 3 | ≤ 3. Giữ mẫu đầu tiên qua tầng trong, nếu không có thì giữ mẫu đầu tiên |

Chi tiết vòng lặp của C:
1. `_feasible` (`:154-169`): lấy `cands[:max(3k,15)]` (tức 15 ứng viên đầu khi k=5) trong bảng xếp hạng heuristic, chạy precondition `sd_move` lên từng ứng viên, giữ ứng viên `ok` **hoặc có lý do `name_clash_in_target`**, dừng khi đủ k.
2. LLM xếp hạng các ứng viên đó. Chỉ số không hợp lệ hoặc trùng bị bỏ, các chỉ số còn thiếu được nối vào cuối theo thứ tự heuristic (`:274-276`). Nếu JSON hỏng thì `ranking=[]`, tức là rơi về thứ tự heuristic.
3. `_engine_try` (`:172-194`): đi lần lượt theo thứ tự đó. Ứng viên trượt precondition **không** tính vào V. Ứng viên qua precondition thì `verify(up_to=inner_level)` và tính 1 lượt V. Dừng ở ứng viên đầu tiên đạt `inner_level` (`_inner_ok`, `:96-97`).
4. Fallback (`:283-294`): nếu không ứng viên nào qua và `calls < B`, LLM tự sinh mã bằng prompt nền + `decision_block` lấy quyết định top-1 của LLM. Nếu không có ứng viên khả thi nào thì dùng **top-1 của heuristic** (`cands[0]`). Đầu ra fallback không qua kiểm tra trong vòng, chỉ qua lần chấm cuối. `route` ∈ {`engine`, `fallback`, `no_engine`}.
5. Loại không có engine (Inline, Extract And Move, Move And Inline, và Extract khi tắt engine): C gọi đúng prompt của A, 1 lời gọi, `route="no_engine"` (`:247-253`).

Lưu ý: Z thử `cands[:10]` lấy thẳng từ bảng xếp hạng, không lọc trước bằng `_feasible` (`:236`), còn C chỉ thử trong k=5 ứng viên khả thi. D/Z/Acand trả `skipped` với loại không có engine.

### 1.2 Extract Method khi bật `--extract-engine` (`arms.py:300-406`)

Ứng viên là **đoạn câu lệnh liên tiếp** do `engine_extract.ranked_fragments` sinh ra, xếp theo `score` (heuristic). Tập này dùng chung cho C, Acand và Z.
- **Acand**: prompt nền + `extract_candidates_block(frs, k)` gồm k đoạn đầu, mỗi đoạn có số dòng, số câu lệnh, tham số, giá trị trả về và mã nguồn (`prompts.py:250-265`).
- **C**: system `EXTRACT_DECIDE_SYSTEM` + `extract_decide_prompt` (method có đánh số dòng và k đoạn). LLM trả ranking và **một** tên mới, tên này dùng cho mọi đoạn. Tên không hợp lệ thì dùng `suggest_name` (`:390-391`). Engine áp dụng lần lượt, tối đa V lượt kiểm tra. Fallback: LLM tự viết mã với `extract_choice_block` (đoạn top-1 và tên do LLM chọn, không lộ đáp án developer, `prompts.py:268-276`).
- **Z**: `frs[:10]`, tên do `suggest_name` sinh ra (`"do"+TênLờiGọiĐầuTiên`, nếu không có lời gọi thì `"extracted"`, `engine_extract.py:658-665`), ≤ V lượt kiểm tra.
- **D** (`:342-357`): chọn đoạn khả thi (trong **toàn bộ** `frs`) có Jaccard câu lệnh lớn nhất với `dev_extract_removed(x)`, **ngưỡng ≥ 0.5**, tên lấy từ developer. Đây là xấp xỉ đoạn của developer, không phải đúng đoạn đó.
- `gold_rank` / `gold_in_feasible` dùng ngưỡng Jaccard **≥ 0.8** (`:322-329`).
- B cho Extract: `decision_block` đưa tên mới và các dòng của method gốc thuộc giao của câu lệnh developer với câu lệnh gốc (`prompts.py:181-191, 199-210`). Bản sửa ngày 16/11 nằm trong run `full_original_Bfix`.

---

## 2. Engine tất định

### 2.1 Move: `engine.sd_move` (giao ước static-delegate, `engine.py:109-306`)

**Precondition phía nguồn**: không phải constructor, không `abstract`, không dùng `super`, không phải method abstract của interface (`:122-129`).
**Precondition phía đích**: tìm được kiểu đích (contract original: kiểu trùng tên file; contract extended: theo `target_type`), đích không phải `@interface`, không chuyển main→test, trong đích không có method trùng tên với arity n hoặc n+1 (`name_clash_in_target`), đích khác lớp nguồn (`:134-159`).
**Phân tích tham chiếu** (`:162-241`):
- Thành viên instance của A: thêm tham số đầu `A self` và viết lại thành `self.x`. Thành viên static: viết thành `pkg.A.x`.
- Field không truy cập được (private, hoặc package-private khác package) mà chỉ được đọc: nâng thành tham số, giá trị truyền vào ở lời gọi delegate. Nếu field bị ghi thì trả lý do `inaccessible_field_write`.
- Helper private không truy cập được: nâng thành functional interface (`Runnable/Supplier/Function/Consumer/BiFunction/BiConsumer`) truyền dạng `this::h`. Chỉ áp dụng khi helper không overload, không generic, không `throws`, ≤ 2 tham số, không varargs (`:75-98`).
- Từ chối các trường hợp: `this(...)`, method static dùng thành viên instance, lớp vô danh có dùng `self`, lớp nguồn không nhìn thấy được từ đích.
- Truy cập: `protected` được xử lý như package-private (`:101-106`). Cùng file thì mọi thành viên private đều truy cập được (`:140-142`).
- Các cờ chỉ ghi nhận, không chặn: `was_override`, `static_in_inner_class`, `cross_module`, `dropped_synchronized`, `inherited_member_guess`, `lifted_private_method`.

**Đầu ra**: method `public static` (giữ javadoc và một số annotation trong `KEEP_ANNOTATIONS`; thêm type params của lớp khi cần) cùng delegate `return pkg.B.m(args);` có tên đầy đủ (FQN). Engine trả về **đúng 3 trường** của định dạng LLM, nên được chấm bằng cùng harness.

**Bảng xếp hạng ứng viên** (`enumerate_candidates`, `:355-421`): ứng viên là các file .java cùng module, khác file nguồn. Nếu nguồn ở main thì loại file ở test. Bỏ `package-info` và `module-info`. File chỉ được giữ khi có ít nhất một đặc trưng trong `INCLUDE_IF`. Điểm = Σ trọng số × đặc trưng. Trọng số đặt tiên nghiệm, chưa chỉnh trên benchmark (`:324-328`):
`body_mentions 1.0 (tối đa 5 lần nhắc), param_type 2.0, field_type 1.5, invoked_class 2.5, same_package 0.7, return_type 0.8, util_name 0.6, test_pair 0.5, test_of_mentioned 3.0, superclass 2.0, subclass 1.5`. Riêng contract extended có thêm ứng viên cùng file (kiểu bao ngoài, kiểu lồng, kiểu anh em) với `same_file_enclosing / same_file_nested = 1.0` (`:334-352`). Hòa điểm thì xếp theo đường dẫn. Recall@k: `recall_at_k` (`:424-434`). Ở contract original chỉ cần khớp đường dẫn.

### 2.2 Extract: `engine_extract.py`

- Phân tích câu lệnh theo khối (`_parse_block/_parse_stmt`). Không tách bên trong `switch`.
- Đoạn ứng viên (`fragments`, `:530-542`) gồm mọi dãy câu lệnh liên tiếp trong mọi khối, dài tối đa 60 câu lệnh, **trừ đoạn bằng toàn bộ thân method**.
- **Điều kiện khả thi** (`analyze`, `:454-528`):
  1. Không có `break/continue` thoát khỏi đoạn (có nhãn, hoặc vòng lặp đích nằm ngoài đoạn). Không có `yield`.
  2. Chỉ được có `return` khi đoạn là **đuôi của khối cấp cao nhất** (tail). Khi đó lời gọi thành `return m(...)`. Đoạn đuôi của method non-void phải kết thúc bằng câu lệnh return/throw.
  3. Tham số vào là biến cục bộ hoặc tham số khai báo ngoài đoạn và được dùng trong đoạn. Kiểu phải biết được: không `var`, không tham số lambda không khai kiểu, không multi-catch.
  4. **Tối đa 1 giá trị ra**: biến khai báo ở cấp cao nhất của đoạn và còn dùng sau đoạn, hoặc biến ngoài bị gán trong đoạn và còn dùng sau đoạn. Biến ra khai báo ngoài đoạn phải đã có khởi tạo. Tham số chưa khởi tạo thì bị từ chối.
- **Thực thi** (`apply`, `:593-641`): method mới là `private` (thêm `static` nếu method gốc static), sao chép type params và `throws` của method gốc. Kiểu trả về lấy theo kiểu của method gốc nếu đoạn là tail, theo kiểu biến ra nếu có, còn lại là `void`. Tên trùng với một lời gọi `name(` trong file thì thêm hậu tố 2, 3, …. Method mới được nối **ngay sau** method gốc đã sửa trong `refactored_code`.
- **Heuristic Z** (`score`, `:547-557`): `min(frac,0.6)*4 − max(0,frac−0.6)*6 − 0.35·#tham_số + (0.5 nếu không có giá trị ra, 0.2 nếu có) + (0.6 nếu ≥2 câu lệnh; 0.4 nếu là 1 câu lệnh điều khiển; −0.8 nếu là 1 câu lệnh đơn) + 0.4 nếu đoạn là cả thân một khối con − 0.3 nếu tail`, với `frac` = số token của đoạn / số token của thân method. Xếp theo `(-score, a, b)`.

---

## 3. Giao ước đầu ra: original và extended

Định dạng của LLM: các khối ngăn bởi chuỗi 26 ký tự `#` (`harness.py:34`). Với Move: 3 khối cuối là `target_file_path`, `moved_class_code`, `refactored_method_code` (`harness.py:112-133`). Với Extract và Inline: chỉ lấy khối cuối (`:108-111`).

| | original | extended |
|---|---|---|
| Prompt | nguyên văn | thêm `EXTENDED_NOTE` (chỉ với Move và Move And Rename): đích có thể là kiểu lồng hoặc kiểu bao ngoài, kể cả trong cùng file; viết `class <TênĐơn> { … }` (`prompts.py:64-87`) |
| `Fields.target_type` | luôn None | đọc từ vỏ `class X {` của khối moved (`harness.py:117-119`) |
| File đích = file nguồn | thất bại "target file equals source file" (`harness.py:246-249`) | được phép với kind `move` (`_assemble_same_file`, `:189-221`). RM chạy chế độ `-scr` |
| Vị trí chèn | trước dấu `}` cuối file (giống harness gốc) | trước `}` đóng thân đúng kiểu `target_type` (`:177-186, 265`) |
| Ứng viên engine | chỉ file khác | thêm kiểu trong cùng file |
| Quyết định của D/B | đường dẫn | đường dẫn + `d.target_class` (`arms.py:197-198`, `prompts.py:168-171`) |

Hệ quả: ở contract original, Move cùng file (317/431 bài Move) không thể qua tầng struct với bất kỳ nhánh nào.

---

## 4. Thang kiểm tra (`harness.py`)

`LEVELS = parse, struct, rm, build` (`:29`). Thang dừng ở tầng đầu tiên trượt (`verify`, `:527-587`).
- **L0 parse** (`parse_output`, `:104-134`): với Move, cần ≥ 3 khối, đường dẫn kết thúc `.java`, khối moved có `public static`, tìm được tên method, và refactored code có gọi tên đó. Với Extract và Inline không có kiểm tra gì thêm. **Move And Inline không được hỗ trợ**: luôn trả None nên mọi nhánh đều trượt (`:134`), giống harness gốc.
- **Ghép mã** (`assemble`, `:224-281`): port từ `llm_refactoring.py`. Thêm `import pkg.T;` vào file nguồn, kể cả khi cùng package. Tính import cho file đích. Khác biệt có chủ đích so với bản gốc: tên lớp đích lấy `group(2)` (`:8-10`). **File đưa cho RM khác file đưa đi build**: với Move, RM thấy file nguồn đã xóa method (`origin_for_rm`, `:274-277`), còn build dùng bản có delegate.
- **L1 struct** (`struct_check`, `:286-295`): ngoặc cân bằng trong mọi file đã ghép và trong moved code, và không chuyển code main sang test. Tầng này còn bao cả các lỗi ghép mã: file đích không tồn tại, cùng file ở contract original, không thấy method gốc trong file (lệch commit), không tìm được kiểu đích.
- **L2 rm** (`run_rm`, `:300-314`): RefactoringMiner 3.0.10 trong thư mục dữ liệu của paper, chạy JDK 21, timeout 300 s. Dùng `-scr <file gốc> before.txt after.txt <loại>` (cùng file, Extract, Inline) hoặc `-spr <nguồn> nguồn_sau <đích> đích_sau <loại>`. Đạt khi dòng stdout cuối bắt đầu bằng `true`. "RM timeout" và "RM error" được xếp là lỗi hạ tầng (`:563`).
- **L3 build** (`run_build`, `:379-413`): dùng `compileCommand` của benchmark (Maven `clean package` có chạy test). `fix_command` thêm dấu nháy đóng còn thiếu (93 lệnh commons-io, `:319-329`). Maven thêm file-lock cho `~/.m2` (`:333-334`). Gradle thêm `--no-daemon --no-build-cache --max-workers=4` (`:341`). JDK lấy theo `compileJDK`. Timeout 3600 s (`config.py:62`), quá giờ thì xếp INFRA. Nếu thiếu JDK thì ghi là **thất bại thường**, không phải INFRA (`:382-383`). `--compile-only` thay `package` bằng `test-compile -DskipTests` (Gradle: `build` thành `testClasses`). **Cả 300 bài guava có `-DskipTests`**, nên với guava tầng build chỉ là compile.
- **official** (`Verdict.official`, `:61-69`): nếu đã chạy build thì `official = rm ∧ build`. Nếu trượt ở parse/struct/rm thì `False`. Nếu mọi tầng đã chạy đều qua nhưng chưa build thì `None`. `aligned_success = official ∧ aligned` (`arms.py:69`).
- **Phân loại lỗi hạ tầng** (`infra_reason`, `:472-484`): nếu log có lỗi compile thật (`COMPILATION ERROR`, `.java:[n…error`, `: error:`) hoặc vi phạm Checkstyle/format thì là thất bại thật. Trước khi so mẫu, bỏ các dòng vô hại (`Predictive Test Selection|ge.junit.org|divide-upstream-N`). Sau đó so lần lượt các mẫu: `lock`, `network`, `cache`, `fork_crash`, `resources`, `workspace` (regex ở `:449-462`). Bản ghi INFRA được chạy lại tối đa `--max-infra-retries` = 3 lần (`cli.py:204-209`), sau đó bị loại khỏi mọi so sánh (`_outcome`/`outcome` trả None).
- **`--recheck-build-logs`** (`cli.py:160-173, 210-213`): bản ghi build trượt (không mang nhãn INFRA) mà log đã lưu nay khớp mẫu hạ tầng thì được chạy lại. LLM lấy từ cache. Song song đó, `_still_infra` chấm lại các bản ghi INFRA cũ theo bộ phân loại hiện tại.
- **`--format-before-build`** (`:416-433`): nếu dự án dùng spotless thì chạy `./gradlew spotlessApply` hoặc `mvn -q spotless:apply` trước build cho **mọi nhánh**. Lỗi của bước này bị bỏ qua. Cờ này được đưa vào khóa build cache.
- **Cache**:
  - `llm_cache`: khóa là sha256 của `{model, messages, temperature, seed, json, rep, max_tokens}` (`llm.py:64-66`). **`tag` không nằm trong khóa.** Backend mock không ghi cache.
  - `build_cache`: khóa là sha256 của (project, commit, compileCommand, JDK, compile_only, [format], nội dung các file đã ghép) (`harness.py:496-504`). Lỗi INFRA không được cache. Tắt bằng `RESTEP_NO_BUILD_CACHE`.
- Repo: commit "trước" là `commitId` hoặc `commitId~1`, lấy commit nào có file nguồn khớp `sourceCodeBeforeForWhole` sau khi chuẩn hóa khoảng trắng (`repo.py:106-127`). Mỗi project có các worktree riêng theo pool `rm` và `build`, số slot đặt bằng `RESTEP_SLOTS` (mặc định 4, các run dùng 12–16). Checkout chạy `reset --hard` + `clean -fdq` (giữ `target/`).

---

## 5. Aligned (khớp quyết định của developer, `metrics.alignment`, `metrics.py:35-100`)

- **Move / Move And Rename / Move And Inline**: `target_match = (đường dẫn đích == filePathAfter) ∧ type_ok`. `type_ok` khi kiểu chọn (`target_type`, mặc định là tên file) bằng `d.target_class` hoặc là đuôi `.X` của nó. `aligned = target_match`. **Tên mới không tính vào aligned**; `name_exact` chỉ được báo cáo riêng (`:53-55`).
- **Extract And Move**: tên file đích == tên đơn của lớp đích, và Jaccard tập câu lệnh (thân moved code so với thân method developer extract) **≥ 0.8**. Đáp án lấy từ file lớp đích ở commit của developer (`bench.py:128-131`).
- **Extract Method**: `removed = câu_lệnh(thân method gốc) − câu_lệnh(thân method gốc trong đầu ra)`.
  - v1 (đến 23/11): Jaccard(removed, gold ∩ before), trong đó gold là câu lệnh của method mới của developer. Nếu giao rỗng thì so với gold. Ngưỡng **≥ 0.8**.
  - v2 (24/11, mặc định): Jaccard(removed, `dev_extract_removed`), trong đó `dev_extract_removed` là câu lệnh biến mất khỏi method gốc ở commit developer. Điều kiện `removed ≠ ∅` và Jaccard **≥ 0.8**. Nếu `dev_extract_removed` rỗng thì dùng v1.
  - "Câu lệnh" là chuỗi token giữa các dấu `;`, `{`, `}`, bỏ khoảng trắng, so dạng **tập** (`:15-28`).
- **Inline Method (SiteMatch)**: `inline_sites` là tập method có số lời gọi tới callee giảm từ before sang after (`:137-141`). `aligned = (tập của đầu ra == tập của developer)`. Nếu tập của developer rỗng thì dùng `d.inline_into` của RM khi method đó có lời gọi. Nếu vẫn không xác định được thì `aligned = None`, nên AS = 0.
- Các loại khác: `aligned = None`.
- `summarize._realign` tính lại `aligned` bằng metric hiện tại cho Extract, Extract And Move và Inline (`summarize.py:65-86`). **`cli report` không tính lại** mà dùng `aligned` đã ghi lúc chạy.

---

## 6. Thống kê

- `stats.mcnemar_exact`: McNemar **chính xác**, hai phía, `min(1, 2·BinomCDF(min(b,c); b+c, 0.5))` (`stats.py:21-26`).
- `holm`: Holm step-down có giữ tính đơn điệu (`:29-36`).
- `prob_better`: hậu nghiệm Beta(b+1, c+1), báo P(q > 0.5) (`:67-69`).
- `wilson`: CI 95% Wilson, dùng trong bảng của `cli report` (`:11-18`).
- `stratified_projection`: dự phóng lên Full theo tầng, bootstrap phân tầng 4000 lần, seed 0, CI phân vị 2.5–97.5 (`:74-104`). **Chỉ có ở `cli report`**. `summarize.py` không có CI bootstrap.
- `sequential_decision`: biên O'Brien–Fleming xấp xỉ Lan–DeMets, cộng biên vô vọng Bayes (`:109-132`). `required_n` và `mde` theo Connor 1987.
- Lấy mẫu (`sampling.py`): v2 dùng seed 20261113, tách 10 bài/loại làm Dev-Prompt, tầng = (loại, Move cùng file/khác file), thứ tự lồng nhau. Các run Full dùng `--ids-file` (ví dụ `ids_full1099.txt`, `move_all431.txt`, `ids_extract441.txt`).
- `summarize.py`:
  - Lấy bản ghi hợp lệ mới nhất cho mỗi (iid, arm, rep). Bản ghi INFRA hoặc lỗi không ghi đè bản ghi tốt.
  - `OVERLAY`: arm B của `full_original` được thay bằng B của `full_original_Bfix` (`:32`).
  - Có 9 section: `full_original`, `full_extended`, `gate1_DZ_*`, các run v5 `extract_v5`, `fair_noRM_*` (C và Z với `--inner-level struct --max-verify 1`), `fmt_*`.
  - Bảng official và AS theo nhóm, Move tách cùng file/khác file.
  - Bảng ghép cặp McNemar + Holm trên 8 so sánh `COMPARE` (`:26-29`): Acand→C (H1), A→Acand (H2), A→B (H3), CFL→C và BoN→C (H4), Z→C (H5), D→C, A→C. Holm gộp cả các so sánh chẩn đoán.
  - Phân tích lặp lại chỉ trên các bài mà code gốc build được (`base_ok`, theo `prewarm.jsonl`).
  - Riêng `full_original` có thêm: Move khác file, **bỏ guava** (lý do: `-DskipTests`), và riêng guava.
  - Chi phí tính bằng cách quét `llm_cache` theo `ts ≥ --since`, với giá cố định 0.15/0.60 USD cho 1M token (`:160-170`).

---

## 7. LLM và chi phí (`llm.py`, `config.py`)

- Model `gpt-4o-mini-2024-07-18` (`config.py:66`), gọi qua OpenRouter dưới tên `openai/<model>` (`config.py:72-75`). Có backend `mock` để thử pipeline.
- `temperature=0.0`, `seed=7`, `max_tokens=4096` (`llm.py:51-52`). BoN dùng T = 0.8 và seed None.
- JSON mode (bước decide của C) dùng `response_format: json_object`.
- Thử lại tối đa 6 lần, backoff 2→60 s. HTTP 400/401/402/403 không thử lại (`llm.py:118-145`). AuthError làm dừng cả run (`cli.py:258-262`).
- Có hai cách tính chi phí. `usd` cộng cả token lấy từ cache. `usd_real` chỉ cộng lời gọi API thật. `--max-usd` so với `usd_real` sau mỗi job hoàn thành rồi hủy các job còn lại (`cli.py:263-267`). Giá chỉ khai báo cho gpt-4o-mini (`config.py:77-80`).

---

## 8. Lệnh tái lập (chạy từ `research_reasoning/`)

```
python -m restep_pilot.prewarm [--per-commit --workers N]           # tải trước thư viện, ghi prewarm.jsonl
python -m restep_pilot run --name full_original --contract original --ids-file restep_work/ids_full1099.txt \
  --arms A,Acand,B,C,D,Z,CFL,BoN --level build --inner-level rm --budget 3 --max-verify 3 --k 5 \
  --backend openrouter --workers 16 --max-usd 3 [--recheck-build-logs]
python -m restep_pilot run --name full_original_Bfix --contract original --ids-file restep_work/ids_extract441.txt --arms B ...
python -m restep_pilot run --name full_extended --contract extended --ids-file restep_work/move_all431.txt --arms A,Acand,B,C,D,Z,CFL ...
python -m restep_pilot run --name gate1_DZ_{original|extended} --ids-file restep_work/move_all431.txt --arms D,Z --backend mock ...
RESTEP_POOL=v5x python -m restep_pilot run --name extract_v5 --contract original --ids-file restep_work/ids_extract441.txt \
  --arms A,Acand,C,D,Z --extract-engine --level build --inner-level rm --budget 3 --max-verify 3
python -m restep_pilot run --name fair_noRM_{c} --contract {c} --ids-file restep_work/move_all431.txt --arms C,Z --inner-level struct --max-verify 1 --level build
python -m restep_pilot run --name fmt_{c} --contract {c} --ids-file restep_work/ids_format_fail.txt --arms ... --format-before-build
python -m restep_pilot report --name <run> --metric official|aligned_success|rm --compare "Acand>C,A>C,..."
python -m restep_pilot p1 --repeats 3      # chấm commit thật của developer (RM + build lặp 3 lần)
python -m restep_pilot audit-harness       # P4: chấm lại đầu ra đã công bố
python -m restep_pilot ranker --contract original|extended   # Recall@k + precondition trên đích của developer
python -m restep_pilot compare-runs --a equiv_seq --b equiv_par
python restep_work/summarize.py --since <epoch> > restep_work/reports/SUMMARY.md
```
Mỗi script thật (`restep_work/run_*.sh`) chạy mỗi run 2 lượt; lượt 2 để làm lại các bản ghi INFRA và lỗi API.

---

## 9. Điểm dễ mô tả sai và lỗi tiềm ẩn

1. **C ≡ A trên loại không có engine.** Khóa cache LLM không gồm `tag` (`llm.py:64-66`), nên `C-noengine` gửi đúng prompt của A và nhận **lại đúng câu trả lời đã cache**. Comment ở `arms.py:248-249` ("khác A chỉ ở nhiễu lấy mẫu") vì vậy không đúng. Trong `full_original`, 618/668 cặp có raw giống hệt; 50 cặp khác do cả hai gọi song song khi cache chưa có. Tương tự, Acand không có ứng viên khả thi thì prompt và câu trả lời trùng với A (`arms.py:122-124`). Mọi so sánh A↔C tính trên toàn bộ 1.099 bài vì thế bị pha loãng bởi các cặp giống hệt.
2. **Lộ đáp án ở fallback của C với Move And Rename**: `decision_block` dùng `new_name or d.new_name` (`prompts.py:173`). Khi LLM không trả tên (JSON hỏng hoặc không có ứng viên khả thi), prompt fallback chứa **tên của developer**. Tương tự, B/D ở contract extended dùng `d.target_class` theo thiết kế, nhưng C-fallback cũng có thể nhận top-1 từ heuristic (`arms.py:285`), tức là không phải quyết định của LLM.
3. `_feasible` coi `name_clash_in_target` là khả thi (`arms.py:163`). Ứng viên này được giới thiệu với LLM là "mechanically feasible" nhưng engine sẽ từ chối nếu tên không đổi.
4. **C dùng ≤ 2 lời gọi chứ không phải B = 3**, và đầu ra fallback không được kiểm tra trong vòng. Z thử 10 ứng viên chưa lọc; C chỉ thử 5 ứng viên khả thi.
5. **Công thức "lợi ích engine" trong `cli report` là `S(C)−S(A)`** (`cli.py:431`). Docstring của `arms.py` và `summarize.py` lại định nghĩa H1 là `C − Acand`. Hai báo cáo không đồng nhất.
6. **BoN không cộng `real_*_tokens`** của sampler vào usage chính (`arms.py:449-450`), nên `--max-usd` không tính chi phí thật của BoN. `usd()` trả 0 với model ngoài bảng giá (ví dụ Qwen), khi đó `--max-usd` không bao giờ dừng run.
7. **`config.json` và `usage_rep0.json` bị ghi đè mỗi lần gọi `run`** (`cli.py:222, 268`). Hiện `runs/full_original/usage_rep0.json` cho `calls: 0, usd_real: 0.0`, tức chỉ phản ánh lượt recheck cuối. Chi phí trong paper phải lấy từ `summarize.cost()` (quét llm_cache), không lấy từ usage file.
8. **`--recheck-build-logs` gần như vô hiệu khi còn build cache**: thất bại không phải INFRA đã được cache (`harness.py:578-579`), nên lượt chạy lại nhận lại đúng kết quả cũ (cùng log). Ở lần gọi sau, bản ghi đó lại khớp `_now_infra` và lại bị chạy lại. Muốn chấm lại thật cần đặt `RESTEP_NO_BUILD_CACHE`; không script nào trong `run_*.sh` đặt biến này.
9. **RM và build thấy hai phiên bản file khác nhau** (method bị xóa hoặc có delegate, `harness.py:216-217, 274-277`). Paper nên nói rõ RM kiểm tra "di chuyển thật", còn build kiểm tra bản static-delegate.
10. Docstring của L1 (`harness.py:4`: "method public static, có gọi method mới") thực ra mô tả kiểm tra ở L0 `parse_output`. `struct_check` chỉ kiểm tra cân ngoặc và main→test.
11. Move And Inline (14 bài) luôn trượt ở parse với **mọi** nhánh (`harness.py:134`). Ở contract original, Move cùng file (317 bài) không thể qua struct; D/Z/C ở đó đều thất bại theo cấu trúc.
12. Guava (300/1.099 bài) có lệnh build với `-DskipTests`, nên official của guava = RM ∧ compile.
13. D cho Extract chọn đoạn khả thi gần nhất với ngưỡng Jaccard 0.5, chứ không phải đoạn của developer. Hàm `engine_extract.best_match` (`:644-655`) có docstring nói dùng cho D nhưng là **mã chết**: D dùng logic riêng ở `arms.py:342-357`, với gold khác.
14. Trong engine Extract, `self.loops` có cả `switch` (`engine_extract.py:413`). Vì vậy một `continue` nằm trong `switch` của đoạn nhưng nhắm tới vòng lặp ngoài đoạn có thể bị coi là "inside" và được chấp nhận sai.
15. `_official` trong `cli.py:274-283` trả False khi `level_reached ∈ {"", "parse", "struct"}`. Hàm `outcome` của `summarize.py:92-94` dùng điều kiện hơi khác (dựa vào `passed.rm is False`). Với các run `--level build` thì kết quả như nhau.
16. Trạng thái dữ liệu, không phải mã: trong `runs/extract_v5`, Acand và C có **328/441** bản ghi lỗi `RequestError HTTP 400 "Request path cannot be relayed"`, chỉ 113 hợp lệ. Trong số đó C có 74 lần đi `fallback` và 38 lần đi `engine`. A trong run này chỉ có 40 bài (mẫu 40). Mọi kết luận Extract-engine hiện chỉ dựa trên khoảng 113 cặp.
17. `stratified_projection` dùng `full_counts` gồm cả các bài Dev-Prompt (`sampling.py:64`). Bài thiếu JDK bị tính là thất bại build thật, không phải INFRA (`harness.py:382-383`).

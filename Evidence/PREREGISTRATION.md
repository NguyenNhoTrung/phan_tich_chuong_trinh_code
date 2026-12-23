# ReStep v4: đăng ký trước giao thức thí nghiệm

> **Ngày chốt:** 15/11/2026, trước khi chạy bất kỳ nhánh LLM nào ở cổng chấm chính thức (build + test).
> **Cách khóa:** ghi `sha256sum PREREGISTRATION.md` vào nhật ký (mục 9) và gửi cho người hướng dẫn trước khi chạy Cổng 2.
> Mọi thay đổi sau ngày chốt ghi ở mục 9 kèm lý do; không sửa nội dung các mục 1–8.

Tài liệu đi kèm: `ReStep_v4_Swap-Decide-Execute-Verify-update.md` (đề xuất), `restep_pilot/` (mã), `restep_work/` (dữ liệu chạy).

---

## 1. Câu hỏi và giả thuyết

| Mã | Giả thuyết | Phép so sánh | Bác bỏ nếu |
|---|---|---|---|
| H1 | Thay bên thực thi (LLM → engine) tăng success, khi giữ nguyên thông tin đầu vào | **C vs Acand** | Δ ≤ 0 hoặc không có ý nghĩa sau Holm |
| H2 | Thông tin ứng viên tự nó không giải thích phần lớn lợi ích | Acand vs A, so với C vs Acand | Acand − A ≥ C − Acand |
| H3 | Quyết định hoàn hảo giúp ít khi LLM vẫn tự viết mã | B vs A (chẩn đoán) | B − A ≥ C − Acand |
| H4 | Engine không thua vòng phản hồi lỗi cùng ngân sách | C vs CFL, C vs BoN | CFL hoặc BoN > C có ý nghĩa |
| H5 | LLM có giá trị so với heuristic không dùng LLM | C vs Z (success và Aligned Success) | Không khác biệt trên cả hai metric (= kịch bản E) |

Kết quả nào cũng được báo cáo. Bảng kịch bản A–E (mục 10 của đề xuất) là cách diễn giải đã chốt trước.

## 2. Đơn vị, tập dữ liệu, phân tầng

- **Đơn vị:** một instance của SWE-Refactor (Zenodo v4 + prompt v1, xem `data/SWE-Refactor_paper/PAPER_VERSION.md`), khóa `project::uniqueId`.
- **Tập:** Full 1.099; Pilot 200 (thứ tự `restep_work/pilot_order.json`, seed 20261113); Dev-Prompt 60 (chỉ để chỉnh, **không** đánh giá).
- **Tầng báo cáo bắt buộc, không bao giờ gộp khi kết luận:**
  - Theo loại: Extract, Move, Extract & Move, Inline, Move & Rename, Move & Inline.
  - Move tách: **cùng file** (317, chuyển giữa kiểu lồng/kiểu bao ngoài) và **khác file** (114).
  - Move tách tiếp: **lớp đích đã tồn tại** (336) và **lớp đích được tạo mới trong commit** (95). Nhóm sau không khả thi dưới mọi giao ước "move to an existing class": báo cáo là phát hiện C0 và loại khỏi mẫu số ở bảng "trên tập khả thi". Bảng "trên toàn tập" vẫn giữ.

## 3. Hai chế độ chấm (`--contract`)

| Chế độ | Định nghĩa | Dùng để |
|---|---|---|
| `original` | Đúng giao ước prompt + harness gốc: đích là kiểu cấp cao nhất của một file **khác** file nguồn | So với số đã công bố (579, 438...). **Bảng chính.** |
| `extended` | Cho phép đích là kiểu lồng hoặc kiểu bao ngoài, kể cả trong cùng file | Đo trên 431 Move đầy đủ; bảng phụ |

Mọi nhánh chạy ở **cả hai** chế độ khi có thể. Ở `extended`, LLM được cùng khả năng biểu diễn như engine (`prompts.EXTENDED_NOTE`: chỉ thêm một câu, tên kiểu đích đọc từ vỏ `class X {}` của khối có sẵn).

## 4. Các nhánh và điều kiện ngang bằng

| Nhánh | Quyết định | Thực thi | Thông tin | ≤ lời gọi LLM | ≤ lần kiểm tra trong vòng |
|---|---|---|---|---|---|
| A | LLM | LLM | prompt gốc | 1 | 0 |
| Acand | LLM | LLM | prompt gốc + **đúng** danh sách ứng viên của C | 1 | 0 |
| B | Developer | LLM | prompt gốc + quyết định developer | 1 | 0 |
| C (ReStep) | LLM | Engine | danh sách ứng viên | B | V |
| D | Developer | Engine | quyết định developer | 0 | 0 |
| Z | Heuristic | Engine | danh sách ứng viên | 0 | V |
| CFL | LLM | LLM + phản hồi lỗi | prompt gốc | B | V |
| BoN | LLM | LLM, N mẫu | prompt gốc | B | V |

- **B = 3, V = 3** cho mọi nhánh có vòng lặp. Chỉnh trên Dev-Prompt nếu cần, chốt trước Cổng 2.
- Kiểm tra trong vòng (`--inner-level rm`, chế độ T0): parse + cấu trúc + RefactoringMiner, **không** compile, **không** test. Chấm cuối (`--level build`): RM ∧ build ∧ test của benchmark, giống nhau cho mọi nhánh.
- B và D dùng đáp án nên **chỉ để chẩn đoán**; không nằm trong bảng so sánh phương pháp.
- Nhánh C trên loại chưa có engine (Extract, Inline...) = một lời gọi LLM với prompt của A (`route = no_engine`). Báo cáo riêng.
- Model chính: `gpt-4o-mini-2024-07-18` qua OpenRouter, temperature 0 (BoN: 0,8), seed cố định.
- **A được chạy lại**, không dùng số đã công bố làm nhánh so sánh. Số công bố chỉ ở cột tham chiếu, kèm kết quả P4.

## 5. Metric

- **Chính:** `official` = RM phát hiện đúng loại ∧ build + test của benchmark qua, chấm bằng `restep_pilot.harness.verify(level="build")`.
- **Phụ:** Aligned Success = official ∧ quyết định cấu trúc khớp developer (Move: khớp **cả file lẫn kiểu**; Extract: Jaccard câu lệnh ≥ 0,8). Tên gọi là "đồng thuận với developer", không phải "độ đúng".
- **Chi phí:** lời gọi LLM, token, USD, số lần kiểm tra, thời gian trên mỗi lời giải thành công.

## 6. Loại trừ và xử lý nhiễu (áp dụng như nhau cho mọi nhánh)

1. **Lỗi hạ tầng** (khóa, mạng, cache hỏng, JVM test chết; `harness.infra_reason`): bản ghi gắn `infra_error` và được chạy lại tối đa 3 lần. Sau 3 lần vẫn lỗi thì loại khỏi so sánh ghép cặp và báo cáo số lượng theo nhánh.
2. **Test chập chờn:** P1 build + test commit thật của developer 3 lần. Instance có kết quả không ổn định được đánh dấu `flaky` và loại khỏi bảng chính cho **mọi** nhánh; báo cáo riêng.
3. **Developer không qua cổng** (P1: `dev_official = False`): giữ trong bảng toàn tập, đánh dấu, và báo cáo bảng "chỉ instance developer qua cổng".
4. **Không loại instance nào dựa trên kết quả của một nhánh cụ thể.**

## 7. Thống kê

- So sánh ghép cặp: McNemar chính xác; báo cáo bảng 2×2 số cặp bất đồng; hiệu chỉnh Holm cho H1–H5.
- Khoảng tin cậy Wilson 95% cho tỷ lệ. Trung bình theo instance **và** theo 18 project; thêm bảng bỏ guava.
- Nhánh có LLM chạy 3 lần trên Pilot (`--rep 0,1,2`); báo cáo trung bình và khoảng. Nhóm n < 30: chỉ số đếm.
- Kết luận chính lấy từ **Full**, chế độ `original`, metric `official`. Pilot chỉ để quyết định đi tiếp (mục 8).

## 8. Các cổng (thứ tự bắt buộc)

| Cổng | Việc | Đi tiếp nếu | Nếu không |
|---|---|---|---|
| 0 | P1 (dev, 3 lần) trên Full; P4 (chấm lại 50 đầu ra công bố); kiểm tra chạy tuần tự = song song trên 30 instance | P4 khớp ≥ 95%; tuần tự/song song khác = 0 | Sửa harness. Nếu do benchmark: kịch bản D |
| 1 | D, Z trên 431 Move, cả hai chế độ, chấm chính thức | Chạy xong, đã có S(D), S(Z), P3 | — (mọi kết quả đều báo cáo) |
| 2 | Pilot 200: A, Acand, B, C, D, Z, CFL, BoN × 3 lần | — | — |
| 3 | Full: A, Acand, C, CFL (+ BoN nếu ngân sách cho phép), cả hai chế độ | — | — |
| 4 | Model nhỏ (Qwen2.5-Coder 14B) | Chỉ khi H1 không bị bác bỏ ở Cổng 2 | Bỏ |

## 9. Nhật ký thay đổi sau ngày chốt

| Ngày | Thay đổi | Lý do | Ảnh hưởng tới nhánh nào |
|---|---|---|---|
| 15/11/2026 | Chốt bản đầu. sha256 của file **trước** khi thêm dòng này: `6976bac0e1212a75469f0b1b175c3608ed915fe0f328f55f0e116802c51f2c42` | | |
| 15/11/2026 | Pilot lấy từ `restep_work/pilot_order_v2.json` (thay cho `pilot_order.json` ở mục 2): lấy mẫu trên toàn bộ 1.099 instance, tầng = (loại, dạng Move), không giới hạn guava, `--n 37` = 200 instance. Dev-Prompt không đổi (cùng seed) | v1 chỉ lấy instance có kết quả công bố (JSON thiếu ~200 bài guava) và giới hạn guava 27%, trong khi 220/317 Move cùng file là guava -> tầng Move cùng file mất đại diện. Đổi **trước** khi có bất kỳ kết quả chính thức nào của nhánh LLM | Mọi nhánh như nhau |
| 15/11/2026 | Cổng 2 chạy **song song** với Cổng 0 (theo yêu cầu), ngân sách $5: chỉ rep 0; lượt 1 = original A,Acand,B,C,D,Z ($2); lượt 2 = extended, chỉ Move ($1); lượt 3 = original CFL,BoN (phần còn lại). Rep 1–2 và extended đầy đủ hoãn | Giới hạn ngân sách. Kết quả Cổng 2 chỉ được diễn giải sau khi Cổng 0 đạt; instance bị P1 đánh dấu flaky / dev không qua sẽ được loại hậu kiểm theo mục 6 | H4 (CFL, BoN) có thể thiếu instance nếu chạm trần chi phí; báo cáo số instance thực có |
| 15/11/2026 | Sửa `prompts._render` (prompt dựng lại cho ~28% instance không có prompt lưu): dùng dạng đa số của prompt lưu ("Code to be Refactored:", không có bước "No need to refactor"). Mọi kết quả LLM trước đó chuyển vào `runs/_archive_prompt_v1/`, không dùng | Bản cũ dựng theo dạng thiểu số; nhánh A trượt 19/19 bài prompt dựng lại (paper giải 15). Lỗi làm yếu mọi nhánh dùng prompt gốc nhưng không ảnh hưởng đường engine của C, tức thiên lệch có lợi cho ReStep | Mọi nhánh LLM, chạy lại từ đầu |
| 15/11/2026 | Ngân sách $20 (số dư $27,47). Thứ tự: Pilot 200 original 8 nhánh rep 0 → Pilot extended (Move) → Pilot rep 1–2 → Full original (A,Acand,B,C,D,Z,CFL; không BoN) với phần còn lại. Tối đa ~64 build song song (giới hạn 32.768 pids/user) | Ngân sách; lỗi "unable to create native thread" khi chạy quá đông | Bảng Full có thể chưa đủ instance; BoN chỉ có trên Pilot |
| 16/11/2026 | Harness: build chạy trong process group riêng, giết cả group khi xong/quá giờ (`harness.run_shell`); Gradle `--max-workers=4`; song song giảm còn prewarm 4, gate1 4+4, full 16 worker, `RESTEP_SLOTS=8` | Lượt 02:48 chạm trần 32.768 task: JVM mồ côi từ build quá giờ + Gradle 192 worker/build -> ~45% bản ghi INFRA (`unable to create native thread`, `fork_crash`, git 128). Bản ghi INFRA không được cache và được chạy lại theo mục 6 | Mọi nhánh như nhau; chỉ ảnh hưởng hạ tầng, không đổi metric |
| 16/11/2026 | Cắt khối "Project Structure" khi prompt > 470k ký tự, xuống ≤ 400k ký tự (`prompts.fit_context`): giữ file gần file nguồn nhất (tiền tố thư mục chung dài nhất), thứ tự gốc, thêm một dòng ghi chú số file bị bỏ. `prompt_source` gắn `+trunc` | 4 instance hibernate-orm (3 Extract And Move, 1 Move And Inline): prompt gốc 510–528k ký tự = 110–114k token thật (o200k_base), vừa context 128k và paper (gọi thẳng OpenAI) có câu trả lời (cả 4 trượt official). OpenRouter ước tính ~130k token và từ chối trước khi tới model (HTTP 400); không có key OpenAI nên cắt danh sách đường dẫn. Prompt ≤ 470k ký tự (đã chạy được) giữ nguyên văn | Mọi nhánh dùng prompt gốc (A, Acand, B, C no_engine/fallback, CFL, BoN) nhận cùng bản cắt; báo cáo riêng 4 instance này |
| 16/11/2026 | Thứ tự còn lại: Full original (xong phần INFRA) → Full extended (431 Move) → BoN Full → equiv tuần tự/song song → Pilot 200 original rep 0–2 (rep 0 lấy từ cache của Full) → Pilot extended Move rep 0; P1 (Full, 3 lần) chạy song song. Trần $20 từ T0 giữ nguyên | Hoàn tất các cổng 0–3 trong ngân sách | Rep 1–2 / Pilot extended có thể thiếu nếu chạm trần; báo cáo số thực có |
| 16/11/2026 | `harness.infra_reason` bỏ qua dòng vô hại (`Predictive Test Selection`/`ge.junit.org` của junit5, host giả `divide-upstream-N` trong test shenyu). Khi nạp kết quả, bản ghi INFRA được chấm lại từ log build đã lưu; nếu không còn là INFRA thì không tính lượt thử và chạy lại | Thất bại thật (spotless, compile, test đỏ) bị xếp `network` vì các dòng trên -> chạy lại 3 lần rồi bị loại khỏi so sánh, thiên lệch có lợi cho nhánh hay sinh code sai trên junit5/shenyu. Trước sửa: ~100 bản ghi Full + ~70 gate1 | Mọi nhánh như nhau; một số instance quay lại mẫu số |
| 16/11/2026 | Aligned Success, Extract And Move: đáp án (method developer extract) đọc từ file **lớp đích** ở commit developer (`bench._extracted_in_target`); `summarize.py` tính lại `aligned` cho loại này từ `fields` đã lưu | Bản cũ tìm method trong file nguồn -> thiếu đáp án ở 99/142 bài, aligned luôn False. Sau sửa: có đáp án 141/142. Metric (Jaccard ≥ 0,8 + lớp đích) không đổi | Mọi nhánh như nhau; chỉ metric phụ |
| 16/11/2026 | Bỏ Pilot (mọi rep) và kiểm tra tuần tự/song song khỏi kế hoạch; chỉ chạy Full (original 7 nhánh, extended 431 Move, BoN) + P1. Song song: full 32 worker, `RESTEP_SLOTS=12`, P1 12 worker | Theo yêu cầu: kết quả lấy từ Full; Pilot chỉ để quyết định đi tiếp (mục 7) | Không có phương sai qua 3 lần chạy; BoN/CFL báo cáo trên Full rep 0 |
| 16/11/2026 | `harness.infra_reason`: log có vi phạm Checkstyle / Spotless thì không xếp INFRA | shenyu: build đỏ vì "You have 22 Checkstyle violations" (mã LLM) nhưng log test có "Connection refused" tới redis cục bộ -> bị xếp `network` và loại. Đây là thất bại thật theo cổng gốc | Mọi nhánh như nhau |
| 16/11/2026 | Thêm P4b: chấm lại đầu ra đã công bố (simple gpt-4o-mini/deepseek, RAG, multi-agent, agent gpt-4o) bằng chính harness của mình ở hai cổng: **strict** (`compileCommand` benchmark, build + test, metric chính) và **lenient** (không test; Gradle dùng đúng chuỗi lệnh `compile_experiment.py:40` của paper, Maven `-DskipTests` rồi tắt checkstyle/spotless/enforcer/pmd). Nhánh của mình chấm thêm cổng lenient. Đầu ra agent: file nguồn = `agentRefactoredCode`, Move lấy `target_file_path` + mã method từ lời gọi công cụ cuối cùng trong `agentChatLog`; không dựng lại được thì ghi riêng và tính thất bại. Script `restep_work/p4b_rescore.py`, bảng `p4b_report.py`; chạy sau lượt overnight (`run_p4b.sh`) | Số 438 của paper không so trực tiếp được với cổng của mình: code công bố build Gradle bằng `-x test`, còn dữ liệu rebuttal của tác giả (100 instance) cho thấy ~35–40% "success" của gpt-4o-mini/RAG/MA không qua test gốc (Maven: chủ yếu không compile; Gradle: compile + test). Cần mọi phương pháp dưới cùng một cổng | Mọi phương pháp như nhau; không gọi LLM. Hạn chế: agent gpt-4o mất ~1/3 đầu ra (log không lưu mã Move); cổng lenient cho Maven là phỏng đoán vì code paper chỉ còn lệnh Maven bị comment |
| 16/11/2026 | Sửa prompt nhánh B, Extract Method (`prompts.decision_block`): thay thân method của developer *sau commit* bằng các dòng của method *gốc* chứa câu lệnh được extract (giao tập câu lệnh như `metrics.alignment`; 221/441 bài có), và nhắc định dạng đầu ra (khối cuối phải là method gốc đã refactor + method mới). Chạy lại riêng B trên 441 bài Extract (`full_original_Bfix`); báo cáo B cũ và B mới | 338/440 bản ghi B cũ trượt ở RM vì LLM để method mới làm khối cuối, harness đọc khối cuối là method gốc -> lỗi cài đặt của nhánh, không phải tác dụng của quyết định | Chỉ nhánh B; ~$0,2 |
| 16/11/2026 | Rút gọn kế hoạch để kịp hạn: bỏ BoN; `full_extended` chỉ A và C (D, Z lấy từ `gate1_DZ_extended`); P4b chạy cổng lenient cho simple gpt-4o-mini đã công bố + A, C trước, strict và các baseline agent chỉ khi còn thời gian; P1 trên mẫu 100 bài (`ids_p1_sample100.txt`: 35 bài đã chạy + 65 ngẫu nhiên, seed 2026) thay vì 1.099 | Hạn nộp trong vài giờ | Không có H4 (BoN); trần oracle ước lượng từ mẫu 100 |
| 16/11/2026 | P4b cổng lenient chạy trên **mẫu ngẫu nhiên 300/1.099 bài** (`ids_p4b_sample300.txt`, seed 1116) cho đầu ra simple gpt-4o-mini đã công bố và nhánh A, C; tỷ lệ lenient báo cáo kèm khoảng tin cậy Wilson và quy ra 1.099. P4b, P1 chạy song song với hàng đợi chính | Chạy đủ 3.069 việc cần ~8 giờ, quá hạn nộp | Ước lượng có sai số mẫu; cổng strict của nhánh A, C vẫn trên đủ 1.099 bài |
| 24/11/2026 | Metric AS: Extract v2 (so câu lệnh bị lấy khỏi method gốc ở hai phía, thay cho so với thân method mới) và Inline SiteMatch (trước đó chưa có, AS = 0). `summarize.py` tính lại `aligned` từ `fields` đã lưu cho mọi nhánh | Kiểm tra trên chính lời giải developer: v1 chỉ coi 88/441 là khớp (developer đổi tên biến trong method mới); v2 coi 433/441 khớp, mã không đổi 0/441. SiteMatch khớp 63/63 bài xác định được | Mọi nhánh như nhau; chỉ metric phụ. AS tổng tăng ở mọi nhánh |
| 24/11/2026 | Lượt bổ sung v5 (chỉ gpt-4o-mini, hầu hết lời gọi từ cache), kế hoạch ghi trong `restep_work/reports/PLAN_v5_2026-11-24.md` trước khi có kết quả: (1) `--recheck-build-logs` cho bản ghi build trượt có log khớp mẫu hạ tầng; (2) `fair_noRM_*`: C, Z với `--inner-level struct --max-verify 1` trên 431 Move × 2 giao ước; (3) `fmt_*`: `--format-before-build` (spotless) cho mọi nhánh trên 88 bài từng trượt vì định dạng; (4) `extract_v5`: engine Extract, nhánh A (mẫu 40), Acand, C, D, Z trên 441 Extract | (1) giảm nhiễu hạ tầng; (2) trả lời phản biện "C có oracle trong vòng"; (3) kiểm tra lỗi định dạng có thiên vị nhánh nào không; (4) hoàn tất thiết kế hoán đổi cho Extract | (1) không đổi số nào vì build cache còn bật (ghi nhận 25/11); (2), (3) báo cáo như phân tích độ vững; (4) C, Acand chỉ 112/441 bài do lỗi HTTP 400 của OpenRouter, chỉ báo cáo sơ bộ; D, Z đủ tập (37 bài lỗi khóa Gradle bị loại) |
| 25/11/2026 | Phân tích nhóm con không đăng ký trước được đưa vào bản cuối: tách guava / không guava, tập developer qua cổng (535) và tập kiểm chứng được (271, developer qua cổng trừ guava) | Phát hiện ngày 24/11: lệnh build của cả 300 bài guava có `-DskipTests`, và 151/169 bài C thắng A là guava | Mọi nhánh như nhau; báo cáo với p chưa hiệu chỉnh, ghi rõ là phân tích khám phá |
| 01/12/2026 | Theo góp ý phản biện, thêm hai phân tích không đăng ký trước: (1) kết quả ở ngân sách vòng lặp k = 1, 2, 3, suy ra từ log của lượt k = 3 (`restep_work/budget_ablation.py`, không gọi API, không build lại); (2) phân bố số lần chạy lại hạ tầng trên `full_original`. Thêm mục 8.5 (bảng kịch bản thí nghiệm KB1 đến KB10) vào paper | Phản biện hỏi vì sao trần là 3 lần và đề nghị thử 1, 2 lần; đề nghị trình bày kịch bản thí nghiệm | Không đổi số liệu nào đã có. Kết luận H5 (C vs Z) được ghi là phụ thuộc ngân sách: ở k = 1 và 2, C hòa Z ở giao ước gốc và hơn Z ở giao ước mở rộng. BoN chưa tính vì log BoN không có trong bản sao dữ liệu |
| 20/12/2026 | Làm rõ mã sha256 `6976bac0...` ở dòng đầu nhật ký: bản tệp được băm ngày 15/11/2026 là **bản tiền-commit** trước khi khởi tạo kho Git, nên không có blob khớp chính xác trong lịch sử Git. Commit sớm nhất có mặt trong kho là commit gốc `55aa83a` (16/11/2026, đã chứa sẵn các dòng nhật ký 15–16/11; sha256 của `55aa83a:PREREGISTRATION.md` là `594899df28b323cf0d64a0cbc7bf6d127a0c34ad79e0369c9ac0775b9f311fe7`). Phần nội dung các mục 1–8 không đổi từ `55aa83a` đến nay (sha256 của phần mục 1–8 trước dòng 15/11 đầu tiên là `e17e8b80837755a970a6a7a0af91ca395423562a413e40f93c0629d5c764c74a`) | Minh bạch hóa nguồn gốc mã băm theo góp ý giảng viên | Không đổi nội dung mục 1–8 hay số liệu nào |
| 20/12/2026 | Thêm **ngoài đăng ký trước**: (1) thí nghiệm đổi model KB11 với `GPT-4o` (`gpt4o-full-002`) và `Llama 3.3 70B` (`kb11_llama70b`) trên 200 bài Move, nhánh Acand và C (`kb11_table.py`); (2) phân tích mức tập trung theo commit (`commit_analysis.py`: bootstrap cụm commit, bỏ 1/3/5 commit góp nhiều nhất) | Trả lời góp ý đánh giá lần 2 về thí nghiệm đa model và ảnh hưởng của các commit trong guava | Không đổi số liệu chính `gpt-4o-mini`; báo cáo tách riêng là phân tích thăm dò/ngoài đăng ký |
| 23/12/2026 | Thêm **ngoài đăng ký trước**: (1) khôi phục lượt `Sonnet 5.5` (`kb11_sonnet55`, `kb11_sonnet55_rm` — câu trả lời tạo ngoài pipeline, không lưu tham số sinh) làm kết quả thăm dò để thống nhất giữa mọi bản tài liệu; (2) thêm bảng KB11 chỉ gồm các bài mà bộ đọc đọc được câu trả lời Acand và thống kê `64/77` bài C thắng với Llama rơi vào câu không đọc được; (3) đối chiếu bộ đọc đầu ra với mã gốc `SWE-Refactor/code/llm_refactoring.py`; (4) phát hành danh sách 271 bài kiểm chứng được (`Evidence/VERIFIABLE_271.txt`, sinh bởi `verifiable_subset.py`); (5) bổ sung điều kiện (v) khởi tạo tĩnh lớp đích vào Mệnh đề 3 và phản ví dụ thứ hai trong `Code/experiments/phan_vi_du_field_lift.py`; (6) khôi phục nguyên bản slide tiến độ 3, 4 và hai thư mục `Archive/` ngày cũ kèm đính chính | Trả lời góp ý lần 3 (`GopY_NhomKHMT01_ReStep.docx`) trước hạn 24/12/2026 | Không đổi kết quả chính `gpt-4o-mini`; phạm vi KB11 được giới hạn chặt theo bảng câu đọc được và lượt Sonnet 5.5 được gắn nhãn thăm dò |

# Reference — tài liệu tham khảo và quy trình tìm kiếm

Thư mục này gom (1) **quy trình tìm kiếm tài liệu** có hệ thống và (2) **danh mục tham khảo**
của tiểu luận ReStep. Bảng so sánh và đối chiếu tính mới nằm ở [`MATRIX_OF_NOVELTY.md`](MATRIX_OF_NOVELTY.md).

> **TLTK dạng PDF.** Theo thông báo, các file PDF đã lấy về đặt tại [`pdf/`](pdf/): 32 tài liệu có
> giấy phép CC BY hoặc CC BY-SA trên arXiv (danh sách và giấy phép từng bài ở `pdf/README.md`).
> Repo không chứa PDF bản quyền; mỗi mục còn lại đều có DOI/arXiv để tải lại từ nguồn.

## 1. Danh mục chính thức

Danh mục 63 tài liệu (54 tài liệu ban đầu, 7 công trình bổ sung ngày 14/12 ở mục 7, và 2 công trình bổ sung ngày 23/12 ở mục 8; có DOI/arXiv, đã kiểm từng liên kết) nằm trong bài báo bản cuối:
[`../Paper/ban_tieng_viet/PAPER_ReStep_final.md`](../Paper/ban_tieng_viet/PAPER_ReStep_final.md) → mục **Tài liệu tham khảo**.
Bốn ghi chú tổng quan theo chủ đề: [`tham_khao/`](tham_khao/).

## 2. Cơ sở dữ liệu và thời điểm tìm

| Cơ sở dữ liệu | Phạm vi dùng |
|---|---|
| ACM Digital Library | hội nghị/tạp chí SE (ICSE, FSE, ASE, ICSME, SANER, MSR, TOSEM) |
| IEEE Xplore | TSE và hội nghị IEEE |
| Scopus | dò chéo, lọc theo trích dẫn |
| arXiv (cs.SE, cs.LG) | tiền ấn phẩm 2024–2026 |
| Semantic Scholar / Google Scholar | tìm xuôi–ngược trích dẫn (snowballing) |

Cửa sổ thời gian: 2009–2026 cho nền tảng (RefactoringMiner, JMove…), tập trung 2023–2026 cho
refactoring bằng LLM. Ngày tìm cụ thể không được ghi lại; đợt bổ sung ở mục 7 hoàn thành ngày 14/12/2026.

## 3. Bộ từ khóa (4 nhóm)

| Nhóm | Từ khóa tiếng Anh | Tiếng Việt |
|---|---|---|
| Bài toán | automated refactoring; Move Method; Extract Method; LLM-based refactoring | tái cấu trúc tự động; chuyển method; trích method |
| Đánh giá | benchmark validity; test oracle; plausible vs correct patch; evaluation harness | tính hợp lệ của benchmark; oracle kiểm thử; bản vá hợp lý và bản vá đúng |
| Kiến trúc | LLM + IDE; tool-augmented LLM; refactoring engine; agentic refactoring | LLM kết hợp công cụ; engine refactoring |
| Phân tích | failure attribution; counterfactual ablation; behavior preservation | quy kết lỗi; hoán đổi phản thực tế; bảo toàn hành vi |

**Chuỗi truy vấn mẫu:**

```
("refactoring") AND ("large language model" OR LLM OR agent)
  AND (benchmark OR evaluation OR oracle OR "behavior preservation")
  — năm 2018–2026
("benchmark validity" OR "construct validity") AND ("software engineering" OR "code")
  AND (oracle OR test OR patch)
("Move Method" OR "Extract Method") AND (recommendation OR LLM OR IDE)
```

## 4. Sơ đồ lọc (kiểu PRISMA)

```
Tìm được (tất cả CSDL + snowballing)        N1 = không ghi nhận
  → loại trùng                              N2 = không ghi nhận
  → sàng theo tiêu đề                        N3 = không ghi nhận
  → sàng theo tóm tắt                        N4 = không ghi nhận
  → đọc toàn văn                             N5 = không ghi nhận
  → giữ lại và trích dẫn                     N6 = 63 (54 + 7 ngày 14/12 + 2 ngày 23/12)
```

Tìm xuôi/ngược trích dẫn (snowballing) xuất phát từ: SWE-Refactor [1], MANTRA [2],
MM-assist [6], CodeTaste [11], PatchDiff/SWE-ABS [14, 15].

> **Vì sao N1–N5 để "không ghi nhận".** Việc tìm tài liệu là tìm có chủ đích (vài chục truy
> vấn và snowballing), không phải tổng quan hệ thống, và nhóm không lưu số bản ghi ở từng bước
> sàng lọc. Nhóm không điền số ước lượng hay số dựng lại sau. Đây là một giới hạn của phần tổng
> quan, đã nêu ở tiểu luận mục 2.1, bài báo mục 3 và phụ lục quy trình tìm kiếm của bản tiếng Anh;
> nó không ảnh hưởng đến các thực nghiệm. `N6 = 63` là danh mục cuối đã trích dẫn.
> Riêng 7 công trình ở mục 7 có nguồn gốc rõ: do giảng viên gợi ý, nhóm xác minh từng bài.

## 5. Tiêu chí chọn / loại

**Chọn:** (a) benchmark hoặc phương pháp refactoring mã (ưu tiên mức method, Java);
(b) tính hợp lệ của oracle / test cho benchmark sinh-sửa mã; (c) quy kết lỗi, hoán đổi,
ablation; (d) khuyến nghị Move/Extract Method cổ điển làm nền.
**Loại:** không liên quan refactoring/đánh giá; trùng bản (giữ bản mới nhất, ghi cả hội nghị
lẫn arXiv); blog/chưa bình duyệt chỉ giữ làm tài liệu phụ và ghi rõ.

## 6. Tổ chức 63 tài liệu theo 6 chủ đề

Khớp mục 3 của bài báo:

1. Benchmark refactoring và tính hợp lệ của oracle — SWE-bench Verified, SWE-Bench+, UTBoost, SWE-ABS, PatchDiff; bổ sung 2026: SWE-Bench ProMax, FrontierRefactor, Foundation Models as Oracles, BetterBench, ABC; bổ sung 23/12: thiên lệch định dạng và kiểm toán bộ chấm (Macedo và cộng sự, Hasan & Lwowski).
2. Refactoring bằng LLM — MANTRA, RefactoringMirror, RefAgent, iSMELL, CodeTaste, RefactorBench; bổ sung 2026: RefactorAssist, REFINE.
3. LLM đề xuất + công cụ thực thi — EM-Assist, MM-assist, CoRenameAgent, AutoClean, MELT/PyCraft.
4. Quy kết lỗi và thay thế oracle — Who&When, AgenTracer, oracle-retrieval SWE-bench.
5. Bảo toàn hành vi và metric đồng thuận developer — fuzzing vi sai, Soares 2013, Rachatasumrit 2012.
6. Khuyến nghị Move Method — Tsantalis/JMove, MethodBook, feTruth, HMove, PathMove.

## 7. Công trình giảng viên gợi ý bổ sung — đã xác minh và trích dẫn (14/12/2026)

Mỗi công trình dưới đây đã được đối chiếu với bản gốc: tên, tác giả và ngày nộp lấy từ API arXiv,
nơi đăng lấy từ trang hội nghị hoặc trang proceedings. Nội dung trích dẫn trong bài lấy từ tóm tắt
gốc; riêng chi tiết test ẩn và bộ thăm dò vi sai của FrontierRefactor được đối chiếu thêm với
toàn văn (arxiv.org/html/2610.25834v1, mục 3). Số thứ tự là số trong bản tiếng Việt và `Paper/latex/refs.bib`; tiểu luận
đánh số cộng thêm 5 (vì có 5 tài liệu nền [55]–[59]).

| # (bài báo / tiểu luận) | Công trình | Nguồn đã kiểm | Trích ở |
|---|---|---|---|
| 55 / 60 | SWE-Bench ProMax (Shi và cộng sự), COLM 2026 | arXiv:2608.09802 | §3.1 / mục 2.3 |
| 56 / 61 | FrontierRefactor (Wang và cộng sự) | arXiv:2610.25834 | §3.1 / mục 2.3 |
| 57 / 62 | Foundation Models as Oracles for Refactoring Correctness Detection (Gheyi và cộng sự), Empirical Software Engineering (đã nhận đăng) | arXiv:2605.02096 | §3.1 / mục 2.3 |
| 58 / 63 | BetterBench (Reuel và cộng sự), NeurIPS 2024 D&B | arXiv:2411.12990 | §3.1 / mục 2.3 |
| 59 / 64 | Checklist ABC (Zhu và cộng sự), NeurIPS 2025 D&B | arXiv:2507.02825 | §3.1 / mục 2.3 |
| 60 / 65 | RefactorAssist (Cordeiro, Noei, Zou) | arXiv:2608.00924 | §3.2 / mục 2.4 |
| 61 / 66 | REFINE (Waseem, Ahmad, Abrahamsson) | arXiv:2608.23611 | §3.2 / mục 2.4 |

Lưu ý: tên REFINE còn được dùng cho một công trình sửa lỗi chương trình khác (arXiv:2510.03588);
bài được trích là bản về refactoring (arXiv:2608.23611).

Cập nhật nơi đăng cho tài liệu đã có:

- SWE-ABS [15]: ICML 2026, PMLR 306:149974–150011 (đối chiếu trên proceedings.mlr.press).
- Fuzzing vi sai [10]: workshop LLMTrust 2026, đồng tổ chức với FSE 2026 (đối chiếu trên trang
  conf.researchr.org: tác giả Dristi và Dwyer, khớp với arXiv).

Đồng thời đã bổ sung đủ tên tác giả cho các mục trước đây chỉ ghi họ hoặc "et al." ([5], [10],
[14]–[17], [22]–[25], [27], [29]–[31], [35], [41]–[43], [46], [50], [52]–[54]), lấy từ arXiv
hoặc Crossref; mục [21] có tên đầy đủ là Radin Shayanfar và Keheliya Gallaba.

## 8. Công trình bổ sung về bộ đọc và thiên lệch định dạng đầu ra (23/12/2026)

Theo góp ý lần 3 (`GopY_NhomKHMT01_ReStep.docx`), nhóm đọc và bổ sung hai công trình về thiên lệch định dạng đầu ra và kiểm toán bộ chấm:

| # (bài báo / tiểu luận) | Công trình | Nguồn đã kiểm | Trích ở |
|---|---|---|---|
| 62 / 67 | Marcos Macedo, Yuan Tian, Filipe R. Cogo, Bram Adams, *Output Format Biases in the Evaluation of Large Language Models for Code Translation*, IEEE/ACM FORGE 2024 (pp. 57–68) & Empirical Software Engineering | arXiv:2403.17214 | §3.1, §4, §9.12 / mục 2.3, 5.2, 5.8.8 |
| 63 / 68 | Ahmad Jarjis Hasan, Jonathan Lwowski, *Same Outputs, Different Scores: Auditing the Unchecked Graders of Multimodal LLM Benchmarks* | arXiv:2611.03377 | §3.1, §4, §9.12 / mục 2.3, 5.2, 5.8.8 |

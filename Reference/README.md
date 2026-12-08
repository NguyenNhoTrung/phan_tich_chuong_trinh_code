# Reference — tài liệu tham khảo và quy trình tìm kiếm

Thư mục này gom (1) **quy trình tìm kiếm tài liệu** có hệ thống và (2) **danh mục tham khảo**
của tiểu luận ReStep. Mục tiêu là đáp ứng Tiêu chí 1 của giảng viên: ghi rõ *từ khóa, chuỗi
truy vấn, cơ sở dữ liệu, ngày tìm, tiêu chí chọn/loại* để người đọc biết 54 tài liệu được
chọn ra sao.

> **TLTK dạng PDF.** Theo thông báo, các file PDF đã lấy về nên đặt tại đây (`Reference/pdf/…`).
> Repo không chứa PDF bản quyền; mỗi mục trong danh mục đều có DOI/arXiv để tải lại từ nguồn.

## 1. Danh mục chính thức

Danh mục 54 tài liệu (có DOI/arXiv, đã kiểm từng liên kết) nằm trong bài báo bản cuối:
[`../final/PAPER_ReStep_final.md`](../final/PAPER_ReStep_final.md) → mục **Tài liệu tham khảo**.
Bốn ghi chú tổng quan theo chủ đề: [`../final/tham_khao/`](../final/tham_khao/).

## 2. Cơ sở dữ liệu và thời điểm tìm

| Cơ sở dữ liệu | Phạm vi dùng |
|---|---|
| ACM Digital Library | hội nghị/tạp chí SE (ICSE, FSE, ASE, ICSME, SANER, MSR, TOSEM) |
| IEEE Xplore | TSE và hội nghị IEEE |
| Scopus | dò chéo, lọc theo trích dẫn |
| arXiv (cs.SE, cs.LG) | tiền ấn phẩm 2024–2026 |
| Semantic Scholar / Google Scholar | tìm xuôi–ngược trích dẫn (snowballing) |

Cửa sổ thời gian: 2009–2026 cho nền tảng (RefactoringMiner, JMove…), tập trung 2023–2026 cho
refactoring bằng LLM. *Ngày tìm chính: nhóm điền từ nhật ký tìm kiếm.*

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
Tìm được (tất cả CSDL + snowballing)        N1 = [nhóm điền]
  → loại trùng                              N2 = [nhóm điền]
  → sàng theo tiêu đề                        N3 = [nhóm điền]
  → sàng theo tóm tắt                        N4 = [nhóm điền]
  → đọc toàn văn                             N5 = [nhóm điền]
  → giữ lại và trích dẫn                     N6 = 54
```

Tìm xuôi/ngược trích dẫn (snowballing) xuất phát từ: SWE-Refactor [1], MANTRA [2],
MM-assist [6], CodeTaste [11], PatchDiff/SWE-ABS [14, 15].

> Các ô `N1…N5` phải điền bằng **số thật** từ nhật ký tìm kiếm của nhóm (xuất từ ACM/IEEE/Scopus).
> Không điền số ước lượng. `N6 = 54` là danh mục cuối đã trích dẫn.

## 5. Tiêu chí chọn / loại

**Chọn:** (a) benchmark hoặc phương pháp refactoring mã (ưu tiên mức method, Java);
(b) tính hợp lệ của oracle / test cho benchmark sinh-sửa mã; (c) quy kết lỗi, hoán đổi,
ablation; (d) khuyến nghị Move/Extract Method cổ điển làm nền.
**Loại:** không liên quan refactoring/đánh giá; trùng bản (giữ bản mới nhất, ghi cả hội nghị
lẫn arXiv); blog/chưa bình duyệt chỉ giữ làm tài liệu phụ và ghi rõ.

## 6. Tổ chức 54 tài liệu theo 6 chủ đề

Khớp mục 3 của bài báo:

1. Benchmark refactoring và tính hợp lệ của oracle — SWE-bench Verified, SWE-Bench+, UTBoost, SWE-ABS, PatchDiff.
2. Refactoring bằng LLM — MANTRA, RefactoringMirror, RefAgent, iSMELL, CodeTaste, RefactorBench.
3. LLM đề xuất + công cụ thực thi — EM-Assist, MM-assist, CoRenameAgent, AutoClean, MELT/PyCraft.
4. Quy kết lỗi và thay thế oracle — Who&When, AgenTracer, oracle-retrieval SWE-bench.
5. Bảo toàn hành vi và metric đồng thuận developer — fuzzing vi sai, Soares 2013, Rachatasumrit 2012.
6. Khuyến nghị Move Method — Tsantalis/JMove, MethodBook, feTruth, HMove, PathMove.

## 7. Công trình giảng viên gợi ý bổ sung — CHƯA trích dẫn, cần xác minh

Giảng viên nêu một số công trình 2026 rất gần chủ đề để sàng thêm. **Nhóm phải tự tìm, đọc
toàn văn và xác minh từng công trình (DOI/arXiv có thật, đúng nội dung) trước khi đưa vào
danh mục** — không trích dẫn khi chưa kiểm được bản gốc:

- "Foundation Models as Oracles for Refactoring Correctness Detection" (trực tiếp cùng chủ đề oracle).
- REFINE; RefactorAssist; FrontierRefactor; SWE-Bench ProMax (refactoring đa ngôn ngữ quy mô lớn).
- Cập nhật nơi đăng: SWE-ABS (ICML 2026, PMLR v306); fuzzing vi sai (workshop LLMTrust@FSE 2026).
- Mảng phương pháp luận đánh giá benchmark: BetterBench (NeurIPS 2024), checklist ABC cho agent benchmark.

Mỗi mục khi xác minh xong: thêm vào danh mục bài báo và cập nhật ô `N6`.

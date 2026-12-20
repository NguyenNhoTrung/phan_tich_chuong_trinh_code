# Đọc tay bổ sung: 4 ca `disagree_ok` ngoài mẫu 10 ca

Tầng `disagree_ok` có 14 ca (lời giải C qua oracle ở Move khác file nhưng khác lớp đích của developer).
`MANUAL_REVIEW.md` lấy mẫu 10 ca (seed 0). Tệp này đọc nốt 4 ca còn lại. Thẻ sinh bằng
`restep_work/manual_review.py --run full_original --per 14 --seed 0` (bản mới, in cả lớp LLM chọn và lớp engine thực sự nộp).
Mẫu 10 ca sinh lại bằng lệnh `--per 10` trùng khớp với `MANUAL_REVIEW.md`.

| Ca | Nguồn nhãn | Người 1 (Tươi) | Người 2 (Nguyên) |
|---|---|---|---|
| `commons-io::d6e836d4…_53_55__67_69` | Đã chấm ở tầng C_win, cùng câu hỏi về lớp đích | KHÔNG_HỢP_LÝ · `rm_miss_or_mismatch` | KHÔNG_HỢP_LÝ · `rm_miss_or_mismatch` |
| `hibernate-search::2b1681e3…_60_66__72_78` | Đã chấm ở tầng C_win, cùng câu hỏi về lớp đích | KHÔNG_HỢP_LÝ · `grounding_hallucination` | KHÔNG_HỢP_LÝ · `grounding_hallucination` |
| `javaparser::0e81f51c…_61_70__56_64` | Claude soạn đề xuất, **Tươi duyệt 14/12/2026** | KHÔNG_HỢP_LÝ · `grounding_hallucination` | chưa chấm |
| `javaparser::60236c61…_110_129__31_50` | Claude soạn đề xuất, **Tươi duyệt 14/12/2026** | KHÔNG_HỢP_LÝ · `grounding_hallucination` | chưa chấm |

Tươi đã duyệt hai nhãn đề xuất ngày 14/12/2026; chúng được ghi vào `experiments/manual_review_Tuoi_Nguyen.json`
(tầng `disagree_ok`, ghi chú nêu nguồn). Nguyên chưa chấm hai ca này nên chúng không vào κ.
Trên đủ 14 ca của tầng: HỢP_LÝ 3/14 (CI Wilson 95%: 8–48%), dùng trong `Paper/ban_tieng_viet/PAPER_ReStep_final.md` mục 9.3.

## Lý do

**javaparser `0e81f51c…_61_70__56_64`.** Method `solveMethodAsUsage` của `TypeUsageOfTypeParameter` duyệt các bound
của tham số kiểu và hỏi từng bound. LLM chọn interface `TypeUsage`, nhưng engine rơi sang ứng viên khác và nộp
`MethodUsage`: một lớp giá trị mô tả một lần dùng method đã giải, không biết gì về tham số kiểu hay bound.
Lời giải biến logic thành `public static` trong `MethodUsage`, nhận thêm tham số `TypeParameter`, và để lại một
override gọi sang. Qua build/test/RM nhưng vị trí mới không hợp chức năng. Developer chuyển vào
`MethodCallExprContext` (ngữ cảnh giải lời gọi method), nơi logic này được dùng.

**javaparser `60236c61…_110_129__31_50`.** `moduleRequires` kiểm tra cú pháp `module … requires`, một tính năng của
Java 9; developer chuyển nó sang `Java9ValidatorTest`. C chuyển thân test sang `Java1_0ValidatorTest` dưới dạng
`public static void moduleRequires(String)` (mất `@Test`), vẫn gọi `Java1_2ValidatorTest.javaParser`, và để lại
một test `@Test` gọi sang. Hành vi giữ nguyên nên qua oracle, nhưng đặt test module Java 9 vào lớp test của
Java 1.0 và để lớp đó phụ thuộc parser của Java 1.2 là đích sai về chức năng. Lý do LLM nêu
("tương tự các kịch bản kiểm tra") không dựa trên nội dung method.

## Thẻ

### `commons-io::d6e836d453c75d3ff5de3860fb863ed7277ddd52_53_55__67_69`

- Loại: **Move Method** · dự án `commons-io` · khác file
- RefactoringMiner: `private newInputStream() : ByteArrayInputStream from class org.apache.commons.io.UncheckIOTest to private newInputStream() : ByteArrayInputStream from class org.apache.commons.io.function.UncheckTest`
- Developer: đích `org.apache.commons.io.function.UncheckTest` · file `src/test/java/org/apache/commons/io/function/UncheckTest.java`
- **A**: official=False aligned=False · chọn `src/test/java/org/apache/commons/io/IOUtilsTest.java` · route=None · msg: `RM did not detect Move Method`
- **C**: official=True aligned=False · chọn `src/test/java/org/apache/commons/io/ByteOrderMarkTest.java` · route=engine · msg: `RM detected Move Method`
  - lý do LLM: _The method most naturally belongs in ByteOrderMarkTest as it likely deals with byte streams related to byte order marks._
- **Z**: official=True aligned=False · chọn `src/test/java/org/apache/commons/io/ByteOrderMarkTest.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=False aligned=False · chọn `src/main/java/org/apache/commons/io/IOUtils.java` · route=None · msg: `RM did not detect Move Method`

### `hibernate-search::2b1681e3aa7954b7bc13ca4a75761f30d915b03a_60_66__72_78`

- Loại: **Move Method** · dự án `hibernate-search` · khác file
- RefactoringMiner: `public mappingContainsExpectedEntities() : void from class org.hibernate.search.documentation.mapper.pojo.standalone.entrypoints.StandalonePojoConfigurerIT to public mappingContainsExpectedEntities() : void from class or`
- Developer: đích `org.hibernate.search.documentation.mapper.pojo.standalone.entrypoints.StandalonePojoEntryPointsIT` · file `documentation/src/test/java/org/hibernate/search/documentation/mapper/pojo/standalone/entrypoints/StandalonePojoEntryPointsIT.java`
- **A**: official=False aligned=False · chọn `documentation/src/test/java/org/hibernate/search/documentation/testsupport/TestConfiguration.java` · route=None · msg: `RM did not detect Move Method`
- **C**: official=True aligned=False · chọn `documentation/src/test/java/org/hibernate/search/documentation/mapper/pojo/standalone/entrypoints/Associate.java` · route=engine · msg: `RM detected Move Method`
  - lý do LLM: _The method tests the expected entities which are directly related to the classes Associate, Book, and Manager, making them the most suitable candidates._
- **Z**: official=True aligned=False · chọn `documentation/src/test/java/org/hibernate/search/documentation/mapper/pojo/standalone/entrypoints/Associate.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=False aligned=False · chọn `documentation/src/test/java/org/hibernate/search/documentation/testsupport/TestConfiguration.java` · route=None · msg: `RM did not detect Move Method`

### `javaparser::0e81f51c40996b42cb262dc2397126cee8f60965_61_70__56_64`

- Loại: **Move Method** · dự án `javaparser` · khác file
- RefactoringMiner: `public solveMethodAsUsage(name String, parameterTypes List<TypeUsage>, typeSolver TypeSolver, invokationContext Context) : Optional<MethodUsage> from class me.tomassetti.symbolsolver.model.typesystem.TypeUsageOfTypeParam`
- Developer: đích `me.tomassetti.symbolsolver.resolution.javaparser.contexts.MethodCallExprContext` · file `src/main/java/me/tomassetti/symbolsolver/resolution/javaparser/contexts/MethodCallExprContext.java`
- **A**: official=True aligned=False · chọn `src/main/java/me/tomassetti/symbolsolver/resolution/MethodResolutionLogic.java` · route=None · msg: `RM detected Move Method`
- **C**: official=True aligned=False · LLM chọn `src/main/java/me/tomassetti/symbolsolver/model/typesystem/TypeUsage.java` · **nộp `src/main/java/me/tomassetti/symbolsolver/model/typesystem/MethodUsage.java`** (engine rơi sang ứng viên khác) · route=engine · msg: `RM detected Move Method`
  - lý do LLM: _The method logically belongs to TypeUsage as it deals with resolving method usage based on type parameters._
- **Z**: official=True aligned=False · chọn `src/main/java/me/tomassetti/symbolsolver/model/typesystem/MethodUsage.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=True aligned=False · chọn `src/main/java/me/tomassetti/symbolsolver/resolution/MethodResolutionLogic.java` · route=None · msg: `RM detected Move Method`

### `javaparser::60236c613723e7add97cc5e529d0d9bad02872ff_110_129__31_50`

- Loại: **Move Method** · dự án `javaparser` · khác file
- RefactoringMiner: `public moduleRequires() : void from class com.github.javaparser.ast.validator.Java1_2ValidatorTest to public moduleRequires() : void from class com.github.javaparser.ast.validator.Java9ValidatorTest`
- Developer: đích `com.github.javaparser.ast.validator.Java9ValidatorTest` · file `javaparser-testing/src/test/java/com/github/javaparser/ast/validator/Java9ValidatorTest.java`
- **A**: official=False aligned=None · chọn `None` · route=None · msg: `cannot find moved method name`
- **C**: official=True aligned=False · chọn `javaparser-testing/src/test/java/com/github/javaparser/ast/validator/Java1_0ValidatorTest.java` · route=engine · msg: `RM detected Move Method`
  - lý do LLM: _The method 'moduleRequires' is related to validation of module requirements, making it most suitable for the Java1_0ValidatorTest class which deals with similar validation scenarios._
- **Z**: official=True aligned=False · chọn `javaparser-testing/src/test/java/com/github/javaparser/ast/CompilationUnitTest.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=False aligned=False · chọn `javaparser-testing/src/test/java/com/github/javaparser/modules/ModuleDeclarationTest.java` · route=None · msg: `[ERROR] restep_work/repos/.wt/javaparser/0/javaparser-testing/src/test/java/com/github/javaparser/modules/ModuleDeclarationTest.java:[176,64] cannot find symbol`


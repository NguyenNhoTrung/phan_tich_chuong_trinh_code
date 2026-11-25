# Đọc tay: full_original (rep 0, seed 0, 10 ca/tầng)

| Tầng | Tổng số ca | Lấy mẫu |
|---|---|---|
| disagree_ok | 14 | 10 |
| agree_fail | 41 | 10 |
| C_win | 24 | 10 |
| C_loss | 9 | 9 |
| A_fail_move | 411 | 10 |
| inline_mis | 2 | 2 |

Hai người đọc độc lập rồi đối chiếu; báo cáo tỷ lệ HỢP_LÝ của `disagree_ok` kèm Cohen's κ.

## disagree_ok

### `commons-io::d6e836d453c75d3ff5de3860fb863ed7277ddd52_46_51__51_56`

- Loại: **Move Method** · dự án `commons-io` · khác file
- RefactoringMiner: `private assertUncheckedIOException(expected IOException, e UncheckedIOException) : void from class org.apache.commons.io.UncheckIOTest to private assertUncheckedIOException(expected IOException, e UncheckedIOException) :`
- Developer: đích `org.apache.commons.io.function.UncheckTest` · file `src/test/java/org/apache/commons/io/function/UncheckTest.java`
- **A**: official=False aligned=False · chọn `src/test/java/org/apache/commons/io/ExceptionAssertions.java` · route=None · msg: `target file does not exist`
- **C**: official=True aligned=False · chọn `['src/test/java/org/apache/commons/io/ByteOrderMarkTest.java', None]` · route=engine · msg: `RM detected Move Method`
  - lý do LLM: _The method assertUncheckedIOException is most relevant to testing IO exceptions, making it a natural fit for ByteOrderMarkTest, which likely deals with IO operations._
- **Z**: official=True aligned=False · chọn `src/test/java/org/apache/commons/io/ByteOrderMarkTest.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=False aligned=False · chọn `src/test/java/org/apache/commons/io/UncheckedIOExceptionsTest.java` · route=None · msg: `[ERROR] Tests run: 16, Failures: 2, Errors: 0, Skipped: 0, Time elapsed: 0.176 s <<< FAILURE! - in org.apache.commons.io.filefilter.SymbolicLinkFileFilterTest
[`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `guava::07eed063f9dd2b6b6b121f76d9656f8e61fb61c7_2066_2069__72_75`

- Loại: **Move Method** · dự án `guava` · khác file
- RefactoringMiner: `public waitForCall() : void from class com.google.common.util.concurrent.FuturesTest.SingleCallListener to public waitForCall() : void from class com.google.common.util.concurrent.JdkFutureAdaptersTest.SingleCallListener`
- Developer: đích `com.google.common.util.concurrent.JdkFutureAdaptersTest.SingleCallListener` · file `android/guava-tests/test/com/google/common/util/concurrent/JdkFutureAdaptersTest.java`
- **A**: official=False aligned=False · chọn `android/guava-tests/test/com/google/common/util/concurrent/FutureUtils.java` · route=None · msg: `target file does not exist`
- **C**: official=True aligned=False · chọn `['guava-gwt/src-super/java/util/super/java/util/concurrent/CountDownLatch.java', None]` · route=engine · msg: `RM detected Move Method`
  - lý do LLM: _The method 'waitForCall' is closely related to the functionality of CountDownLatch, making it most suitable to reside there._
- **Z**: official=True aligned=False · chọn `guava-gwt/src-super/java/util/super/java/util/concurrent/CountDownLatch.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=False aligned=False · chọn `android/guava/src/com/google/common/util/concurrent/Futures.java` · route=None · msg: `RM did not detect Move Method`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `guava::12af215974de4b1db65e226270f7bd82be58d3ac_110_116__102_108`

- Loại: **Move Method** · dự án `guava` · khác file
- RefactoringMiner: `public testAbstractMethod() : void from class com.google.common.reflect.ElementTest to public testAbstractMethod() : void from class com.google.common.reflect.InvokableTest`
- Developer: đích `com.google.common.reflect.InvokableTest` · file `android/guava-tests/test/com/google/common/reflect/InvokableTest.java`
- **A**: official=False aligned=None · chọn `None` · route=None · msg: `invalid target path: To perform the requested refactoring operation, we will move the `testAbstractMe`
- **C**: official=True aligned=False · chọn `['android/guava-tests/test/com/google/common/reflect/AbstractInvocationHandlerTest.java', None]` · route=engine · msg: `RM detected Move Method`
  - lý do LLM: _The method testAbstractMethod is most relevant to AbstractInvocationHandlerTest as it likely deals with abstract methods and their properties._
- **Z**: official=True aligned=False · chọn `android/guava-tests/test/com/google/common/reflect/AbstractInvocationHandlerTest.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=True aligned=True · chọn `android/guava-tests/test/com/google/common/reflect/InvokableTest.java` · route=None · msg: `RM detected Move Method`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `guava::b03067f2c78b2352cba8f5136c9aa0be667068a5_67_72__157_162`

- Loại: **Move Method** · dự án `guava` · khác file
- RefactoringMiner: `public inDegree_oneEdge() : void from class com.google.common.graph.AbstractUndirectedGraphTest to public inDegree_oneEdge() : void from class com.google.common.graph.ConfigurableSimpleUndirectedGraphTest`
- Developer: đích `com.google.common.graph.ConfigurableSimpleUndirectedGraphTest` · file `android/guava-tests/test/com/google/common/graph/ConfigurableSimpleUndirectedGraphTest.java`
- **A**: official=True aligned=False · chọn `android/guava-tests/test/com/google/common/graph/AbstractDirectedGraphTest.java` · route=None · msg: `RM detected Move Method`
- **C**: official=True aligned=False · chọn `['android/guava-tests/test/com/google/common/graph/ConfigurableSimpleUndirectedGraphTest.java', None]` · route=engine · msg: `RM detected Move Method`
  - lý do LLM: _The method belongs in ConfigurableSimpleUndirectedGraphTest as it directly tests the inDegree functionality of an undirected graph implementation._
- **Z**: official=True aligned=False · chọn `android/guava-tests/test/com/google/common/graph/ConfigurableSimpleDirectedGraphTest.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=True aligned=False · chọn `android/guava-tests/test/com/google/common/graph/AbstractDirectedGraphTest.java` · route=None · msg: `RM detected Move Method`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `hibernate-search::314cff098d6147b783fa091ce3ebcc54a87522aa_109_114__83_88`

- Loại: **Move And Rename Method** · dự án `hibernate-search` · khác file
- RefactoringMiner: `public shutDown() : void from class org.hibernate.search.integrationtest.batch.jsr352.component.EntityReaderComponentIT to public shutdown() : void from class org.hibernate.search.integrationtest.batch.jsr352.massindexin`
- Developer: đích `org.hibernate.search.integrationtest.batch.jsr352.massindexing.EntityManagerFactoryRetrievalIT` · file `integrationtest/mapper/orm-batch-jsr352/src/test/java/org/hibernate/search/integrationtest/batch/jsr352/massindexing/EntityManagerFactoryRetrievalIT.java`
- **A**: official=False aligned=False · chọn `integrationtest/mapper/orm-batch-jsr352/src/test/java/org/hibernate/search/integrationtest/batch/jsr352/util/PersistenceUnitTestUtil.java` · route=None · msg: `[INFO] Hibernate Search Utils - Common .................... FAILURE [  4.389 s]
[INFO] BUILD FAILURE
[log: build_logs/hibernate-search/e4d8da363cdae4d9.log]`
- **C**: official=True aligned=False · chọn `['integrationtest/mapper/orm-batch-jsr352/src/test/java/org/hibernate/search/integrationtest/batch/jsr352/component/HibernateSearchPartitionMapperComponentIT.java', None]` · route=engine · msg: `RM detected Move And Rename Method`
  - lý do LLM: _The method is related to resource management and cleanup, which is more relevant to the HibernateSearchPartitionMapperComponentIT class that likely deals with partition mapping and resource handling._
- **Z**: official=False aligned=None · chọn `None` · route=None · msg: `no feasible candidate passed inner checks`
- **CFL**: official=False aligned=False · chọn `integrationtest/mapper/orm-batch-jsr352/src/test/java/org/hibernate/search/integrationtest/batch/jsr352/util/PersistenceUnitTestUtil.java` · route=None · msg: `[INFO] Hibernate Search Utils - Common .................... FAILURE [  4.389 s]
[INFO] BUILD FAILURE
[log: build_logs/hibernate-search/e4d8da363cdae4d9.log]`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `hibernate-search::314cff098d6147b783fa091ce3ebcc54a87522aa_92_94__90_92`

- Loại: **Move Method** · dự án `hibernate-search` · khác file
- RefactoringMiner: `protected getPersistenceUnitName() : String from class org.hibernate.search.integrationtest.batch.jsr352.massindexing.AbstractBatchIndexingIT to protected getPersistenceUnitName() : String from class org.hibernate.search`
- Developer: đích `org.hibernate.search.integrationtest.batch.jsr352.massindexing.EntityManagerFactoryRetrievalIT` · file `integrationtest/mapper/orm-batch-jsr352/src/test/java/org/hibernate/search/integrationtest/batch/jsr352/massindexing/EntityManagerFactoryRetrievalIT.java`
- **A**: official=False aligned=False · chọn `integrationtest/mapper/orm-batch-jsr352/src/test/java/org/hibernate/search/integrationtest/batch/jsr352/util/PersistenceUnitTestUtil.java` · route=None · msg: `RM did not detect Move Method`
- **C**: official=True aligned=False · chọn `['integrationtest/mapper/orm-batch-jsr352/src/test/java/org/hibernate/search/integrationtest/batch/jsr352/massindexing/BatchIndexingJobIT.java', None]` · route=engine · msg: `RM detected Move Method`
  - lý do LLM: _The method belongs in BatchIndexingJobIT as it is a subclass of AbstractBatchIndexingIT and likely requires access to the persistence unit name._
- **Z**: official=True aligned=False · chọn `integrationtest/mapper/orm-batch-jsr352/src/test/java/org/hibernate/search/integrationtest/batch/jsr352/massindexing/MassIndexingJobWithCompositeIdIT.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=False aligned=False · chọn `integrationtest/mapper/orm-batch-jsr352/src/test/java/org/hibernate/search/integrationtest/batch/jsr352/util/PersistenceUnitTestUtil.java` · route=None · msg: `RM did not detect Move Method`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `hibernate-search::60720a3723b836213b0e663b71fcbdbb3ce58d36_79_98__325_344`

- Loại: **Move And Rename Method** · dự án `hibernate-search` · khác file
- RefactoringMiner: `public indexNullAs_noParsing() : void from class org.hibernate.search.integrationtest.mapper.pojo.mapping.definition.ValueBridgeBaseIT to public error_indexNullAs_noParsing() : void from class org.hibernate.search.integr`
- Developer: đích `org.hibernate.search.integrationtest.mapper.pojo.mapping.definition.FieldBaseIT` · file `integrationtest/mapper/pojo/src/test/java/org/hibernate/search/integrationtest/mapper/pojo/mapping/definition/FieldBaseIT.java`
- **A**: official=False aligned=False · chọn `integrationtest/mapper/pojo/src/test/java/org/hibernate/search/integrationtest/mapper/pojo/mapping/definition/ValueBridgeBaseIT.java` · route=None · msg: `target file equals source file`
- **C**: official=True aligned=False · chọn `['integrationtest/mapper/pojo/src/test/java/org/hibernate/search/integrationtest/mapper/pojo/mapping/definition/AbstractFieldContainerExtractorIT.java', None]` · route=engine · msg: `RM detected Move And Rename Method`
  - lý do LLM: _The method is a test related to indexing behavior, which aligns well with the responsibilities of the AbstractFieldContainerExtractorIT class._
- **Z**: official=False aligned=None · chọn `None` · route=None · msg: `no feasible candidate passed inner checks`
- **CFL**: official=False aligned=None · chọn `None` · route=None · msg: `invalid target path: package org.hibernate.search.integrationtest.mapper.pojo.mapping.definition;

im`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `javaparser::da6302311ef508f830434a997a9b61f24750c6a1_110_129__81_100`

- Loại: **Move Method** · dự án `javaparser` · khác file
- RefactoringMiner: `public topEnum() : void from class com.github.javaparser.ast.validator.Java1_2ValidatorTest to public topEnum() : void from class com.github.javaparser.ast.validator.Java5ValidatorTest`
- Developer: đích `com.github.javaparser.ast.validator.Java5ValidatorTest` · file `javaparser-testing/src/test/java/com/github/javaparser/ast/validator/Java5ValidatorTest.java`
- **A**: official=False aligned=False · chọn `javaparser-testing/src/test/java/com/github/javaparser/ast/validator/Java1_2ValidatorTest.java` · route=None · msg: `target file equals source file`
- **C**: official=True aligned=False · chọn `['javaparser-testing/src/test/java/com/github/javaparser/ast/validator/Java1_0ValidatorTest.java', None]` · route=engine · msg: `RM detected Move Method`
  - lý do LLM: _The method 'topEnum' is related to validation of Java language features, making it most suitable for the Java1_0ValidatorTest class which focuses on earlier Java versions._
- **Z**: official=True aligned=False · chọn `javaparser-testing/src/test/java/com/github/javaparser/ast/CompilationUnitTest.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=False aligned=False · chọn `javaparser-testing/src/test/java/com/github/javaparser/ast/validator/ValidationUtils.java` · route=None · msg: `target file does not exist`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `javaparser::da6302311ef508f830434a997a9b61f24750c6a1_131_147__102_118`

- Loại: **Move Method** · dự án `javaparser` · khác file
- RefactoringMiner: `public nestedEnum() : void from class com.github.javaparser.ast.validator.Java1_2ValidatorTest to public nestedEnum() : void from class com.github.javaparser.ast.validator.Java5ValidatorTest`
- Developer: đích `com.github.javaparser.ast.validator.Java5ValidatorTest` · file `javaparser-testing/src/test/java/com/github/javaparser/ast/validator/Java5ValidatorTest.java`
- **A**: official=False aligned=None · chọn `None` · route=None · msg: `moved/extracted method must be public static`
- **C**: official=True aligned=False · chọn `['javaparser-testing/src/test/java/com/github/javaparser/ast/validator/Java1_0ValidatorTest.java', None]` · route=engine · msg: `RM detected Move Method`
  - lý do LLM: _The method 'nestedEnum' is related to validation of Java constructs, making it most suitable for the Java1_0ValidatorTest class, which focuses on earlier Java versions._
- **Z**: official=True aligned=False · chọn `javaparser-testing/src/test/java/com/github/javaparser/ast/CompilationUnitTest.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=False aligned=None · chọn `None` · route=None · msg: `moved/extracted method must be public static`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `javaparser::fa213729c4da1fe0a4e06fbb5360c92a3b7c1267_70_79__644_653`

- Loại: **Move Method** · dự án `javaparser` · khác file
- RefactoringMiner: `public getParamPos(node Node) : int from class com.github.javaparser.symbolsolver.javaparsermodel.declarations.JavaParserSymbolDeclaration to private getParamPos(node Node) : int from class com.github.javaparser.symbolso`
- Developer: đích `com.github.javaparser.symbolsolver.javaparsermodel.TypeExtractor` · file `javaparser-symbol-solver-core/src/main/java/com/github/javaparser/symbolsolver/javaparsermodel/TypeExtractor.java`
- **A**: official=False aligned=False · chọn `javaparser-symbol-solver-core/src/main/java/com/github/javaparser/symbolsolver/JavaSymbolSolver.java` · route=None · msg: `[ERROR] /mnt/scratch/test/challenge/phan_tich_chuong/research_reasoning/restep_work/repos/.wt/javaparser/1/javaparser-symbol-solver-core/src/main/java/com/githu`
- **C**: official=True aligned=False · chọn `['javaparser-symbol-solver-core/src/main/java/com/github/javaparser/symbolsolver/javaparsermodel/declarations/AstResolutionUtils.java', None]` · route=engine · msg: `RM detected Move Method`
  - lý do LLM: _The method is a utility function related to AST resolution, making it most suitable for the AstResolutionUtils class._
- **Z**: official=True aligned=False · chọn `javaparser-symbol-solver-core/src/main/java/com/github/javaparser/symbolsolver/javaparsermodel/declarations/AstResolutionUtils.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=False aligned=False · chọn `javaparser-symbol-solver-core/src/main/java/com/github/javaparser/symbolsolver/JavaSymbolSolver.java` · route=None · msg: `[ERROR] /mnt/scratch/test/challenge/phan_tich_chuong/research_reasoning/restep_work/repos/.wt/javaparser/4/javaparser-symbol-solver-core/src/main/java/com/githu`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

## agree_fail

### `guava::b03067f2c78b2352cba8f5136c9aa0be667068a5_108_114__198_204`

- Loại: **Move Method** · dự án `guava` · khác file
- RefactoringMiner: `public addEdge_existingEdgeBetweenSameNodes() : void from class com.google.common.graph.AbstractUndirectedGraphTest to public addEdge_existingEdgeBetweenSameNodes() : void from class com.google.common.graph.ConfigurableS`
- Developer: đích `com.google.common.graph.ConfigurableSimpleUndirectedGraphTest` · file `android/guava-tests/test/com/google/common/graph/ConfigurableSimpleUndirectedGraphTest.java`
- **A**: official=False aligned=False · chọn `android/guava-tests/test/com/google/common/graph/AbstractGraphTest.java` · route=None · msg: `RM did not detect Move Method`
- **C**: official=False aligned=True · chọn `['android/guava-tests/test/com/google/common/graph/ConfigurableSimpleUndirectedGraphTest.java', None]` · route=fallback · msg: `RM did not detect Move Method`
  - lý do LLM: _The method is best suited for ConfigurableSimpleUndirectedGraphTest as it directly tests the behavior of undirected graphs, which this class is designed to handle._
- **Z**: official=True aligned=False · chọn `android/guava-tests/test/com/google/common/graph/ConfigurableSimpleDirectedGraphTest.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=False aligned=False · chọn `android/guava-tests/test/com/google/common/graph/AbstractGraphTest.java` · route=None · msg: `RM did not detect Move Method`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `guava::b03067f2c78b2352cba8f5136c9aa0be667068a5_116_127__206_217`

- Loại: **Move Method** · dự án `guava` · khác file
- RefactoringMiner: `public removeEdge_antiparallelEdges() : void from class com.google.common.graph.AbstractUndirectedGraphTest to public removeEdge_antiparallelEdges() : void from class com.google.common.graph.ConfigurableSimpleUndirectedG`
- Developer: đích `com.google.common.graph.ConfigurableSimpleUndirectedGraphTest` · file `android/guava-tests/test/com/google/common/graph/ConfigurableSimpleUndirectedGraphTest.java`
- **A**: official=False aligned=False · chọn `android/guava-tests/test/com/google/common/graph/AbstractGraphTest.java` · route=None · msg: `RM did not detect Move Method`
- **C**: official=False aligned=True · chọn `['android/guava-tests/test/com/google/common/graph/ConfigurableSimpleUndirectedGraphTest.java', None]` · route=fallback · msg: `RM did not detect Move Method`
  - lý do LLM: _The method is best suited for ConfigurableSimpleUndirectedGraphTest as it directly tests the behavior of undirected graphs, which this class is designed to handle._
- **Z**: official=True aligned=False · chọn `android/guava-tests/test/com/google/common/graph/ConfigurableSimpleDirectedGraphTest.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=False aligned=False · chọn `android/guava-tests/test/com/google/common/graph/AbstractGraphTest.java` · route=None · msg: `RM did not detect Move Method`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `guava::b03067f2c78b2352cba8f5136c9aa0be667068a5_127_142__217_233`

- Loại: **Move Method** · dự án `guava` · khác file
- RefactoringMiner: `public removeEdge_antiparallelEdges() : void from class com.google.common.graph.AbstractDirectedGraphTest to public removeEdge_antiparallelEdges() : void from class com.google.common.graph.ConfigurableSimpleDirectedGraph`
- Developer: đích `com.google.common.graph.ConfigurableSimpleDirectedGraphTest` · file `android/guava-tests/test/com/google/common/graph/ConfigurableSimpleDirectedGraphTest.java`
- **A**: official=False aligned=None · chọn `None` · route=None · msg: `invalid target path: To refactor the provided code by moving the `removeEdge_antiparallelEdges` metho`
- **C**: official=False aligned=True · chọn `['android/guava-tests/test/com/google/common/graph/ConfigurableSimpleDirectedGraphTest.java', None]` · route=fallback · msg: `RM did not detect Move Method`
  - lý do LLM: _The method is related to directed graph functionality, making it most suitable for the ConfigurableSimpleDirectedGraphTest classes that extend AbstractDirectedGraphTest._
- **Z**: official=True aligned=False · chọn `android/guava-tests/test/com/google/common/graph/ConfigurableSimpleUndirectedGraphTest.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=False aligned=False · chọn `android/guava-tests/test/com/google/common/graph/AbstractDirectedGraphTest.java` · route=None · msg: `target file equals source file`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `guava::b03067f2c78b2352cba8f5136c9aa0be667068a5_42_48__132_138`

- Loại: **Move Method** · dự án `guava` · khác file
- RefactoringMiner: `public successors_oneEdge() : void from class com.google.common.graph.AbstractDirectedGraphTest to public successors_oneEdge() : void from class com.google.common.graph.ConfigurableSimpleDirectedGraphTest`
- Developer: đích `com.google.common.graph.ConfigurableSimpleDirectedGraphTest` · file `android/guava-tests/test/com/google/common/graph/ConfigurableSimpleDirectedGraphTest.java`
- **A**: official=False aligned=False · chọn `android/guava-tests/test/com/google/common/graph/GraphTestUtils.java` · route=None · msg: `target file does not exist`
- **C**: official=False aligned=True · chọn `['android/guava-tests/test/com/google/common/graph/ConfigurableSimpleDirectedGraphTest.java', None]` · route=fallback · msg: `RM did not detect Move Method`
  - lý do LLM: _The method belongs in ConfigurableSimpleDirectedGraphTest as it directly tests the behavior of a directed graph implementation._
- **Z**: official=True aligned=False · chọn `android/guava-tests/test/com/google/common/graph/ConfigurableSimpleUndirectedGraphTest.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=False aligned=False · chọn `android/guava-tests/test/com/google/common/graph/AbstractGraphTest.java` · route=None · msg: `RM did not detect Move Method`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `guava::b03067f2c78b2352cba8f5136c9aa0be667068a5_52_57__142_147`

- Loại: **Move Method** · dự án `guava` · khác file
- RefactoringMiner: `public successors_oneEdge() : void from class com.google.common.graph.AbstractUndirectedGraphTest to public successors_oneEdge() : void from class com.google.common.graph.ConfigurableSimpleUndirectedGraphTest`
- Developer: đích `com.google.common.graph.ConfigurableSimpleUndirectedGraphTest` · file `android/guava-tests/test/com/google/common/graph/ConfigurableSimpleUndirectedGraphTest.java`
- **A**: official=False aligned=False · chọn `android/guava-tests/test/com/google/common/graph/AbstractGraphTest.java` · route=None · msg: `RM did not detect Move Method`
- **C**: official=False aligned=True · chọn `['android/guava-tests/test/com/google/common/graph/ConfigurableSimpleUndirectedGraphTest.java', None]` · route=fallback · msg: `RM did not detect Move Method`
  - lý do LLM: _The method belongs in ConfigurableSimpleUndirectedGraphTest as it directly tests the behavior of an undirected graph implementation._
- **Z**: official=True aligned=False · chọn `android/guava-tests/test/com/google/common/graph/ConfigurableSimpleDirectedGraphTest.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=False aligned=False · chọn `android/guava-tests/test/com/google/common/graph/AbstractGraphTest.java` · route=None · msg: `RM did not detect Move Method`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `guava::b03067f2c78b2352cba8f5136c9aa0be667068a5_59_65__149_155`

- Loại: **Move Method** · dự án `guava` · khác file
- RefactoringMiner: `public incidentEdges_oneEdge() : void from class com.google.common.graph.AbstractUndirectedGraphTest to public incidentEdges_oneEdge() : void from class com.google.common.graph.ConfigurableSimpleUndirectedGraphTest`
- Developer: đích `com.google.common.graph.ConfigurableSimpleUndirectedGraphTest` · file `android/guava-tests/test/com/google/common/graph/ConfigurableSimpleUndirectedGraphTest.java`
- **A**: official=False aligned=False · chọn `android/guava-tests/test/com/google/common/graph/GraphTestUtils.java` · route=None · msg: `target file does not exist`
- **C**: official=False aligned=True · chọn `['android/guava-tests/test/com/google/common/graph/ConfigurableSimpleUndirectedGraphTest.java', None]` · route=fallback · msg: `RM did not detect Move Method`
  - lý do LLM: _The method belongs in ConfigurableSimpleUndirectedGraphTest as it directly tests the incidentEdges functionality of an undirected graph implementation._
- **Z**: official=True aligned=False · chọn `android/guava-tests/test/com/google/common/graph/ConfigurableSimpleDirectedGraphTest.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=False aligned=False · chọn `android/guava-tests/test/com/google/common/graph/AbstractUndirectedGraphTest.java` · route=None · msg: `target file equals source file`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `guava::b03067f2c78b2352cba8f5136c9aa0be667068a5_80_84__170_174`

- Loại: **Move Method** · dự án `guava` · khác file
- RefactoringMiner: `public hasEdgeConnecting_backwards() : void from class com.google.common.graph.AbstractDirectedGraphTest to public hasEdgeConnecting_backwards() : void from class com.google.common.graph.ConfigurableSimpleDirectedGraphTe`
- Developer: đích `com.google.common.graph.ConfigurableSimpleDirectedGraphTest` · file `android/guava-tests/test/com/google/common/graph/ConfigurableSimpleDirectedGraphTest.java`
- **A**: official=False aligned=False · chọn `android/guava-tests/test/com/google/common/graph/AbstractDirectedGraphTest.java` · route=None · msg: `target file equals source file`
- **C**: official=False aligned=True · chọn `['android/guava-tests/test/com/google/common/graph/ConfigurableSimpleDirectedGraphTest.java', None]` · route=fallback · msg: `RM did not detect Move Method`
  - lý do LLM: _The method most naturally belongs in ConfigurableSimpleDirectedGraphTest as it is a direct subclass of AbstractDirectedGraphTest and pertains to directed graph functionality._
- **Z**: official=True aligned=False · chọn `android/guava-tests/test/com/google/common/graph/ConfigurableSimpleUndirectedGraphTest.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=False aligned=False · chọn `android/guava-tests/test/com/google/common/graph/DirectedGraphEdgeTests.java` · route=None · msg: `target file does not exist`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `pmd::d5b3478c8a5d06ab221c2a8d31d976a508beb0a8_166_168__61_63`

- Loại: **Move Method** · dự án `pmd` · khác file
- RefactoringMiner: `public getVersionWithParserThatThrowsSemanticError() : LanguageVersion from class net.sourceforge.pmd.processor.PmdRunnableTest to public getVersionWithParserThatThrowsSemanticError() : LanguageVersion from class net.sou`
- Developer: đích `net.sourceforge.pmd.lang.DummyLanguageModule` · file `pmd-core/src/test/java/net/sourceforge/pmd/lang/DummyLanguageModule.java`
- **A**: official=False aligned=True · chọn `pmd-core/src/test/java/net/sourceforge/pmd/lang/DummyLanguageModule.java` · route=None · msg: `[ERROR] /mnt/scratch/test/challenge/phan_tich_chuong/research_reasoning/restep_work/repos/.wt/pmd/3/pmd-core/src/test/java/net/sourceforge/pmd/lang/DummyLanguag`
- **C**: official=False aligned=True · chọn `['pmd-core/src/test/java/net/sourceforge/pmd/lang/DummyLanguageModule.java', None]` · route=engine · msg: `[INFO] PMD language module testing utilities .............. FAILURE [ 49.088 s]
[INFO] BUILD FAILURE
[log: build_logs/pmd/9f02aabf6c877483.log]`
  - lý do LLM: _The method logically belongs in DummyLanguageModule as it directly interacts with its instance to retrieve a LanguageVersion._
- **Z**: official=False aligned=True · chọn `pmd-core/src/test/java/net/sourceforge/pmd/lang/DummyLanguageModule.java` · route=None · msg: `[INFO] PMD language module testing utilities .............. FAILURE [ 49.088 s]
[INFO] BUILD FAILURE
[log: build_logs/pmd/9f02aabf6c877483.log]`
- **CFL**: official=False aligned=True · chọn `pmd-core/src/test/java/net/sourceforge/pmd/lang/DummyLanguageModule.java` · route=None · msg: `[ERROR] /mnt/scratch/test/challenge/phan_tich_chuong/research_reasoning/restep_work/repos/.wt/pmd/3/pmd-core/src/test/java/net/sourceforge/pmd/lang/DummyLanguag`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `pmd::e2866bebf86e86892860dd0e3a01492797fd8ea6_51_67__51_67`

- Loại: **Move Method** · dự án `pmd` · khác file
- RefactoringMiner: `package testViolationCounterOnMulti() : void from class net.sourceforge.pmd.processor.GlobalListenerTest to package testViolationCounterOnMulti() : void from class net.sourceforge.pmd.reporting.GlobalAnalysisListenerTest`
- Developer: đích `net.sourceforge.pmd.reporting.GlobalAnalysisListenerTest` · file `pmd-core/src/test/java/net/sourceforge/pmd/reporting/GlobalAnalysisListenerTest.java`
- **A**: official=False aligned=False · chọn `pmd-core/src/test/java/net/sourceforge/pmd/PmdCoreTestUtils.java` · route=None · msg: `[ERROR] /mnt/scratch/test/challenge/phan_tich_chuong/research_reasoning/restep_work/repos/.wt/pmd/0/pmd-core/src/test/java/net/sourceforge/pmd/PmdCoreTestUtils.`
- **C**: official=False aligned=True · chọn `pmd-core/src/test/java/net/sourceforge/pmd/reporting/GlobalAnalysisListenerTest.java` · route=fallback · msg: `[ERROR] /mnt/scratch/test/challenge/phan_tich_chuong/research_reasoning/restep_work/repos/.wt/pmd/3/pmd-core/src/test/java/net/sourceforge/pmd/processor/GlobalL`
- **Z**: official=False aligned=None · chọn `None` · route=None · msg: `no feasible candidate passed inner checks`
- **CFL**: official=False aligned=False · chọn `pmd-core/src/test/java/net/sourceforge/pmd/PmdCoreTestUtils.java` · route=None · msg: `[ERROR] /mnt/scratch/test/challenge/phan_tich_chuong/research_reasoning/restep_work/repos/.wt/pmd/0/pmd-core/src/test/java/net/sourceforge/pmd/PmdCoreTestUtils.`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `pmd::e2866bebf86e86892860dd0e3a01492797fd8ea6_69_82__69_82`

- Loại: **Move Method** · dự án `pmd` · khác file
- RefactoringMiner: `package testAnalysisCache() : void from class net.sourceforge.pmd.processor.GlobalListenerTest to package testAnalysisCache() : void from class net.sourceforge.pmd.reporting.GlobalAnalysisListenerTest`
- Developer: đích `net.sourceforge.pmd.reporting.GlobalAnalysisListenerTest` · file `pmd-core/src/test/java/net/sourceforge/pmd/reporting/GlobalAnalysisListenerTest.java`
- **A**: official=False aligned=False · chọn `pmd-core/src/test/java/net/sourceforge/pmd/PmdCoreTestUtils.java` · route=None · msg: `RM did not detect Move Method`
- **C**: official=False aligned=True · chọn `pmd-core/src/test/java/net/sourceforge/pmd/reporting/GlobalAnalysisListenerTest.java` · route=fallback · msg: `[ERROR] /mnt/scratch/test/challenge/phan_tich_chuong/research_reasoning/restep_work/repos/.wt/pmd/0/pmd-core/src/test/java/net/sourceforge/pmd/processor/GlobalL`
- **Z**: official=False aligned=None · chọn `None` · route=None · msg: `no feasible candidate passed inner checks`
- **CFL**: official=False aligned=False · chọn `pmd-core/src/test/java/net/sourceforge/pmd/PmdCoreTestUtils.java` · route=None · msg: `RM did not detect Move Method`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

## C_win

### `commons-io::d6e836d453c75d3ff5de3860fb863ed7277ddd52_46_51__51_56`

- Loại: **Move Method** · dự án `commons-io` · khác file
- RefactoringMiner: `private assertUncheckedIOException(expected IOException, e UncheckedIOException) : void from class org.apache.commons.io.UncheckIOTest to private assertUncheckedIOException(expected IOException, e UncheckedIOException) :`
- Developer: đích `org.apache.commons.io.function.UncheckTest` · file `src/test/java/org/apache/commons/io/function/UncheckTest.java`
- **A**: official=False aligned=False · chọn `src/test/java/org/apache/commons/io/ExceptionAssertions.java` · route=None · msg: `target file does not exist`
- **C**: official=True aligned=False · chọn `['src/test/java/org/apache/commons/io/ByteOrderMarkTest.java', None]` · route=engine · msg: `RM detected Move Method`
  - lý do LLM: _The method assertUncheckedIOException is most relevant to testing IO exceptions, making it a natural fit for ByteOrderMarkTest, which likely deals with IO operations._
- **Z**: official=True aligned=False · chọn `src/test/java/org/apache/commons/io/ByteOrderMarkTest.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=False aligned=False · chọn `src/test/java/org/apache/commons/io/UncheckedIOExceptionsTest.java` · route=None · msg: `[ERROR] Tests run: 16, Failures: 2, Errors: 0, Skipped: 0, Time elapsed: 0.176 s <<< FAILURE! - in org.apache.commons.io.filefilter.SymbolicLinkFileFilterTest
[`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `commons-io::d6e836d453c75d3ff5de3860fb863ed7277ddd52_53_55__67_69`

- Loại: **Move Method** · dự án `commons-io` · khác file
- RefactoringMiner: `private newInputStream() : ByteArrayInputStream from class org.apache.commons.io.UncheckIOTest to private newInputStream() : ByteArrayInputStream from class org.apache.commons.io.function.UncheckTest`
- Developer: đích `org.apache.commons.io.function.UncheckTest` · file `src/test/java/org/apache/commons/io/function/UncheckTest.java`
- **A**: official=False aligned=False · chọn `src/test/java/org/apache/commons/io/IOUtilsTest.java` · route=None · msg: `RM did not detect Move Method`
- **C**: official=True aligned=False · chọn `['src/test/java/org/apache/commons/io/ByteOrderMarkTest.java', None]` · route=engine · msg: `RM detected Move Method`
  - lý do LLM: _The method most naturally belongs in ByteOrderMarkTest as it likely deals with byte streams related to byte order marks._
- **Z**: official=True aligned=False · chọn `src/test/java/org/apache/commons/io/ByteOrderMarkTest.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=False aligned=False · chọn `src/main/java/org/apache/commons/io/IOUtils.java` · route=None · msg: `RM did not detect Move Method`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `guava::07eed063f9dd2b6b6b121f76d9656f8e61fb61c7_2066_2069__72_75`

- Loại: **Move Method** · dự án `guava` · khác file
- RefactoringMiner: `public waitForCall() : void from class com.google.common.util.concurrent.FuturesTest.SingleCallListener to public waitForCall() : void from class com.google.common.util.concurrent.JdkFutureAdaptersTest.SingleCallListener`
- Developer: đích `com.google.common.util.concurrent.JdkFutureAdaptersTest.SingleCallListener` · file `android/guava-tests/test/com/google/common/util/concurrent/JdkFutureAdaptersTest.java`
- **A**: official=False aligned=False · chọn `android/guava-tests/test/com/google/common/util/concurrent/FutureUtils.java` · route=None · msg: `target file does not exist`
- **C**: official=True aligned=False · chọn `['guava-gwt/src-super/java/util/super/java/util/concurrent/CountDownLatch.java', None]` · route=engine · msg: `RM detected Move Method`
  - lý do LLM: _The method 'waitForCall' is closely related to the functionality of CountDownLatch, making it most suitable to reside there._
- **Z**: official=True aligned=False · chọn `guava-gwt/src-super/java/util/super/java/util/concurrent/CountDownLatch.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=False aligned=False · chọn `android/guava/src/com/google/common/util/concurrent/Futures.java` · route=None · msg: `RM did not detect Move Method`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `guava::12af215974de4b1db65e226270f7bd82be58d3ac_126_134__118_126`

- Loại: **Move Method** · dự án `guava` · khác file
- RefactoringMiner: `public testPrivateMethod() : void from class com.google.common.reflect.ElementTest to public testPrivateMethod() : void from class com.google.common.reflect.InvokableTest`
- Developer: đích `com.google.common.reflect.InvokableTest` · file `android/guava-tests/test/com/google/common/reflect/InvokableTest.java`
- **A**: official=False aligned=False · chọn `android/guava-tests/test/com/google/common/reflect/ElementTest.java` · route=None · msg: `target file equals source file`
- **C**: official=True aligned=True · chọn `['android/guava-tests/test/com/google/common/reflect/InvokableTest.java', None]` · route=engine · msg: `RM detected Move Method`
  - lý do LLM: _The method tests properties of an element, which aligns well with the focus of InvokableTest on method invocations and their characteristics._
- **Z**: official=True aligned=False · chọn `android/guava-tests/test/com/google/common/reflect/AbstractInvocationHandlerTest.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=False aligned=False · chọn `android/guava-tests/test/com/google/common/reflect/AbstractInvocationHandlerTest.java` · route=None · msg: `RM did not detect Move Method`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `guava::12af215974de4b1db65e226270f7bd82be58d3ac_136_145__128_137`

- Loại: **Move Method** · dự án `guava` · khác file
- RefactoringMiner: `public testProtectedMethod() : void from class com.google.common.reflect.ElementTest to public testProtectedMethod() : void from class com.google.common.reflect.InvokableTest`
- Developer: đích `com.google.common.reflect.InvokableTest` · file `android/guava-tests/test/com/google/common/reflect/InvokableTest.java`
- **A**: official=False aligned=False · chọn `android/guava-tests/test/com/google/common/reflect/ElementTest.java` · route=None · msg: `target file equals source file`
- **C**: official=True aligned=True · chọn `['android/guava-tests/test/com/google/common/reflect/InvokableTest.java', None]` · route=engine · msg: `RM detected Move Method`
  - lý do LLM: _The method tests properties of an element related to method visibility and annotations, which aligns well with the focus of InvokableTest on method invocations and their characteristics._
- **Z**: official=True aligned=False · chọn `android/guava-tests/test/com/google/common/reflect/AbstractInvocationHandlerTest.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=False aligned=False · chọn `android/guava-tests/test/com/google/common/reflect/ElementTest.java` · route=None · msg: `target file equals source file`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `guava::12af215974de4b1db65e226270f7bd82be58d3ac_147_154__139_146`

- Loại: **Move Method** · dự án `guava` · khác file
- RefactoringMiner: `public testFinalMethod() : void from class com.google.common.reflect.ElementTest to public testFinalMethod() : void from class com.google.common.reflect.InvokableTest`
- Developer: đích `com.google.common.reflect.InvokableTest` · file `android/guava-tests/test/com/google/common/reflect/InvokableTest.java`
- **A**: official=False aligned=False · chọn `android/guava-tests/test/com/google/common/reflect/ElementTest.java` · route=None · msg: `target file equals source file`
- **C**: official=True aligned=True · chọn `['android/guava-tests/test/com/google/common/reflect/InvokableTest.java', None]` · route=engine · msg: `RM detected Move Method`
  - lý do LLM: _The method tests properties of a method, which aligns well with the focus of InvokableTest on method invocation characteristics._
- **Z**: official=True aligned=False · chọn `android/guava-tests/test/com/google/common/reflect/AbstractInvocationHandlerTest.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=False aligned=True · chọn `android/guava-tests/test/com/google/common/reflect/InvokableTest.java` · route=None · msg: `RM did not detect Move Method`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `guava::12af215974de4b1db65e226270f7bd82be58d3ac_162_165__154_157`

- Loại: **Move Method** · dự án `guava` · khác file
- RefactoringMiner: `public testSynchronizedMethod() : void from class com.google.common.reflect.ElementTest to public testSynchronizedMethod() : void from class com.google.common.reflect.InvokableTest`
- Developer: đích `com.google.common.reflect.InvokableTest` · file `android/guava-tests/test/com/google/common/reflect/InvokableTest.java`
- **A**: official=False aligned=False · chọn `android/guava-tests/test/com/google/common/reflect/ElementTest.java` · route=None · msg: `target file equals source file`
- **C**: official=True aligned=True · chọn `['android/guava-tests/test/com/google/common/reflect/InvokableTest.java', None]` · route=engine · msg: `RM detected Move Method`
  - lý do LLM: _The method testSynchronizedMethod is most relevant to InvokableTest as it likely deals with method characteristics, including synchronization._
- **Z**: official=True aligned=False · chọn `android/guava-tests/test/com/google/common/reflect/AbstractInvocationHandlerTest.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=False aligned=False · chọn `android/guava-tests/test/com/google/common/reflect/ElementTest.java` · route=None · msg: `target file equals source file`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `hibernate-search::2b1681e3aa7954b7bc13ca4a75761f30d915b03a_60_66__72_78`

- Loại: **Move Method** · dự án `hibernate-search` · khác file
- RefactoringMiner: `public mappingContainsExpectedEntities() : void from class org.hibernate.search.documentation.mapper.pojo.standalone.entrypoints.StandalonePojoConfigurerIT to public mappingContainsExpectedEntities() : void from class or`
- Developer: đích `org.hibernate.search.documentation.mapper.pojo.standalone.entrypoints.StandalonePojoEntryPointsIT` · file `documentation/src/test/java/org/hibernate/search/documentation/mapper/pojo/standalone/entrypoints/StandalonePojoEntryPointsIT.java`
- **A**: official=False aligned=False · chọn `documentation/src/test/java/org/hibernate/search/documentation/testsupport/TestConfiguration.java` · route=None · msg: `RM did not detect Move Method`
- **C**: official=True aligned=False · chọn `['documentation/src/test/java/org/hibernate/search/documentation/mapper/pojo/standalone/entrypoints/Associate.java', None]` · route=engine · msg: `RM detected Move Method`
  - lý do LLM: _The method tests the expected entities which are directly related to the classes Associate, Book, and Manager, making them the most suitable candidates._
- **Z**: official=True aligned=False · chọn `documentation/src/test/java/org/hibernate/search/documentation/mapper/pojo/standalone/entrypoints/Associate.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=False aligned=False · chọn `documentation/src/test/java/org/hibernate/search/documentation/testsupport/TestConfiguration.java` · route=None · msg: `RM did not detect Move Method`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `hibernate-search::314cff098d6147b783fa091ce3ebcc54a87522aa_92_94__90_92`

- Loại: **Move Method** · dự án `hibernate-search` · khác file
- RefactoringMiner: `protected getPersistenceUnitName() : String from class org.hibernate.search.integrationtest.batch.jsr352.massindexing.AbstractBatchIndexingIT to protected getPersistenceUnitName() : String from class org.hibernate.search`
- Developer: đích `org.hibernate.search.integrationtest.batch.jsr352.massindexing.EntityManagerFactoryRetrievalIT` · file `integrationtest/mapper/orm-batch-jsr352/src/test/java/org/hibernate/search/integrationtest/batch/jsr352/massindexing/EntityManagerFactoryRetrievalIT.java`
- **A**: official=False aligned=False · chọn `integrationtest/mapper/orm-batch-jsr352/src/test/java/org/hibernate/search/integrationtest/batch/jsr352/util/PersistenceUnitTestUtil.java` · route=None · msg: `RM did not detect Move Method`
- **C**: official=True aligned=False · chọn `['integrationtest/mapper/orm-batch-jsr352/src/test/java/org/hibernate/search/integrationtest/batch/jsr352/massindexing/BatchIndexingJobIT.java', None]` · route=engine · msg: `RM detected Move Method`
  - lý do LLM: _The method belongs in BatchIndexingJobIT as it is a subclass of AbstractBatchIndexingIT and likely requires access to the persistence unit name._
- **Z**: official=True aligned=False · chọn `integrationtest/mapper/orm-batch-jsr352/src/test/java/org/hibernate/search/integrationtest/batch/jsr352/massindexing/MassIndexingJobWithCompositeIdIT.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=False aligned=False · chọn `integrationtest/mapper/orm-batch-jsr352/src/test/java/org/hibernate/search/integrationtest/batch/jsr352/util/PersistenceUnitTestUtil.java` · route=None · msg: `RM did not detect Move Method`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `javaparser::da6302311ef508f830434a997a9b61f24750c6a1_131_147__102_118`

- Loại: **Move Method** · dự án `javaparser` · khác file
- RefactoringMiner: `public nestedEnum() : void from class com.github.javaparser.ast.validator.Java1_2ValidatorTest to public nestedEnum() : void from class com.github.javaparser.ast.validator.Java5ValidatorTest`
- Developer: đích `com.github.javaparser.ast.validator.Java5ValidatorTest` · file `javaparser-testing/src/test/java/com/github/javaparser/ast/validator/Java5ValidatorTest.java`
- **A**: official=False aligned=None · chọn `None` · route=None · msg: `moved/extracted method must be public static`
- **C**: official=True aligned=False · chọn `['javaparser-testing/src/test/java/com/github/javaparser/ast/validator/Java1_0ValidatorTest.java', None]` · route=engine · msg: `RM detected Move Method`
  - lý do LLM: _The method 'nestedEnum' is related to validation of Java constructs, making it most suitable for the Java1_0ValidatorTest class, which focuses on earlier Java versions._
- **Z**: official=True aligned=False · chọn `javaparser-testing/src/test/java/com/github/javaparser/ast/CompilationUnitTest.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=False aligned=None · chọn `None` · route=None · msg: `moved/extracted method must be public static`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

## C_loss

### `commons-io::d18e81487493ae6eedd03dbe27ff699f7f410523_67_69__53_60`

- Loại: **Move Method** · dự án `commons-io` · khác file
- RefactoringMiner: `private getRequiredCharsetNames() : Set<String> from class org.apache.commons.io.input.CharSequenceInputStreamTest to public getRequiredCharsetNames() : Set<String> from class org.apache.commons.io.CharsetsTest`
- Developer: đích `org.apache.commons.io.CharsetsTest` · file `src/test/java/org/apache/commons/io/CharsetsTest.java`
- **A**: official=True aligned=True · chọn `src/test/java/org/apache/commons/io/CharsetsTest.java` · route=None · msg: `RM detected Move Method`
- **C**: official=False aligned=False · chọn `['src/test/java/org/apache/commons/io/input/AbstractInputStreamTest.java', None]` · route=engine · msg: `[ERROR] /mnt/scratch/test/challenge/phan_tich_chuong/research_reasoning/restep_work/repos/.wt/commons-io/7/src/test/java/org/apache/commons/io/input/CharSequenc`
  - lý do LLM: _The method is related to character sets, making it more appropriate for the CharsetsTest class which focuses on charset functionalities._
- **Z**: official=True aligned=True · chọn `src/test/java/org/apache/commons/io/CharsetsTest.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=True aligned=True · chọn `src/test/java/org/apache/commons/io/CharsetsTest.java` · route=None · msg: `RM detected Move Method`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `commons-io::e3cac4756acac4a961955f0312ad545ccd569e63_150_202__255_307`

- Loại: **Move Method** · dự án `commons-io` · khác file
- RefactoringMiner: `public testSetReadOnlyFile() : void from class org.apache.commons.io.file.PathUtilsDeleteFileTest to public testSetReadOnlyFile() : void from class org.apache.commons.io.file.PathUtilsTest`
- Developer: đích `org.apache.commons.io.file.PathUtilsTest` · file `src/test/java/org/apache/commons/io/file/PathUtilsTest.java`
- **A**: official=True aligned=True · chọn `src/test/java/org/apache/commons/io/file/PathUtilsTest.java` · route=None · msg: `RM detected Move Method`
- **C**: official=False aligned=True · chọn `['src/test/java/org/apache/commons/io/file/PathUtilsTest.java', None]` · route=engine · msg: `io ---
[INFO] argLine set to -javaagent:/home/benchmark/.m2/repository/org/jacoco/org.jacoco.agent/0.8.7/org.jacoco.agent-0.8.7-runtime.jar=destfile=/mnt/scratc`
  - lý do LLM: _The method is a test case specifically for the functionality of PathUtils, making PathUtilsTest the most appropriate location._
- **Z**: official=False aligned=False · chọn `src/main/java/org/apache/commons/io/file/PathUtils.java` · route=None · msg: `[ERROR] /mnt/scratch/test/challenge/phan_tich_chuong/research_reasoning/restep_work/repos/.wt/commons-io/7/src/main/java/org/apache/commons/io/file/PathUtils.ja`
- **CFL**: official=True aligned=True · chọn `src/test/java/org/apache/commons/io/file/PathUtilsTest.java` · route=None · msg: `RM detected Move Method`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `guava::186f982cb2104de37ead32971ba717f9730157f5_53_70__424_441`

- Loại: **Move Method** · dự án `guava` · khác file
- RefactoringMiner: `public testToStringHelperWithArrays() : void from class com.google.common.base.MoreObjectsTest to public testToStringHelperWithArrays() : void from class com.google.common.base.ToStringHelperTest`
- Developer: đích `com.google.common.base.ToStringHelperTest` · file `android/guava-tests/test/com/google/common/base/ToStringHelperTest.java`
- **A**: official=True aligned=True · chọn `android/guava-tests/test/com/google/common/base/ToStringHelperTest.java` · route=None · msg: `RM detected Move Method`
- **C**: official=False aligned=False · chọn `['android/guava-tests/test/com/google/common/base/AbstractIteratorTest.java', None]` · route=engine · msg: `[INFO] Guava: Google Core Libraries for Java .............. FAILURE [03:51 min]
[INFO] BUILD FAILURE
[log: build_logs/guava/e8fc1789758d680c.log]`
  - lý do LLM: _The method tests the functionality of MoreObjects, which is more closely related to the general utility functions tested in AbstractIteratorTest._
- **Z**: official=False aligned=False · chọn `android/guava-tests/test/com/google/common/base/AbstractIteratorTest.java` · route=None · msg: `[INFO] Guava: Google Core Libraries for Java .............. FAILURE [03:51 min]
[INFO] BUILD FAILURE
[log: build_logs/guava/e8fc1789758d680c.log]`
- **CFL**: official=True aligned=True · chọn `android/guava-tests/test/com/google/common/base/ToStringHelperTest.java` · route=None · msg: `RM detected Move Method`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `guava::a0dba15e5e700e12f474cd5fad12f728c8d1107f_705_715__530_540`

- Loại: **Move Method** · dự án `guava` · cùng file
- RefactoringMiner: `public testCopyOfSortedNatural() : void from class com.google.common.collect.ImmutableSortedMapTest.CreationTests to public testCopyOfSortedNatural() : void from class com.google.common.collect.ImmutableSortedMapTest`
- Developer: đích `com.google.common.collect.ImmutableSortedMapTest` · file `android/guava-tests/test/com/google/common/collect/ImmutableSortedMapTest.java`
- **A**: official=True aligned=False · chọn `android/guava-tests/test/com/google/common/collect/ImmutableMapTest.java` · route=None · msg: `RM detected Move Method`
- **C**: official=False aligned=False · chọn `['guava-tests/test/com/google/common/collect/ImmutableSortedMapTest.java', None]` · route=engine · msg: `[ERROR] /mnt/scratch/test/challenge/phan_tich_chuong/research_reasoning/restep_work/repos/.wt/guava/3/guava-tests/test/com/google/common/collect/ImmutableSorted`
  - lý do LLM: _The method testCopyOfSortedNatural is a test specifically for the ImmutableSortedMap class, making ImmutableSortedMapTest the most appropriate location for it._
- **Z**: official=True aligned=False · chọn `guava-gwt/src-super/com/google/common/collect/super/com/google/common/collect/ImmutableSortedMap.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=True aligned=False · chọn `android/guava-tests/test/com/google/common/collect/ImmutableMapTest.java` · route=None · msg: `RM detected Move Method`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `guava::a0dba15e5e700e12f474cd5fad12f728c8d1107f_789_801__614_626`

- Loại: **Move Method** · dự án `guava` · cùng file
- RefactoringMiner: `public testBuilderComparator() : void from class com.google.common.collect.ImmutableSortedMapTest.CreationTests to public testBuilderComparator() : void from class com.google.common.collect.ImmutableSortedMapTest`
- Developer: đích `com.google.common.collect.ImmutableSortedMapTest` · file `android/guava-tests/test/com/google/common/collect/ImmutableSortedMapTest.java`
- **A**: official=True aligned=False · chọn `android/guava-tests/test/com/google/common/collect/ImmutableMapTest.java` · route=None · msg: `RM detected Move Method`
- **C**: official=False aligned=False · chọn `['guava-tests/test/com/google/common/collect/ImmutableSortedMapTest.java', None]` · route=engine · msg: `[ERROR] /mnt/scratch/test/challenge/phan_tich_chuong/research_reasoning/restep_work/repos/.wt/guava/1/guava-tests/test/com/google/common/collect/ImmutableSorted`
  - lý do LLM: _The method testBuilderComparator is a test case specifically for the ImmutableSortedMap class, making ImmutableSortedMapTest the most appropriate location for it._
- **Z**: official=False aligned=False · chọn `guava-tests/test/com/google/common/collect/ImmutableSortedMapTest.java` · route=None · msg: `[ERROR] /mnt/scratch/test/challenge/phan_tich_chuong/research_reasoning/restep_work/repos/.wt/guava/1/guava-tests/test/com/google/common/collect/ImmutableSorted`
- **CFL**: official=True aligned=False · chọn `android/guava-tests/test/com/google/common/collect/ImmutableMapTest.java` · route=None · msg: `RM detected Move Method`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `guava::b03067f2c78b2352cba8f5136c9aa0be667068a5_106_112__196_202`

- Loại: **Move Method** · dự án `guava` · khác file
- RefactoringMiner: `public putEdge_existingEdgeBetweenSameNodes() : void from class com.google.common.graph.AbstractDirectedGraphTest to public putEdge_existingEdgeBetweenSameNodes() : void from class com.google.common.graph.ConfigurableSim`
- Developer: đích `com.google.common.graph.ConfigurableSimpleDirectedGraphTest` · file `android/guava-tests/test/com/google/common/graph/ConfigurableSimpleDirectedGraphTest.java`
- **A**: official=True aligned=False · chọn `android/guava-tests/test/com/google/common/graph/GraphMutationTest.java` · route=None · msg: `RM detected Move Method`
- **C**: official=False aligned=True · chọn `['android/guava-tests/test/com/google/common/graph/ConfigurableSimpleDirectedGraphTest.java', None]` · route=fallback · msg: `RM did not detect Move Method`
  - lý do LLM: _The method is best suited for ConfigurableSimpleDirectedGraphTest as it directly tests the behavior of directed graphs, which is the focus of that class._
- **Z**: official=True aligned=False · chọn `android/guava-tests/test/com/google/common/graph/ConfigurableSimpleUndirectedGraphTest.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=True aligned=False · chọn `android/guava-tests/test/com/google/common/graph/GraphMutationTest.java` · route=None · msg: `RM detected Move Method`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `guava::b03067f2c78b2352cba8f5136c9aa0be667068a5_144_156__235_247`

- Loại: **Move Method** · dự án `guava` · khác file
- RefactoringMiner: `public removeEdge_orderMismatch() : void from class com.google.common.graph.AbstractDirectedGraphTest to public removeEdge_orderMismatch() : void from class com.google.common.graph.ConfigurableSimpleDirectedGraphTest`
- Developer: đích `com.google.common.graph.ConfigurableSimpleDirectedGraphTest` · file `android/guava-tests/test/com/google/common/graph/ConfigurableSimpleDirectedGraphTest.java`
- **A**: official=True aligned=False · chọn `android/guava-tests/test/com/google/common/graph/GraphMutationTest.java` · route=None · msg: `RM detected Move Method`
- **C**: official=False aligned=True · chọn `['android/guava-tests/test/com/google/common/graph/ConfigurableSimpleDirectedGraphTest.java', None]` · route=fallback · msg: `RM did not detect Move Method`
  - lý do LLM: _The method is best suited for ConfigurableSimpleDirectedGraphTest as it directly tests edge removal functionality in a mutable graph context._
- **Z**: official=True aligned=False · chọn `android/guava-tests/test/com/google/common/graph/ConfigurableSimpleUndirectedGraphTest.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=True aligned=False · chọn `android/guava-tests/test/com/google/common/graph/GraphMutationTest.java` · route=None · msg: `RM detected Move Method`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `guava::b03067f2c78b2352cba8f5136c9aa0be667068a5_95_104__185_194`

- Loại: **Move Method** · dự án `guava` · khác file
- RefactoringMiner: `public putEdge_existingNodes() : void from class com.google.common.graph.AbstractDirectedGraphTest to public putEdge_existingNodes() : void from class com.google.common.graph.ConfigurableSimpleDirectedGraphTest`
- Developer: đích `com.google.common.graph.ConfigurableSimpleDirectedGraphTest` · file `android/guava-tests/test/com/google/common/graph/ConfigurableSimpleDirectedGraphTest.java`
- **A**: official=True aligned=False · chọn `android/guava-tests/test/com/google/common/graph/GraphMutationTest.java` · route=None · msg: `RM detected Move Method`
- **C**: official=False aligned=True · chọn `['android/guava-tests/test/com/google/common/graph/ConfigurableSimpleDirectedGraphTest.java', None]` · route=fallback · msg: `RM did not detect Move Method`
  - lý do LLM: _The method is best suited for ConfigurableSimpleDirectedGraphTest as it directly tests the behavior of directed graphs, which is the focus of that class._
- **Z**: official=True aligned=False · chọn `android/guava-tests/test/com/google/common/graph/ConfigurableSimpleUndirectedGraphTest.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=True aligned=False · chọn `android/guava-tests/test/com/google/common/graph/GraphMutationTest.java` · route=None · msg: `RM detected Move Method`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `javaparser::ca3ca0cbd889d07977095289d24591f282157bd8_185_214_208_222_185_202`

- Loại: **Extract Method** · dự án `javaparser` · cùng file
- RefactoringMiner: `private considerIndentation(nodeText NodeText, nodeTextIndex int, numberOfCharactersToPreserve int) : int extracted from private considerEnforcingIndentation(nodeText NodeText, nodeTextIndex int) : int in class com.githu`
- Developer: đích `considerIndentation` · file `javaparser-core/src/main/java/com/github/javaparser/printer/lexicalpreservation/Difference.java`
- **A**: official=True aligned=False · chọn `None` · route=None · msg: `RM detected Extract Method`
- **C**: official=False aligned=False · chọn `None` · route=no_engine · msg: `[0.008s][warning][os,thread] Failed to start thread "GC Thread#0" - pthread_create failed (EAGAIN) for attributes: stacksize: 1024k, guardsize: 4k, detached.
#
`
- **Z**: official=None aligned=None · chọn `None` · route=None · msg: ``
- **CFL**: official=False aligned=False · chọn `None` · route=None · msg: `[0.008s][warning][os,thread] Failed to start thread "GC Thread#0" - pthread_create failed (EAGAIN) for attributes: stacksize: 1024k, guardsize: 4k, detached.
#
`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

## A_fail_move

### `checkstyle::1ca666934fbff924f51dc5e59e47f7da40b91014_250_258__653_662`

- Loại: **Move Method** · dự án `checkstyle` · khác file
- RefactoringMiner: `private extractQualifiedName(ast DetailAST) : String from class com.puppycrawl.tools.checkstyle.checks.design.FinalClassCheck to public extractQualifiedName(ast DetailAST) : String from class com.puppycrawl.tools.checkst`
- Developer: đích `com.puppycrawl.tools.checkstyle.utils.CheckUtil` · file `src/main/java/com/puppycrawl/tools/checkstyle/utils/CheckUtil.java`
- **A**: official=False aligned=False · chọn `src/main/java/com/puppycrawl/tools/checkstyle/utils/TokenUtil.java` · route=None · msg: `[ERROR] Tests run: 4, Failures: 1, Errors: 0, Skipped: 0, Time elapsed: 0.684 s <<< FAILURE! - in com.puppycrawl.tools.checkstyle.internal.CommitValidationTest
`
- **C**: official=False aligned=False · chọn `['src/main/java/com/puppycrawl/tools/checkstyle/api/FullIdent.java', None]` · route=engine · msg: `[ERROR] Tests run: 4, Failures: 1, Errors: 0, Skipped: 0, Time elapsed: 0.293 s <<< FAILURE! - in com.puppycrawl.tools.checkstyle.internal.CommitValidationTest
`
  - lý do LLM: _The method extractQualifiedName logically belongs in FullIdent as it directly utilizes its functionality to create a full identifier from an AST._
- **Z**: official=False aligned=False · chọn `src/main/java/com/puppycrawl/tools/checkstyle/api/DetailAST.java` · route=None · msg: `[ERROR] /mnt/scratch/test/challenge/phan_tich_chuong/research_reasoning/restep_work/repos/.wt/checkstyle/20/src/main/java/com/puppycrawl/tools/checkstyle/checks`
- **CFL**: official=False aligned=False · chọn `src/main/java/com/puppycrawl/tools/checkstyle/utils/TokenUtil.java` · route=None · msg: `[ERROR] Tests run: 4, Failures: 1, Errors: 0, Skipped: 0, Time elapsed: 0.517 s <<< FAILURE! - in com.puppycrawl.tools.checkstyle.internal.CommitValidationTest
`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `guava::a9c3d3ac68223c83a98022eb88bbcf0f14a66863_409_424__410_425`

- Loại: **Move Method** · dự án `guava` · cùng file
- RefactoringMiner: `public testFixedDelaySchedule() : void from class com.google.common.util.concurrent.AbstractScheduledServiceTest.SchedulerTest to public testFixedDelaySchedule() : void from class com.google.common.util.concurrent.Abstra`
- Developer: đích `com.google.common.util.concurrent.AbstractScheduledServiceTest` · file `android/guava-tests/test/com/google/common/util/concurrent/AbstractScheduledServiceTest.java`
- **A**: official=False aligned=True · chọn `android/guava-tests/test/com/google/common/util/concurrent/AbstractScheduledServiceTest.java` · route=None · msg: `target file equals source file`
- **C**: official=True aligned=False · chọn `android/guava-tests/test/com/google/common/util/concurrent/ClassPathUtil.java` · route=fallback · msg: `RM detected Move Method`
- **Z**: official=False aligned=None · chọn `None` · route=None · msg: `no feasible candidate passed inner checks`
- **CFL**: official=False aligned=True · chọn `android/guava-tests/test/com/google/common/util/concurrent/AbstractScheduledServiceTest.java` · route=None · msg: `target file equals source file`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `guava::bb209490cd2eeced82b4c435083588af04448b95_175_186__163_172`

- Loại: **Move Method** · dự án `guava` · cùng file
- RefactoringMiner: `public testToImmutableTableMergingNullMerge() : void from class com.google.common.collect.TableCollectorsTest.ToImmutableTableTest to public testToImmutableTableMergingNullMerge() : void from class com.google.common.coll`
- Developer: đích `com.google.common.collect.TableCollectorsTest` · file `guava-tests/test/com/google/common/collect/TableCollectorsTest.java`
- **A**: official=False aligned=False · chọn `android/guava-tests/test/com/google/common/collect/TableCollectorsTest.java` · route=None · msg: `target file does not exist`
- **C**: official=True aligned=False · chọn `['guava-tests/test/com/google/common/collect/AbstractImmutableTableTest.java', None]` · route=engine · msg: `RM detected Move Method`
  - lý do LLM: _The method tests functionality related to immutable tables, making it most suitable for AbstractImmutableTableTest._
- **Z**: official=True aligned=False · chọn `guava-tests/test/com/google/common/collect/AbstractBiMapTest.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=False aligned=None · chọn `None` · route=None · msg: `invalid target path: `android/guava-tests/test/com/google/common/collect/TableCollectorsTest.java``

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `guava::ceee251339806a7c06274708c93ae15cd2c2f05c_862_874__705_717`

- Loại: **Move Method** · dự án `guava` · cùng file
- RefactoringMiner: `public testOfNullKey() : void from class com.google.common.collect.ImmutableMapTest.CreationTests to public testOfNullKey() : void from class com.google.common.collect.ImmutableMapTest`
- Developer: đích `com.google.common.collect.ImmutableMapTest` · file `android/guava-tests/test/com/google/common/collect/ImmutableMapTest.java`
- **A**: official=False aligned=True · chọn `android/guava-tests/test/com/google/common/collect/ImmutableMapTest.java` · route=None · msg: `target file equals source file`
- **C**: official=True aligned=False · chọn `['guava-gwt/src-super/com/google/common/collect/super/com/google/common/collect/ImmutableMap.java', None]` · route=engine · msg: `RM detected Move Method`
  - lý do LLM: _The method testOfNullKey() is a test specifically for the ImmutableMap class, making it most appropriate to reside in ImmutableMap.java._
- **Z**: official=True aligned=False · chọn `guava-gwt/src-super/com/google/common/collect/super/com/google/common/collect/ImmutableMap.java` · route=None · msg: `RM detected Move Method`
- **CFL**: official=False aligned=True · chọn `android/guava-tests/test/com/google/common/collect/ImmutableMapTest.java` · route=None · msg: `target file equals source file`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `junit5::926e03c7ce9b4a88fce274ca24102f913d747108_1113_1116__1313_1316`

- Loại: **Move Method** · dự án `junit5` · cùng file
- RefactoringMiner: `package findMethodsInPrimitive() : void from class org.junit.platform.commons.util.ReflectionUtilsTests to package findMethodsInPrimitive() : void from class org.junit.platform.commons.util.ReflectionUtilsTests.FindMetho`
- Developer: đích `org.junit.platform.commons.util.ReflectionUtilsTests.FindMethodsTests` · file `platform-tests/src/test/java/org/junit/platform/commons/util/ReflectionUtilsTests.java`
- **A**: official=False aligned=False · chọn `platform-tests/src/test/java/org/junit/platform/commons/util/ReflectionUtils.java` · route=None · msg: `target file does not exist`
- **C**: official=False aligned=False · chọn `['platform-tests/src/test/java/org/junit/platform/commons/util/SerializationUtils.java', None]` · route=engine · msg: `> Task :platform-tests:spotlessJavaCheck FAILED
FAILURE: Build failed with an exception.
BUILD FAILED in 24m 16s
[log: build_logs/junit5/d982513955daabb9.log]`
  - lý do LLM: _The method findMethodsInPrimitive logically fits in SerializationUtils as it deals with method reflection, which aligns with utility functions._
- **Z**: official=False aligned=False · chọn `platform-tests/src/test/java/org/junit/platform/commons/util/SerializationUtils.java` · route=None · msg: `> Task :platform-tests:spotlessJavaCheck FAILED
FAILURE: Build failed with an exception.
BUILD FAILED in 12m 54s
[log: build_logs/junit5/d982513955daabb9.log]`
- **CFL**: official=False aligned=False · chọn `platform-tests/src/test/java/org/junit/platform/commons/util/ReflectionUtils.java` · route=None · msg: `target file does not exist`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `junit5::926e03c7ce9b4a88fce274ca24102f913d747108_121_131__370_381`

- Loại: **Move Method** · dự án `junit5` · cùng file
- RefactoringMiner: `package isNotPrivate() : void from class org.junit.platform.commons.util.ReflectionUtilsTests to package isNotPrivate() : void from class org.junit.platform.commons.util.ReflectionUtilsTests.ModifierTests`
- Developer: đích `org.junit.platform.commons.util.ReflectionUtilsTests.ModifierTests` · file `platform-tests/src/test/java/org/junit/platform/commons/util/ReflectionUtilsTests.java`
- **A**: official=False aligned=False · chọn `platform-tests/src/test/java/org/junit/platform/commons/util/ReflectionUtils.java` · route=None · msg: `target file does not exist`
- **C**: official=False aligned=False · chọn `['platform-tests/src/test/java/org/junit/platform/commons/util/SerializationUtils.java', None]` · route=engine · msg: `> Task :platform-tests:spotlessJavaCheck FAILED
FAILURE: Build failed with an exception.
BUILD FAILED in 2m 6s
[log: build_logs/junit5/d521f4db4682fe73.log]`
  - lý do LLM: _The method is related to reflection utilities, making it most suitable for the SerializationUtils class, which is in the same package and likely deals with similar utility functions._
- **Z**: official=False aligned=False · chọn `platform-tests/src/test/java/org/junit/platform/commons/util/SerializationUtils.java` · route=None · msg: `> Task :platform-tests:spotlessJavaCheck FAILED
FAILURE: Build failed with an exception.
BUILD FAILED in 1m 51s
[log: build_logs/junit5/d521f4db4682fe73.log]`
- **CFL**: official=False aligned=False · chọn `platform-tests/src/test/java/org/junit/platform/commons/util/ReflectionUtilsTests.java` · route=None · msg: `target file equals source file`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `junit5::926e03c7ce9b4a88fce274ca24102f913d747108_604_607__764_767`

- Loại: **Move Method** · dự án `junit5` · cùng file
- RefactoringMiner: `package tryToLoadClassForObjectArrayUsingSourceCodeSyntax() : void from class org.junit.platform.commons.util.ReflectionUtilsTests to package tryToLoadClassForObjectArrayUsingSourceCodeSyntax() : void from class org.juni`
- Developer: đích `org.junit.platform.commons.util.ReflectionUtilsTests.ClassLoadingTests` · file `platform-tests/src/test/java/org/junit/platform/commons/util/ReflectionUtilsTests.java`
- **A**: official=False aligned=False · chọn `platform-tests/src/test/java/org/junit/platform/commons/util/ReflectionUtils.java` · route=None · msg: `target file does not exist`
- **C**: official=False aligned=False · chọn `['platform-tests/src/test/java/org/junit/platform/commons/util/SerializationUtils.java', None]` · route=engine · msg: `> Task :platform-tests:spotlessJavaCheck FAILED
FAILURE: Build failed with an exception.
BUILD FAILED in 3m 9s
[log: build_logs/junit5/3e0966250543d721.log]`
  - lý do LLM: _The method relates to loading classes, which aligns well with the utility functions expected in SerializationUtils._
- **Z**: official=False aligned=False · chọn `platform-tests/src/test/java/org/junit/platform/commons/util/SerializationUtils.java` · route=None · msg: `> Task :platform-tests:spotlessJavaCheck FAILED
FAILURE: Build failed with an exception.
BUILD FAILED in 3m 9s
[log: build_logs/junit5/3e0966250543d721.log]`
- **CFL**: official=False aligned=False · chọn `platform-tests/src/test/java/org/junit/platform/commons/util/ReflectionUtilsTests.java` · route=None · msg: `target file equals source file`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `junit5::bd733b57007a4330393ea1de5236f50aca76ca2f_189_206__208_225`

- Loại: **Move Method** · dự án `junit5` · cùng file
- RefactoringMiner: `package selectClasspathResourcesWithFilePosition() : void from class org.junit.platform.engine.discovery.DiscoverySelectorsTests to package selectClasspathResourcesWithFilePosition() : void from class org.junit.platform.`
- Developer: đích `org.junit.platform.engine.discovery.DiscoverySelectorsTests.SelectClasspathResourceTests` · file `platform-tests/src/test/java/org/junit/platform/engine/discovery/DiscoverySelectorsTests.java`
- **A**: official=False aligned=False · chọn `platform-tests/src/test/java/org/junit/platform/engine/discovery/ClasspathResourceSelectorTests.java` · route=None · msg: `> Task :documentation:test FAILED
FAILURE: Build failed with an exception.
BUILD FAILED in 2m 53s
[log: build_logs/junit5/160e7b2b83afa5c1.log]`
- **C**: official=False aligned=False · chọn `['platform-tests/src/test/java/org/junit/platform/engine/discovery/FilePositionTests.java', None]` · route=engine · msg: `> Task :platform-tests:spotlessJavaCheck FAILED
FAILURE: Build failed with an exception.
BUILD FAILED in 19m 8s
[log: build_logs/junit5/6bfef6ec34da4af1.log]`
  - lý do LLM: _The method tests the behavior of selecting classpath resources, which is closely related to the functionality being tested in FilePositionTests._
- **Z**: official=False aligned=False · chọn `platform-tests/src/test/java/org/junit/platform/engine/discovery/FilePositionTests.java` · route=None · msg: `> Task :platform-tests:spotlessJavaCheck FAILED
FAILURE: Build failed with an exception.
BUILD FAILED in 19m 8s
[log: build_logs/junit5/6bfef6ec34da4af1.log]`
- **CFL**: official=False aligned=False · chọn `platform-tests/src/test/java/org/junit/platform/engine/discovery/ClasspathResourceSelectorTests.java` · route=None · msg: `> Task :platform-tests:spotlessJavaCheck FAILED
FAILURE: Build failed with an exception.
BUILD FAILED in 15m 13s
[log: build_logs/junit5/160e7b2b83afa5c1.log]`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `junit5::bd733b57007a4330393ea1de5236f50aca76ca2f_578_587__658_667`

- Loại: **Move Method** · dự án `junit5` · cùng file
- RefactoringMiner: `private assertSelectMethodByFullyQualifiedName(clazz Class<?>, method Method, parameterName String, expectedParameterTypes String) : void from class org.junit.platform.engine.discovery.DiscoverySelectorsTests to private `
- Developer: đích `org.junit.platform.engine.discovery.DiscoverySelectorsTests.SelectMethodTests` · file `platform-tests/src/test/java/org/junit/platform/engine/discovery/DiscoverySelectorsTests.java`
- **A**: official=False aligned=False · chọn `platform-tests/src/test/java/org/junit/platform/engine/discovery/DiscoverySelectorsTests.java` · route=None · msg: `target file equals source file`
- **C**: official=False aligned=False · chọn `platform-tests/src/test/java/org/junit/platform/engine/discovery/ClassNameFilterTests.java` · route=fallback · msg: `> Task :junit-jupiter-migrationsupport:test FAILED
> Task :documentation:test FAILED
FAILURE: Build completed with 2 failures.
BUILD FAILED in 53s
[log: build_l`
- **Z**: official=False aligned=None · chọn `None` · route=None · msg: `no feasible candidate passed inner checks`
- **CFL**: official=False aligned=False · chọn `platform-tests/src/test/java/org/junit/platform/AbstractEqualsAndHashCodeTests.java` · route=None · msg: `> Task :platform-tests:spotlessJavaCheck FAILED
FAILURE: Build failed with an exception.
BUILD FAILED in 21m 15s
[log: build_logs/junit5/8b6889fa0d0ab3ef.log]`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `pmd::ff2f5ef93c1b3150583e9611b2a8fd8159e3aa66_48_50__156_158`

- Loại: **Move And Rename Method** · dự án `pmd` · khác file
- RefactoringMiner: `public getVersionWithParserThatThrowsAssertionError() : LanguageVersion from class net.sourceforge.pmd.lang.DummyLanguageModule to public versionWithParserThatThrowsAssertionError() : LanguageVersion from class net.sourc`
- Developer: đích `net.sourceforge.pmd.processor.PmdRunnableTest` · file `pmd-core/src/test/java/net/sourceforge/pmd/processor/PmdRunnableTest.java`
- **A**: official=False aligned=False · chọn `pmd-core/src/test/java/net/sourceforge/pmd/lang/DummyLanguageModule.java` · route=None · msg: `target file equals source file`
- **C**: official=False aligned=False · chọn `['pmd-core/src/main/java/net/sourceforge/pmd/lang/BaseLanguageModule.java', None]` · route=fallback · msg: `RM did not detect Move And Rename Method`
  - lý do LLM: _The method is related to language versions and belongs in the BaseLanguageModule class, which serves as a foundational component for language-related functionalities._
- **Z**: official=False aligned=None · chọn `None` · route=None · msg: `no feasible candidate passed inner checks`
- **CFL**: official=False aligned=False · chọn `pmd-core/src/test/java/net/sourceforge/pmd/lang/DummyLanguageModule.java` · route=None · msg: `target file equals source file`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

## inline_mis

### `commons-io::a43d2fa2f74211881eaeb4188dfe330f905c8342_49_51__44_46_45_47`

- Loại: **Inline Method** · dự án `commons-io` · cùng file
- RefactoringMiner: `private getTestDirectory() : File inlined to private getLocalTestDirectory() : File in class org.apache.commons.io.FileUtilsListFilesTestCase`
- Developer: đích `getLocalTestDirectory` · file `src/test/java/org/apache/commons/io/FileUtilsListFilesTestCase.java`
- **A**: official=True aligned=False · chọn `None` · route=None · sites ['getLocalTestDirectory', 'tearDown'] vs dev ['getLocalTestDirectory'] · msg: `RM detected Inline Method`
- **C**: official=True aligned=False · chọn `None` · route=no_engine · sites ['getLocalTestDirectory', 'tearDown'] vs dev ['getLocalTestDirectory'] · msg: `RM detected Inline Method`
- **Z**: official=None aligned=None · chọn `None` · route=None · msg: ``
- **CFL**: official=True aligned=False · chọn `None` · route=None · sites ['getLocalTestDirectory', 'tearDown'] vs dev ['getLocalTestDirectory'] · msg: `RM detected Inline Method`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______

### `hibernate-search::7340d5e3553f69f655aa71a003f99f5d05abbeec_69_74__60_65_76_80`

- Loại: **Inline Method** · dự án `hibernate-search` · cùng file
- RefactoringMiner: `private doAfter(extensionContext ExtensionContext) : void inlined to public afterEach(extensionContext ExtensionContext) : void in class org.hibernate.search.testsupport.junit.SearchFactoryHolder`
- Developer: đích `afterEach` · file `integrationtest/v5migrationhelper/engine/src/test/java/org/hibernate/search/testsupport/junit/SearchFactoryHolder.java`
- **A**: official=True aligned=False · chọn `None` · route=None · sites ['afterAll', 'afterEach'] vs dev ['afterEach'] · msg: `RM detected Inline Method`
- **C**: official=True aligned=False · chọn `None` · route=no_engine · sites ['afterAll', 'afterEach'] vs dev ['afterEach'] · msg: `RM detected Inline Method`
- **Z**: official=None aligned=None · chọn `None` · route=None · msg: ``
- **CFL**: official=True aligned=False · chọn `None` · route=None · sites ['afterAll', 'afterEach'] vs dev ['afterEach'] · msg: `RM detected Inline Method`

**Nhãn:** ☐ HỢP_LÝ ☐ KHÔNG_HỢP_LÝ ☐ KHÔNG_RÕ · **Lớp lỗi:** ______ · **Ghi chú:** ______


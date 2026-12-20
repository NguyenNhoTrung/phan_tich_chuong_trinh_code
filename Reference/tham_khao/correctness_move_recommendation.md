# Correctness of refactorings, Move Method / Feature Envy recommendation, and agreement with developer decisions (related work for ReStep)

## Q1. Behavior preservation / correctness evaluation of refactorings (tests as oracle, fuzzing, engine bugs, RefactoringMiner as oracle)

### Takeaway
Passing tests is a weak proxy for behavior preservation. About 1 in 5 non-equivalent LLM refactorings pass the existing tests, and real regression suites cover only about 22% of refactored methods and fields. The IDE refactoring engines that "official success" relies on also have many bugs, including behavior-changing ones. RefactoringMiner is accurate enough (precision ≥0.99) to serve as an oracle for whether a refactoring *happened*. It says nothing about semantic equivalence or design quality.

### Cited Findings
**Differential fuzzing of LLM refactorings (arXiv:2602.15761)**
- Dristi & Dwyer, "A Differential Fuzzing-Based Evaluation of Functional Equivalence in LLM-Generated Code Refactorings," arXiv:2602.15761, Feb 2026. Six LLMs: CodeLlama, Codestral, StarChat2, Qwen-2.5, Olmo-3, GPT-4o. Datasets: HumanEval, MBPP, APPS (Python). Refactoring goals: performance optimization and code simplification. — [arXiv abs](https://arxiv.org/abs/2602.15761)
- 4,368 refactorings were generated and 3,538 analyzed after removing timeouts and compile errors. Non-equivalence rates per model: CodeLlama 26.23%, Codestral 35.14%, StarChat2 34.24%, Qwen-2.5 22.01%, Olmo-3 21.73%, GPT-4o 18.58%, giving the "19–35%" range in the abstract. — [arXiv HTML](https://arxiv.org/html/2602.15761)
- **Test-passing but non-equivalent:** 202 of 933 non-equivalent refactorings (21.65%) pass the existing test suites. By dataset: HumanEval 69/333 (20.72%), MBPP 42/194 (21.65%), APPS 91/406 (22.41%). Note the denominator is the non-equivalent refactorings, not all refactorings. — [arXiv HTML](https://arxiv.org/html/2602.15761)
- Tool: Eq@DFuzz, built on Google's Atheris coverage-guided fuzzer. Conclusions: "test passing is an unreliable proxy for functional equivalence," and prior studies may overestimate correctness. APPS has more tests per problem than the other datasets but detects non-equivalence no better. — [arXiv HTML](https://arxiv.org/html/2602.15761)

**Test adequacy for validating refactorings**
- Rachatasumrit & Kim, "An Empirical Investigation into the Impact of Refactoring on Regression Testing," ICSM 2012. On JMeter, XMLSecurity, and ANT, **only 22% of refactored methods and fields are tested by existing regression tests**. Refactorings are 8% of atomic changes but 38% of affected tests are relevant to them, and refactorings are involved in almost half of the failed test cases. — [PDF](https://web.cs.ucla.edu/~miryung/Publications/icsm2012-RefRT.pdf)
- Mutation-based checking of refactoring safety: Parsai et al. proposed comparing mutation scores before and after a test-code refactoring ("Mutation Testing as a Safety Net for Test Code Refactoring"). Later MeteoR work compares mutants individually and reports detecting behavior changes "in most scenarios" (XP 2025). — [arXiv 1506.07330](https://arxiv.org/pdf/1506.07330); [XP 2025](https://conf.researchr.org/details/xp-2025/xp-2025-research-papers/73/Mutation-Testing-in-Test-Code-Refactoring-Leveraging-Mutants-to-Ensure-Behavioral-Co) (details from search snippets only, not full text)

**Refactoring engine bugs**
- Soares, Gheyi, Massoni, "Automated Behavioral Testing of Refactoring Engines," IEEE TSE 39(2):147–162, 2013, DOI 10.1109/TSE.2012.19. JDolly generates programs and SafeRefactor serves as the oracle. The study tested 29 refactorings in Eclipse JDT, NetBeans, and JastAdd Refactoring Tools over 153,444 transformations. It found **57 compilation-error bugs and 63 behavioral-change bugs**. — [MSR copy of TSE paper](https://microsoft.com/en-us/research/uploads/prod/2020/08/tse12.pdf); [catalog](https://ersearch2.cvtisr.sk/vufind/SummonRecord/FETCH-LOGICAL-c347t-5b7c68e406c6c4b64d86e82e7ed12a3e035178d32bb2d1bb8218fd5a18abcc213/Details?lng=en)
- Wang, Xu, Zhang, Tsantalis, Tan, "An Empirical Study of Refactoring Engine Bugs," arXiv:2409.14610, Sep 2024. This is the first systematic study of 518 bugs in Eclipse, IntelliJ IDEA, and NetBeans. Most bug-prone refactoring types: **Extract 28.76%, Inline 16.99%, Move 15.44%**. Top symptoms: compile error (242), crash (106), **behavior change (66)**. Top root cause: incorrect transformations (165; Eclipse 62, IntelliJ 103). A transferability study found 130 new bugs in the latest engine versions; of 21 reported, 10 were confirmed and 7 fixed. — [arXiv](https://arxiv.org/abs/2409.14610v1)
- Follow-up RETESTER is an LLM-based refactoring-engine tester (Eclipse, IntelliJ), 2025. Mentioned in a search summary only; **unverified**. — [search summary of arXiv 2409.14610 context](https://www.emergentmind.com/papers/2409.14610)

**RefactoringMiner accuracy and use as oracle**
- ICSE 2018 (Tsantalis, Mansouri, Eshkevari, Mazinanian, Dig, "Accurate and Efficient Refactoring Detection in Commit History"): precision 98%, recall 87% on an oracle of 3,188 refactorings from 185 projects. — [ICSE 2018 page](https://2024.esec-fse.org/details/icse-2018/icse-2018-Technical-Papers/101/Accurate-and-Efficient-Refactoring-Detection-in-Commit-History)
- RefactoringMiner 2.0 (Tsantalis, Ketkar, Dig, IEEE TSE, DOI 10.1109/TSE.2020.3007722): average **precision 99.6%, recall 94%** on 7,226 expert-validated true instances covering 40 refactoring types. Median runtime is 2.6x faster than the next-fastest tool. — [bohrium/arXiv 2103.11563](https://bohrium.dp.tech/paper/arxiv/2103.11563). The paper was published online in 2020 and appears in TSE vol. 48(3), 2022. The volume and year come from memory; the search confirmed only the DOI. **Verify.**
- Current README accuracy (measured 17 Nov 2026), Java Benchmark 1 (548 commits, 188 projects, 12,719 TPs): overall P=0.999, R=0.984. Move Method P=0.992/R=0.987. Extract Method P=0.999/R=0.981. Move And Rename Method P=1.000/R=0.970. **Extract And Move Method P=1.000/R=0.701**. Inline Method P=1.000/R=0.992. Java Benchmark 2 (400 commits, 20 projects, 3,591 TPs, validation in progress): P=0.993, R=0.986. — [accuracy.md](https://github.com/tsantalis/RefactoringMiner/blob/master/documentation/accuracy.md)
- Since version 3.0, RefactoringMiner also produces AST diffs. — [GitHub README](https://github.com/tsantalis/RefactoringMiner)
- Use as oracle: MANTRA's Reviewer Agent uses RefactoringMiner to confirm that the intended refactoring occurred. Success = compiles + passes tests + verified by RefactoringMiner. — [MANTRA arXiv HTML](https://arxiv.org/html/2503.14340v2). MM-assist's real-world corpus was mined with RefactoringMiner. — [MM-assist arXiv v2](https://arxiv.org/html/2503.20934v2)

### Inferences
- ReStep's "official success" combines engine application, compilation, and tests. Two lines of evidence suggest it overestimates correctness. (a) About 22% of non-equivalent refactorings slip past tests in the fuzzing study. That study uses Python benchmark functions, not Java Move/Extract, so it is an analogy, not a direct estimate. (b) Only 22% of refactored code is covered by regression tests in real projects.
- Delegating the transformation to an IDE engine reduces but does not remove correctness risk. Extract and Move are among the top-3 bug-prone types in Wang et al. 2024, and 66 of 518 engine bugs change behavior.
- RefactoringMiner can serve as the "did the developer's refactoring happen" oracle for Move and Extract (P/R ≈0.98–0.99). It is weaker for Extract-and-Move (recall 0.70 on Benchmark 1), so mined ground truth may under-sample composite refactorings.

### Gaps
- A study specifically by "Kim/Gligoric" on refactoring engine bugs for 2024–2025 was not found. The 2024 engine-bug study is by Wang, Xu, Zhang, Tsantalis, and Tan. Gligoric's earlier work (e.g., ASTGen, Daniel et al., FSE 2007) tested engines but was not searched; it may be what the caller has in mind. **Unverified.**
- No numbers were found for differential or equivalence testing of Java Move/Extract refactorings produced by LLMs.
- The RETESTER venue and its numbers were not verified.

## Q2. Classic and ML/LLM-based Move Method / Feature Envy recommendation

### Takeaway
On real developer moves, Move Method recommenders score low. Before LLMs, top-1 recall or precision on non-synthetic data was usually about 0–40%. Even the LLM+IDE+embedding approach MM-assist reaches only 30–68% Recall@1 for instance methods and 7–12% for static methods on 2024 real-world moves. ReStep's heuristic ranker (R@1 0.10→0.20, R@5 0.17→0.66) sits in the same range as the classic tools on real data.

### Cited Findings
**JDeodorant / JMove**
- JMove WCRE 2013 (Sales, Terra, Miranda, Valente, "Recommending Move Method Refactorings Using Dependency Sets"). Average precision 60.63%, recall 81.07%, which is 129% and 49% better than JDeodorant. — [SpeakerDeck WCRE 2013](https://speakerdeck.com/aserg_ufmg/recommending-move-method-refactorings-using-dependency-sets-wcre-2013) (figures from search snippet)
- JMove journal version (Terra, Valente, Miranda, Sales, "JMove: A novel heuristic and tool to detect move method refactoring opportunities," *Software: Practice and Experience*, 2018, DOI 10.1002/spe.2591). Evaluated on 195 synthesized Move Method opportunities in 10 systems. **JMove precision ranges from 21% (small methods) to 32% (large methods). Median recall ranges from 21% to 60%. JDeodorant reaches at most 15% precision and 40% median recall.** — [zendy (SPE)](https://zendy.io/title/10.1002/spe.2591); [bohrium](https://www.bohrium.com/paper-details/jmove-a-novel-heuristic-and-tool-to-detect-move-method-refactoring-opportunities/813078698893770753-2502)
- JDeodorant Move Method: Tsantalis & Chatzigeorgiou, "Identification of Move Method Refactoring Opportunities," IEEE TSE 35(3), 2009. Citation from memory; **no numbers retrieved**.

**MethodBook**
- Bavota, Oliveto, Gethers, Poshyvanyk, De Lucia, "Methodbook: Recommending Move Method Refactorings via Relational Topic Models," IEEE TSE 2014. Uses RTM over structural and textual information. Evaluated on 6 systems with quality metrics plus **80 developers** who rated recommendations. The abstract claims "accurate and meaningful" recommendations; no precision figure was retrieved. — [TSE preprint](https://www.cs.wm.edu/~denys/pubs/TSE-MethodBook-PREPRINT.pdf)

**Path-based / RMove**
- PathMove (Kurbatova et al., 2020, arXiv:2002.06392) uses code2vec-style path representations. Argues precision matters most in practice; reports the highest average precision, **0.376**, on the JMove dataset. — [arXiv 2002.06392](https://arxiv.org/pdf/2002.06392)
- RMove (arXiv:2212.12195) combines structural and semantic representations with ML classifiers. Synthetic data from 5 projects and real-world data from 8 projects (Weka, Ant, JMeter, ...). Reported to outperform PathMove, JDeodorant, and JMove. **Exact numbers not retrieved.** — [arXiv 2212.12195](https://arxiv.org/pdf/2212.12195)

**Deep-learning feature envy**
- Liu, Xu, Zou, "Deep learning based feature envy detection," ASE 2018, pp. 385–396, DOI 10.1145/3238147.3238166. Detects feature envy and recommends destination classes. — [crossref](https://api.crossref.org/works/10.1145%2F3238147.3238166)
- TSE 2019 extension ("Deep learning based code smell detection," Liu et al.). Slides report average F1 **51.91% vs 24.51% for JDeodorant** for feature envy. These come from third-party slides; **verify against the paper**. — [slides](https://www.slideshare.net/slideshow/deep-learning-based-code-smell-detection-qualifying-talk/239994400)
- feTruth: Liu et al., "Deep Learning Based Feature Envy Detection Boosted by Real-World Examples," ESEC/FSE 2023, DOI 10.1145/3611643.3616353. Filters RefactoringMiner-detected real moves with heuristics and a decision tree to obtain training positives, then trains a binary (method, candidate target) classifier. Reports improving precision by **38.5%** and recall by **20.8%** over the state of the art. Whether these are relative or absolute is unclear. — [FSE 2023 page](https://2023.esec-fse.org/details/fse-2023-research-papers/112/Deep-Learning-Based-Feature-Envy-Detection-Boosted-by-Real-World-Examples)

**HMove (ASE 2024)**
- "Three Heads Are Better Than One: Suggesting Move Method Refactoring Opportunities with ..." (ASE 2024). Uses a hybrid hypergraph neural network over inter-class dependency hypergraphs with pre-trained code-model attributes, plus an LLM to verify preconditions. Reports +27.8% precision, +2.5% recall, and +18.5% F1 over 9 tools; absolute values not retrieved. — [ASE 2024 page](https://conf.researchr.org/details/ase-2024/ase-2024-research/60/Three-Heads-Are-Better-Than-One-Suggesting-Move-Method-Refactoring-Opportunities-wit)

**MM-assist (LLM + IDE + embeddings)**
- Bellur, Batole, Ullah, Dilhara, Zharov, Bryksin, ..., Nguyen, Rajan, Tsantalis, Dig, arXiv:2503.20934. v1 title: "Leveraging LLMs, IDEs, and Semantic Embeddings for Automated Move Method Refactoring"; v2 title: "Together We Are Better: LLM, IDE and Semantic Embedding to Assist Move Method Refactoring." Course slides label it ICSME 2025. — [arXiv v2](https://arxiv.org/html/2503.20934v2); [slides](https://danny.cs.colorado.edu/courses/csci7000-011_F25/pdfs/W3_L2_MMAssist_ICSME2025.pdf)
- Ground truth is (method, host class, target class) triplets. Synthetic corpus: 235 instance methods from 10 projects (Terra et al./JMove), moved to random classes, with the original class as gold. Real-world corpus: **210 moves (108 instance, 102 static) from 12 projects, commits from Jan 2024 onward**, mined with RefactoringMiner, with the developer's target class as gold. — [arXiv v2](https://arxiv.org/html/2503.20934v2)
- Synthetic corpus Recall@1/@3: JMove 40/42%, feTruth 2/3%, HMove 21/26%, vanilla GPT-4o 53/57%, **MM-assist 67/75%**. — [arXiv v2 Table II](https://arxiv.org/html/2503.20934v2)
- Real-world instance methods, small classes, @1/@3: JMove 0/0% (19 of 38 completed), feTruth 20/20%, HMove 17/33%, vanilla LLM 58/58%, **MM-assist 68/80%**. Large classes: JMove 8/8%, feTruth 2/9%, HMove 4/5%, vanilla LLM 8/8%, **MM-assist 30/36%**. The fetched table was partly garbled; verify the JMove/HMove rows. — [arXiv v2 Table III](https://arxiv.org/html/2503.20934v2)
- Real-world static methods @1/@3: feTruth 1/2% small and 0.4/1% large; vanilla LLM 4/4% and 0.3/1%; **MM-assist 12/18% and 7/15%**. — [arXiv v2 Table IV](https://arxiv.org/html/2503.20934v2)
- Version conflict: the ACM-format PDF reports Recall@1/@3 of 73%/80% on the benchmark and 71%/82% on real-world data, vs 20% for feTruth. Its formative study found up to 80% of raw LLM recommendations are hallucinations. User study: 30 participants rated 82.8% of recommendations positively. Runtime is about 30 s, vs hours for static baselines. — [author PDF](https://fraolbatole.github.io/assets/pdf/MMAssist.pdf); [arXiv v1](https://arxiv.org/html/2503.20934v1)

### Inferences
- On real developer moves with random-free gold, classic tools collapse: JMove 0–8%, HMove 4–17% R@1, feTruth 2–20%. ReStep's ranker at R@1 0.20 and R@5 0.66 is therefore comparable to or better than classic tools. It remains well below LLM-based target selection on small classes, which fits ReStep's 3x Aligned-Success gap.
- Synthetic "move back to origin" benchmarks inflate recall relative to real moves (MM-assist 67% synthetic vs 30% on large real classes). Results reported only on synthetic data should be discounted.
- Static methods are much harder for every approach (≤12% R@1). ReStep should report instance and static methods separately if possible.

### Gaps
- Absolute HMove precision/recall, RMove numbers, MethodBook precision, and JDeodorant TSE 2009 numbers were not retrieved.
- The final MM-assist venue and which numbers belong to the camera-ready (67/75 vs 73/80) are unresolved.

## Q3. Evaluating refactoring recommendations against developer ground truth (Recall@k, overlap/tolerance matching, exact match)

### Takeaway
The field mostly scores recommendations by whether they match one developer-chosen (or synthetically injected) target. Move Method uses Recall@k on the target class. Extract Method uses Recall@k with a line-boundary tolerance (EM-Assist: start/end within 1–3% of method length), or precision/recall against a statement set (GEMS dataset). MANTRA reports exact match with the developer refactoring (18% of its successes) plus CodeBLEU and AST-diff similarity. No surveyed paper uses a statement-set Jaccard ≥0.8 criterion. None combines a correctness gate with a developer-agreement gate the way ReStep's "Aligned Success" does. The validity concern that alternative targets may be equally good is acknowledged mostly implicitly, through user studies.

### Cited Findings
**Extract Method matching criteria**
- EM-Assist (Pomian, Bellur, Dilhara, Kurbatova, Bogomolov, Bryksin, Dig; arXiv:2401.15298 "Together We Go Further: LLMs and IDE Static Analysis for Extract Method Refactoring"; FSE 2024 demo "EM-Assist: Safe Automated ExtractMethod Refactoring with LLMs," arXiv:2405.20551). A suggestion matches if its start and end lines fall within a tolerance of m% of the host method's length (|f_i−f_j|+|s_i−s_j| ≤ m/100·L), with m ∈ {1, 2, 3}%. Recall@n = % of host methods where at least one of the top-n suggestions matches. — [arXiv 2401.15298v2](https://arxiv.org/html/2401.15298v2)
- Community Corpus (122 methods; MyWebMart, SelfPlanner, WikiDev, JHotDraw, JUnit), Recall@5 at 1/2/3% tolerance: EM-Assist 57.6/58.4/63.0%, **GEMS 54.2/59.8/62.6%**, JExtract 52.2/59.3/61.9%, SEMI 38.0/47.0/55.5%, JDeodorant 14.8/18.4/23.8%, LiveRef 10.6/10.6/13.1%, REMS 1.6/1.6/1.6%. — [arXiv 2401.15298v2](https://arxiv.org/html/2401.15298v2)
- Extended corpus of **1,752 real developer Extract Methods** from 12 repositories, Recall@5: EM-Assist 52.2/52.7/53.4% vs JExtract 38.8/39.3/39.4%. The difference is significant (Wilcoxon; Hodges–Lehmann 12.4 pp). Ablation at 3%: random selection 37.4%, with heuristics 49.6%, with heuristics plus ranking 63%. — [arXiv 2401.15298v2](https://arxiv.org/html/2401.15298v2)
- The earlier preprint version reported 42.1% recall vs 6.5% for peers on 2,849 real EMs, and 81.3% agreement from 20 industrial developers. The FSE'24 demo reports 94.4% positive ratings from 18 developers. — [arXiv 2401.15298v1](https://arxiv.org/abs/2401.15298v1); [arXiv 2405.20551](https://arxiv.org/html/2405.20551v1)
- GEMS (Xu et al., "GEMS: An Extract Method Refactoring Recommender," ISSRE 2017) learns features from open-source EMs and ranks JExtract-generated candidate fragments. In a later comparison on the GEMS dataset, tools' suggestions are matched to ground-truth statement sets ("TO") and scored by P/R/F. The exact overlap rule was not found. — [aminer GEMS](https://www.aminer.org/pub/5c8ca8e24895d9cbc615ff65/gems-an-extract-method-refactoring-recommender); [arXiv 2305.03428](https://arxiv.org/pdf/2305.03428)
- Related: method-name-confidence ranking on top of GEMS (arXiv:2108.11011), and a data-driven EM recommender study at ING (arXiv:2107.05396). — [arXiv 2108.11011](https://arxiv.org/pdf/2108.11011); [arXiv 2107.05396](https://arxiv.org/abs/2107.05396)

**Exact match / similarity to developer refactoring (MANTRA)**
- Xu et al., "MANTRA: Enhancing Automated Method-Level Refactoring with Contextual RAG and Multi-Agent LLM Collaboration," arXiv:2503.14340. Benchmark of 703 pure refactorings from 10 Java projects. Success = compiles + tests pass + RefactoringMiner verifies: MANTRA **582/703 (82.8%)** vs RawGPT 61/703 (8.7%). MANTRA compiled and passed tests in 636 cases, so about 54 test-passing outputs failed the RefactoringMiner check. — [arXiv v2](https://arxiv.org/html/2503.14340v2)
- **Identical to the developer's refactoring:** MANTRA 105/582 successes (18%): Move Method 84, Extract Method 11, Inline 8, Extract and Move 2. RawGPT 8/61 (13.1%). Average similarity on successes: CodeBLEU 0.640 vs 0.517; AST-diff precision 0.781 vs 0.773; AST-diff recall 0.635 vs 0.574. — [arXiv v2](https://arxiv.org/html/2503.14340v2)
- Versus EM-Assist on 359 Extract Method cases (GPT-3.5): 277 (77.1%) vs 185 (51.5%), described as about a 50% improvement. — [arXiv v2](https://arxiv.org/html/2503.14340v2)
- Developer study (37 participants): MANTRA readability/reusability 4.15/4.13 vs human code 4.02/3.97, not significantly different. For Inline Method, human code was preferred 439% more often. — [arXiv v2](https://arxiv.org/html/2503.14340v2)

**Developer commits as ground truth: validity issues**
- MM-assist uses the developer's actual target as gold on real moves and the original class on synthetic moves. It does not discuss whether other targets could be valid. It acknowledges dataset bias and LLM memorization of the synthetic corpus. — [arXiv v2](https://arxiv.org/html/2503.20934v2)
- PathMove argues that precision, meaning correct and reasonable suggestions, matters more for real-world use than recall against ground truth. — [arXiv 2002.06392](https://arxiv.org/pdf/2002.06392)
- MethodBook and MM-assist complement ground-truth matching with developer ratings (80 developers; 30 participants, 82.8% positive). — [Methodbook preprint](https://www.cs.wm.edu/~denys/pubs/TSE-MethodBook-PREPRINT.pdf); [MM-assist PDF](https://fraolbatole.github.io/assets/pdf/MMAssist.pdf)
- feTruth's pipeline needed heuristics and a decision tree to remove false positives from mined "real" moves. Raw mined refactorings are therefore noisy as a source of positives. — [FSE 2023 page](https://2023.esec-fse.org/details/fse-2023-research-papers/112/Deep-Learning-Based-Feature-Envy-Detection-Boosted-by-Real-World-Examples)
- RefactoringMiner recall for Extract And Move Method is only 0.701 on Java Benchmark 1, so mined gold sets can systematically miss composite refactorings. — [accuracy.md](https://github.com/tsantalis/RefactoringMiner/blob/master/documentation/accuracy.md)

### Inferences
- ReStep's Aligned Success is closest to MANTRA's two-level reporting (success, then identical to developer), but stricter and more structured: target-class identity for Move, Jaccard ≥0.8 for Extract. Its Extract criterion is a set-overlap analogue of EM-Assist's line-boundary tolerance. Reporting results under EM-Assist-style 1–3% tolerance as a sensitivity check would make numbers comparable with prior work.
- The reference points support the paper's claim that official success alone is insufficient. MANTRA finds only 18% of successful outputs identical to the developer's. MM-assist and ReStep both find large gaps between a "valid move" and "the developer's move".
- Treating a single developer choice as the only correct answer understates quality when alternatives are valid. ReStep should acknowledge this explicitly, as the prior work does through user studies, and treat Aligned Success as a lower bound on acceptable outcomes.

### Gaps
- No source found defines a statement-set Jaccard threshold such as 0.8 for Extract Method matching. "REM" as an Extract Method recommender was not located; only REMS appears, in the EM-Assist tables. GEMS's exact overlap rule is unverified.
- No empirical study was found that quantifies how often developer-chosen Move targets are disputed or how often alternatives are equally valid, for example via inter-rater agreement.

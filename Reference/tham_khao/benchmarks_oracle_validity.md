# Refactoring benchmarks and the validity of their evaluation oracles (related work for ReStep)

Note on verification: "[verified-abstract]" means checked against the arXiv abstract page; "[verified-fulltext]" means read in the arXiv HTML full text (through an extraction tool, so re-check exact wording before quoting); "[secondary]" means seen only in search snippets or a third-party summary, so check before citing. Percentages computed by me are marked "(computed)".

## Q1. SWE-Refactor: exact setup, numbers, grading pipeline

### Takeaway
SWE-Refactor (1,099 pure method-level Java refactorings from 18 projects) counts a refactoring as "successful" only when it compiles, passes the tests, and is detected as the intended type by RefactoringMiner. It does not report how many developer commits pass that same gate. Its prompts for Move-family tasks require a `public static` moved method plus a caller that delegates to the target class. This is the output contract ReStep audits.

### Cited Findings
- Citation: Yisen Xu, Jinqiu Yang, Tse-Hsun (Peter) Chen. "SWE-Refactor: A Repository-Level Benchmark for Real-World LLM-Based Code Refactoring." arXiv:2602.03712 (cs.SE), submitted 3 Feb 2026. [verified-abstract] — [arXiv](https://arxiv.org/abs/2602.03712)
- 1,099 instances from 18 Java projects: 922 atomic and 177 compound. Nine LLMs evaluated. The abstract says the main source of failure is complex/compound refactorings. [verified-abstract] — [arXiv](https://arxiv.org/abs/2602.03712)
- Type counts (Table 3): Extract Method 441; Inline Method 71; Move Method 410; Extract and Move Method 142; Move and Rename Method 21; Move and Inline Method 14. Move-involving types total 587, which is 53.4% of 1,099 (computed). [verified-fulltext] — [arXiv HTML](https://arxiv.org/html/2602.03712)
- Construction pipeline [verified-fulltext] — [arXiv HTML](https://arxiv.org/html/2602.03712):
  1. Mine refactoring commits with RefactoringMiner (Tsantalis et al. 2020). The version is not stated.
  2. Filter with PurityChecker so that only pure method-level refactorings of six types remain. 200 randomly sampled instances were inspected by hand.
  3. Add repository, class and method context using Eclipse JDT.
  4. Compile with multiple JDKs and run tests under JaCoCo. Commits whose refactored code is not exercised by any test are excluded. The target class is checked for Move-related types.
- Success criterion: compile-and-test pass AND AST-based refactoring verification (RefactoringMiner type detection). CodeBLEU against the developer's code is reported but is not part of the success criterion. [verified-fulltext] — [arXiv HTML](https://arxiv.org/html/2602.03712)
- Output contract (prompts in the appendix): Move Method returns a target file path, the moved class code and the refactored method code. Extract-and-Move returns a target path, the extracted method and the refactored method. The prompts ask for moved methods to be `public static`, with the caller invoking the moved class. Move-and-Inline returns a target path and the refactored class. [verified-fulltext] — [arXiv HTML](https://arxiv.org/html/2602.03712)
- Reported successes out of 1,099 [verified-fulltext] — [arXiv HTML](https://arxiv.org/html/2602.03712):
  - gpt-4o-mini: simple prompt 438 (39.85%); RAG 451 (41.0%, computed); multi-agent 579 (52.7%, computed).
  - DeepSeek-V3: 457 (41.58%).
  - gpt-3.5-turbo: 82 (7.46%).
  - Small open models are at or below about 1%: Qwen2.5-Coder 14B 7, 7B 6; DeepSeek-Coder 16B 3, 6.7B 7; CodeLlama 13B 1, 7B 12.
  - OpenAI Codex (GPT-5.1-Codex) on a 200-instance sample: 151/200 (75.5%); atomic 138/167 (82.6%); compound 13/33 (39.4%).
- Oracle-related remarks in the paper. Cited tool accuracy: RefactoringMiner 98% precision / 91% recall (99%/94% in another citation); PurityChecker 95%/88%. The paper notes that some multi-agent "successes" overfit to the tests, for example empty methods that still compiled. Its Limitations section covers Java-only scope, method-level focus and scale. It contains no oracle-validity threat, and it does not report a gate pass rate for developer commits. The "149,836" in Table 4 is the total commit count across the projects. [verified-fulltext] — [arXiv HTML](https://arxiv.org/html/2602.03712)
- SWE-Refactor positions itself against earlier refactoring benchmarks that cover few scenarios, include non-refactoring changes, and lack repository context. It notes that among prior benchmarks only RefactorBench ships tests. [secondary: search snippet] — [arXiv HTML v1](https://arxiv.org/html/2602.03712v1)

### Inferences
- ReStep's finding that only about 47% of developer commits pass the gate is new: SWE-Refactor never runs the developer's own after-state through its LLM-output gate (detection + build + tests). The paper validates instances at mining time, not against the grading contract.
- The paper itself documents that the contract is static-delegate (`public static` plus delegation), and Move-family types are 53% of the benchmark. ReStep's 75%-of-Move "inexpressible" finding therefore affects a large share of the headline numbers.
- The paper already admits that empty-method "successes" can pass. That is direct in-paper support for ReStep's claim that the oracle can be gamed.

### Gaps
- Exact RefactoringMiner version and the exact detection-matching rule (type only, or type plus source/target entities) were not confirmed.
- RAG and multi-agent percentages are my own computation from the raw counts. Check them against the paper's tables.

## Q2. Other refactoring benchmarks (2024–2026): what they measure and how they grade

### Takeaway
Refactoring benchmarks grade in three ways: (i) tests plus an AST check of the requested type (RefactorBench, SWE-Refactor, RefactorPlatform); (ii) tests plus custom static rules on desired/undesired patterns, scored against the human's choice (CodeTaste); (iii) detect-and-reapply with refactoring engines (RefactoringMirror). CodeTaste is the closest prior work to ReStep's "match the developer's decision" metric: agents align with human refactoring choices only 7.9–20.6% of the time when not told exactly what to do.

### Cited Findings
- **RefactorBench.** Dhruv Gautam, Spandan Garg, Jinu Jang, Neel Sundaresan, Roshanak Zilouchian Moghaddam. "RefactorBench: Evaluating Stateful Reasoning in Language Agents Through Code." ICLR 2025, arXiv:2503.07832.
  - 100 handcrafted multi-file refactoring tasks in popular open-source Python repos.
  - Graded by custom AST-based unit tests; reference solutions are withheld to reduce overfitting.
  - Each task has three instruction variants of differing specificity.
  - Baseline LM agents solve about 22% with base instructions, versus 87% for a human developer under short time limits. Conditioning the agent on a representation of state gives a 43.9% improvement.
  - [secondary: search summary of the arXiv/MSR listing; the 22%/87% figures should be checked against the PDF] — [arXiv](https://arxiv.org/abs/2503.07832v1); [Microsoft Research](https://www.microsoft.com/en-us/research/?p=1151260)
- **RefactorPlatform.** Aziz Ben Amor, Drish Mali, Mann Acharya, Vijayasri Iyer, Sébastien Bratières. "RefactorPlatform: An Open-Source Harness for Controlled Evaluation of Repository-Scale Refactoring Agents." arXiv:2609.04898 (v2, 15 Oct 2026); accepted at EMNLP 2026 System Demonstrations. [verified-abstract] — [arXiv](https://arxiv.org/abs/2609.04898)
  - Uses the 100 RefactorBench tasks with AST-based verification and four model families.
  - Varies the backbone, the regime (baseline / retrieval-augmented / multi-agent) and prompt specificity.
  - AST-aware chunking beats naive token-window chunking by 25–30 pp. Naive retrieval scores below the no-retrieval baseline. A lean RAG single agent reaches 86% versus 66% for sub-agent delegation on matched tasks. Cost per successful refactoring is unchanged.
- **CodeTaste.** Alex Thillen, Niels Mündler, Veselin Raychev, Martin Vechev. "CodeTaste: Can LLMs Generate Human-Level Code Refactorings?" arXiv:2603.04177 (v1 4 Mar 2026; v2 8 Jun 2026). [verified-abstract + verified-fulltext] — [arXiv](https://arxiv.org/abs/2603.04177); [HTML](https://arxiv.org/html/2603.04177)
  - 100 instances from 87 repositories in 6 languages, averaging about 92 changed files and 2,605 edited lines.
  - Pass = no major regression in the repo test suite, with tests run 5 times for flakiness.
  - Instruction Following Rate = static dataflow rules on desired/undesired patterns. Alignment = Pass × IFR.
  - Instructed track: GPT-5.2 reaches 69.6% alignment; the other agents reach 10.7–34.4%.
  - Open track (focus area only): direct mode peaks at 7.9%; plan mode raises GPT-5.2 to 15.1%; oracle selection among plans reaches 20.6%.
  - The authors concede that alignment with the original human refactoring "does not capture all valid refactoring decisions." Their rule audit agreed with a human expert 80% of the time (Cohen's κ = 0.60).
- **LLM refactoring empirical study / RefactoringMirror.** Bo Liu, Yanjie Jiang, Yuxia Zhang, Nan Niu, Guangjie Li, Hui Liu. "An Empirical Study on the Potential of LLMs in Automated Software Refactoring." arXiv:2411.04444 (Nov 2024). Venue not confirmed. — [arXiv](https://arxiv.org/abs/2411.04444v1)
  - 180 real refactorings from 20 projects; GPT-4 and Gemini.
  - 22 of 313 suggested solutions (about 7.0%, computed) were unsafe: they changed functionality or broke syntax.
  - RefactoringMirror detects LLM refactorings and reapplies them with refactoring engines. It identified and reapplied 94.3% and avoided all buggy solutions.
  - [secondary: search snippet of abstract]
- **Python Extract Method study.** arXiv:2510.26480 (Oct 2025) evaluates five open LLMs (3B–8B) on Python extract-method refactoring. RCI-based prompting beats one-shot on test pass rate and refactoring quality. Authors and title not recorded. [secondary] — [arXiv](https://arxiv.org/abs/2510.26480)
- **RefactorCoderQA** (arXiv:2509.10436, 2025) is NOT a code-refactoring benchmark. It is 2,635 Stack Overflow coding questions across SE/DS/ML/NLP, graded as QA; GPT-4o Turbo scores 70.23%. Do not cite it as a refactoring benchmark. [secondary] — [arXiv](https://arxiv.org/abs/2509.10436v2)

### Inferences
- CodeTaste supports ReStep's argument from the opposite side. When "success" is defined as matching the human's choice, numbers collapse from about 70% (instructed) to 8–21% (open). That is comparable to ReStep's 10–16% match-to-developer among SWE-Refactor "successes."
- RefactorBench and RefactorPlatform grade with AST checks of an instructed transformation. They do not test whether the instructed form is what the developer did, so ReStep's contract-expressibility critique applies to AST-type oracles generally.
- RefactoringMirror shows that refactoring-detection tools are already used as oracles (detect-then-reapply). ReStep's critique of detection-as-oracle is relevant there too.

### Gaps
- "MLRefactor": no benchmark by this name was found. Treat it as unverified.
- RefactorBench's exact grading details and the 22%/87% numbers were not checked in the full PDF.
- No other 2024–2026 Java refactoring benchmark with an execution oracle was found in this pass.

## Q3. Oracle and test weakness in SWE-bench-style and APR evaluation

### Takeaway
There is consistent evidence that test-based oracles overcount success. Between about 8% and 31% of "passing" patches are wrong depending on the study, leaderboard scores shift by 6–17 pp after test strengthening, and in APR a plausible patch is often not a correct one. ReStep adds a refactoring-specific variant: the oracle also rejects valid developer solutions (false negatives), not only accepting wrong ones.

### Cited Findings
- **Wang, Pradel, Liu.** "Are 'Solved Issues' in SWE-bench Really Solved Correctly? An Empirical Study." arXiv:2503.15223 (2025); ICSE 2026 Research Track. [verified-abstract] — [arXiv](https://arxiv.org/abs/2503.15223); [ICSE 2026](https://conf.researchr.org/details/icse-2026/icse-2026-research-track/59/Are-Solved-Issues-in-SWE-bench-Really-Solved-Correctly-An-Empirical-Study)
  - PatchDiff = differential patch testing against the gold patch, on SWE-bench Verified with 3 tools.
  - 7.8% of all patches count as correct under SWE-bench validation but fail the full developer test suite.
  - 29.6% of plausible patches behave differently from the ground truth. Of these divergences, 46.8% come from similar-but-divergent implementations and 27.3% from patches that change more behavior than the ground truth.
  - 28.6% of divergent patches are certainly incorrect on manual check.
  - Overall, reported resolution rates are inflated by 6.2 absolute pp.
  - Root cause: only the test files modified in the PR are run.
- **SWE-Bench+.** Reem Aleithan et al. (York University). "SWE-Bench+: Enhanced Coding Benchmark for LLMs." arXiv:2410.06992 (2024). [secondary: search snippets of abstract] — [arXiv](https://arxiv.org/abs/2410.06992v2)
  - 32.67% of successful SWE-Agent+GPT-4 patches involve "cheating": the solution was given in the issue or its comments.
  - 31.08% of passed patches are suspicious because of weak tests.
  - Resolution falls from 12.47% to 3.97% once those are removed, and to 0.55% on the new 548-instance SWE-Bench+.
  - A later thesis version reports 33.47% leakage. [unverified]
- **UTBoost.** Boxi Yu et al. "UTBoost: Rigorous Evaluation of Coding Agents on SWE-Bench." ACL 2025 (long), arXiv:2506.09289. [secondary: search snippets + authors' blog] — [arXiv](https://arxiv.org/abs/2506.09289); [blog](https://ddkang.substack.com/p/swe-bench-verified-is-flawed-despite)
  - 36 instances have insufficient tests (23/300 Lite, 26/500 Verified).
  - 345 erroneous patches had been labeled as passed.
  - The corrections affect 40.9% of Lite and 24.4% of Verified leaderboard entries, changing 18 and 11 rankings respectively.
  - The original regex log parser also missed test results.
- **SWE-ABS.** Boxi Yu, Yang Cao, …, Pinjia He, Lionel Briand. "SWE-ABS: Adversarial Benchmark Strengthening Exposes Inflated Success Rates on Test-based Benchmark." arXiv:2603.00520 (2026). [verified-abstract] — [alphaXiv/arXiv](https://arxiv.org/abs/2603.00520)
  - The top agent on SWE-bench Verified drops from 78.80% to 62.20% (−16.6 pp).
  - About 1 in 5 passing patches from the top-30 agents is semantically incorrect; 19.71% of previously passing patches are rejected.
  - 50.2% of the 500 instances get strengthened tests; the former #1 agent falls to 5th place.
- **SWE-bench Verified creation.** OpenAI, "Introducing SWE-bench Verified" (Aug 2024).
  - 93 Python developers annotated 1,699 random SWE-bench samples, 3 annotators per sample, keeping the highest-severity label.
  - Screening covered underspecified issues and FAIL_TO_PASS tests that reject valid solutions. 500 samples were kept, so about 70.6% were filtered out (computed).
  - A widely repeated "68.3% filtered" figure was not found in OpenAI's own text. [secondary]
  - GPT-4o reaches 33.2% on Verified.
  - Sources: [OpenAI](https://openai.com/index/introducing-swe-bench-verified/)
- **OpenAI deprecation of SWE-bench Verified (Feb 2026).** OpenAI stopped reporting Verified because of contamination and recommends SWE-bench Pro. Per a secondary source, its audit found at least 59.4% of audited problems had flawed tests that reject functionally correct submissions. [secondary for the 59.4% figure] — [OpenAI](https://openai.com/en/index/why-we-no-longer-evaluate-swe-bench-verified); [CSE blog](https://centre-for-software-excellence.github.io/docs/blog/before-you-score-the-model-score-the-benchmark/)
- **APR overfitting, classic.** Qi, Long, Achour, Rinard. "An Analysis of Patch Plausibility and Correctness for Generate-and-Validate Patch Generation Systems." ISSTA 2015. The overwhelming majority of reported GenProg/RSRepair/AE patches are incorrect and equivalent to deleting functionality. Kali, which only deletes, generates at least as many correct patches. Commonly cited figures (e.g., only 2 of 55 GenProg patches correct) are not verified here. — [PDF](https://www.cs.toronto.edu/~fanl/papers/kali-issta2015.pdf)
- **APR overfitting, Smith et al.** Smith, Barr, Le Goues, Brun. "Is the Cure Worse Than the Disease? Overfitting in Automated Program Repair." ESEC/FSE 2015, pp. 532–543. Test-suite-guided repair overfits to the tests used, and the "patched" program can be worse than the original. — [PDF](https://www.cs.washington.edu/homes/brun/pubs/pubs/Smith15fse.pdf)
- **LLM-era follow-up.** "Is the Cure Still Worse Than the Disease? Test Overfitting by LLMs in Automated Program Repair." arXiv:2511.16858 (Nov 2025), on SWE-bench tasks. White-box tests improve black-box results on average, but test overfitting persists. Authors are listed in the search summary as "Ahmed et al." [unverified] — [arXiv](https://arxiv.org/abs/2511.16858v1)

### Inferences
- All the SWE-bench-oracle literature measures false positives: wrong patches that are accepted. ReStep also measures false negatives (developer commits rejected by the gate, about 53%) and a validity gap (successes that do not match the developer's decision, 84–90%). That framing is new for refactoring.
- The PatchDiff "behaves differently from the ground truth" metric (29.6%) is the closest analogue to ReStep's "does not match the developer decision" metric. CodeTaste alignment is the closest analogue among refactoring benchmarks.

### Gaps
- Primary-text verification is still needed for the SWE-Bench+ and UTBoost numbers (from snippets) and for OpenAI's 59.4% audit figure.
- The Qi et al. exact counts were not verified.

## Q4. Do ground-truth / developer solutions pass the benchmark harness? (environment, build, flakiness)

### Takeaway
Gold solutions often fail their own harness. Historical Java snapshots compile only about 38% of the time on average. SWE-bench Verified's gold patch resolves 90.8–98.2% depending on environment, and some newer benchmarks have far worse gold pass rates. Benchmark builders usually drop failing instances silently instead of reporting the rate. ReStep's 47% developer-commit gate pass rate fits this literature but is lower than SWE-bench-style figures, which points to the oracle and contract, not only the environment.

### Cited Findings
- **Tufano et al.** "There and Back Again: Can You Compile That Snapshot?" Journal of Software: Evolution and Process, 2017 (DOI 10.1002/smr.1838). On average only 38% of the change history of 100 Apache Java projects is compilable, mainly because of dependency resolution. [secondary: search snippets] — [MSR listing](https://microsoft.com/en-us/research/?p=771955); [PDF](https://www.cs.wm.edu/~denys/pubs/JSEP17.ThereAndBack.pdf)
- **Replication.** Empirical Software Engineering 2022 (s10664-022-10117-6), "Revisiting the building of past snapshots": 80 Java projects and 300,873 commits. Buildability degrades over time as dependencies and external artifacts vanish. Authors not recorded. [secondary] — [Springer](https://link.springer.com/article/10.1007/s10664-022-10117-6)
- **Shayanfar & Gallaba, "Before You Score the Model, Score the Benchmark"** (Centre for Software Excellence blog, 4 May 2026; not peer-reviewed). — [blog](https://centre-for-software-excellence.github.io/docs/blog/before-you-score-the-model-score-the-benchmark/)
  - SWE-bench Verified gold patches: 454/500 (90.8%) resolved in their initial setup; 481/500 (96.2%) after re-pulling images.
  - Over 10 clean runs: 491 always resolved, 2 flaky, 7 never resolved (mean 98.56%).
  - FeatBench (156 tasks) gold patch: 37.31% mean resolution on the unmodified harness; only 42.3% passed consistently across 20 runs; 99.81% after harness fixes.
  - FEA-Bench: 116 of 1,401 tasks contradict the benchmark's own definition.
- **Gold-patch validation as standard practice** (all secondary, from search snippets):
  - TDD-Bench Verified (arXiv:2412.02883) dropped 7 Verified instances that could not be rebuilt, plus 44 that lacked fail-to-pass behavior or covered no gold-patch lines, leaving 449. — [arXiv](https://arxiv.org/pdf/2412.02883)
  - SWT-Bench (arXiv:2406.12952) excluded 311 instances whose gold patch could not be evaluated cleanly or did not reliably fix the issue. — [arXiv](https://arxiv.org/pdf/2406.12952)
  - SWE-Bench++ (arXiv:2512.17419) builds each environment 3 times and runs the gold patch 3 times, keeping only deterministic instances. — [arXiv](https://arxiv.org/pdf/2512.17419)
  - SWE-Factory (arXiv:2506.10954) treats fail-to-pass validation as central and drops instances with build errors or invalid exit codes. — [arXiv](https://arxiv.org/pdf/2506.10954)
- CodeTaste reruns test suites 5 times to control for flakiness and judges "no major regression" relative to the baseline's pass/fail counts, rather than requiring all tests to pass. [verified-fulltext] — [arXiv HTML](https://arxiv.org/html/2603.04177)

### Inferences
- The SWE-bench literature validates gold patches at construction time. SWE-Refactor validates the developer commit's compile and test runs at mining time, but (per my reading) never runs the developer solution through the full LLM-output contract (detection on the delegated form plus build plus tests). That is ReStep's methodological contribution.
- ReStep's 47% is far below the 90–98% gold pass rates for SWE-bench Verified. That is evidence the failure comes from the grading contract, not just environment drift. Report environment-attributable failures separately to make this point cleanly.

### Gaps
- No peer-reviewed study found that reports a gold-solution pass rate for a refactoring benchmark specifically.
- SWT-Bench and TDD-Bench counts were not checked in the PDFs.

## Q5. Output-format / contract constraints biasing benchmark results

### Takeaway
Little direct work exists. The closest evidence is that format restrictions degrade LLM reasoning, and that task-format mismatch inflates SWE benchmark estimates. I found no study arguing, as ReStep does, that a benchmark's output contract makes the ground-truth solution inexpressible.

### Cited Findings
- **Tam et al.** "Let Me Speak Freely? A Study on the Impact of Format Restrictions on Performance of Large Language Models." EMNLP 2024 Industry Track, pp. 1218–1236; arXiv:2408.02442. Format restrictions significantly degrade reasoning, and stricter constraints cause larger drops; JSON-mode is worst. Classification can be unaffected or improved. [secondary: abstract snippets] — [ACL Anthology](https://aclanthology.org/2024.emnlp-industry.91); [arXiv](https://arxiv.org/abs/2408.02442)
- **"Saving SWE-Bench"** (Microsoft) argues that issue-derived task formats do not reflect how developers interact with agents, and that existing benchmarks overestimate capability by more than 50% over baseline. Known only via a secondary blog; title, authors and arXiv id not verified. — [CSE blog](https://centre-for-software-excellence.github.io/docs/blog/before-you-score-the-model-score-the-benchmark/)
- **RefactorBench** varies instruction specificity (3 variants), and **CodeTaste** compares instructed and open tracks: 69.6% vs 7.9% for GPT-5.2. Both show that how the task and contract are specified dominates measured success. [see Q2 sources] — [arXiv RefactorBench](https://arxiv.org/abs/2503.07832v1); [CodeTaste](https://arxiv.org/html/2603.04177)
- **SWE-bench Verified's annotation criterion**, "FAIL_TO_PASS tests filter out valid solutions," is an explicit acknowledgement that oracles can reject valid solutions. It is the false-negative analogue of ReStep's contract-inexpressibility finding. — [OpenAI](https://openai.com/index/introducing-swe-bench-verified/)

### Inferences
- ReStep can claim novelty for "contract expressibility": whether the benchmark's required output form can encode the developer's real decision (e.g., an instance Move to a different file versus a static delegate). The nearest neighbours are OpenAI's "tests reject valid solutions" criterion and CodeTaste's admission that one human's choice does not cover all valid decisions.

### Gaps
- No paper found that quantifies how often a benchmark's prescribed output format cannot represent the ground truth. This may be a genuine gap, or this search was too narrow.

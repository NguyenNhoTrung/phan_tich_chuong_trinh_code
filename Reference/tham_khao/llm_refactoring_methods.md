# LLM-based Methods for Automated Code Refactoring (2023–2026): Related Work for ReStep

Scope note: these notes come from arXiv abstract and HTML pages plus conference listings. They were fetched on 2026-11-18. Numbers marked [abstract] come from the abstract. Numbers marked [full text] come from the HTML full text. Numbers marked [search summary] come only from search-engine snippets or secondary summaries and still need checking against the PDF.

---

## Q1. MANTRA (Xu, Lin, Yang, Chen, Tsantalis; arXiv:2503.14340): RAG, multi-agent design, RefactoringMiner verification, and numbers

### Takeaway
MANTRA is the closest comparator to ReStep. It uses the same LLM (gpt-4o-mini-2024-07-18), the same language (Java), and method-level refactorings that include Move Method. It reports 582/703 (82.8%) successful refactorings against 61/703 (8.7%) for a raw prompt. Its success depends heavily on a RefactoringMiner-backed Reviewer agent and a Repair agent that runs up to 20 iterations. Unlike ReStep, the LLM writes the refactored code itself; there is no deterministic engine.

### Cited Findings
- Citation: Yisen Xu, Feng Lin, Jinqiu Yang, Tse-Hsun (Peter) Chen, Nikolaos Tsantalis. "MANTRA: Enhancing Automated Method-Level Refactoring with Contextual RAG and Multi-Agent LLM Collaboration." arXiv:2503.14340 (v1 18 Mar 2025, v2 27 Mar 2025). The abs page names no peer-reviewed venue. — [arXiv abs](https://arxiv.org/abs/2503.14340)
- Approach: context-aware RAG over pure-refactoring examples, multi-agent collaboration (Developer, Reviewer and Repair agents), and verbal reinforcement learning (Reflexion-style). — [arXiv abs](https://arxiv.org/abs/2503.14340); [full text](https://arxiv.org/html/2503.14340v2)
- LLM: gpt-4o-mini-2024-07-18 for the main experiments. The EM-Assist comparison used gpt-3.5-turbo-0125 ("MANTRA-3.5-turbo") because EM-Assist could not be configured for another model. Temperature was 0. — [full text](https://arxiv.org/html/2503.14340v2)
- Refactoring types (6): Extract Method, Move Method, Inline Method, Extract And Move Method, Move And Inline Method, Move And Rename Method. — [full text](https://arxiv.org/html/2503.14340v2)
- Dataset: 703 "pure refactorings" from 10 Java projects. Success requires three things: the code compiles, all tests pass, and RefactoringMiner detects the intended refactoring. — [arXiv abs](https://arxiv.org/abs/2503.14340); [full text](https://arxiv.org/html/2503.14340v2)
- Headline: MANTRA 582/703 (82.8%) vs RawGPT 61/703 (8.7%) [abstract]. — [arXiv abs](https://arxiv.org/abs/2503.14340)
- Per-type successes, MANTRA vs RawGPT [full text, Table 2]:

  | Type | MANTRA | RawGPT |
  |---|---|---|
  | Extract Method | 317 | 47 |
  | Inline Method | 22 | 8 |
  | Move Method | 109 | 0 |
  | Extract And Move Method | 115 | 0 |
  | Move And Rename Method | 15 | 0 |
  | Move And Inline Method | 3 | 6 |

  The per-type rows sum to 581, not 582. This is a small internal inconsistency in the paper, so flag it if you cite per-type numbers. — [full text](https://arxiv.org/html/2503.14340v2)
- Funnel. RawGPT: 100 compile and pass tests, 146 are verified by RefactoringMiner, and 61 meet all criteria. MANTRA: 636 compile and pass tests, 604 are verified by RefactoringMiner, and 582 meet all criteria. — [full text](https://arxiv.org/html/2503.14340v2)
- RefactoringMiner use: the Reviewer agent runs RefactoringMiner to check that the requested refactoring is actually present. On failure, it sends a feedback report back to the Developer agent. RefactoringMiner is also an evaluation criterion and is used for the AST-diff precision and recall metrics. — [full text](https://arxiv.org/html/2503.14340v2)
- Cost and limits: under 1 minute and under US$0.10 per refactoring on average, with at most 20 repair attempts. No token counts are reported. — [full text](https://arxiv.org/html/2503.14340v2)
- Ablation (successes out of 582): without RAG, 345 (−40.7%); without the Repair agent, 287 (−50.7%); without the Reviewer agent, 222 (−61.9%, the largest drop). — [full text](https://arxiv.org/html/2503.14340v2)
- EM-Assist comparison on 359 Extract Method cases: EM-Assist 185 (51.5%) vs MANTRA-3.5-turbo 277 (77.1%), described as roughly a 50% improvement. Both tools succeeded on 142 cases. — [full text](https://arxiv.org/html/2503.14340v2)
- User study: 37 professional developers judged MANTRA's refactorings about as readable and reusable as human-written code. — [arXiv abs](https://arxiv.org/abs/2503.14340)

### Inferences
- MANTRA scores 0/703 for RawGPT on Move Method, and 109 for MANTRA after RAG, multi-agent review and up to 20 repairs. This supports ReStep's premise: LLMs do Move Method poorly when they must generate the code themselves. ReStep should still not compare its 276/1,099 directly with MANTRA's 82.8%, because the dataset, success criteria and type mix differ.
- MANTRA's main lever is iterative verify-and-repair, a heavy form of CFL. That makes the CFL baseline in ReStep a fair stand-in for "MANTRA-style repair loops," with RAG and multi-agent roles left out.
- Both MANTRA and SWE-Refactor have Tsantalis and the Concordia group in common. The person who briefed me believes the SWE-Refactor benchmark comes from the same group, but I did not verify this.

### Gaps
- I did not determine whether MANTRA has been run on SWE-Refactor (1,099 instances), or whether SWE-Refactor reports a MANTRA baseline.
- Peer-reviewed venue for MANTRA: none found on arXiv. It may have been published later. Unverified.

---

## Q2. Liu et al., "An Empirical Study on the Potential of LLMs in Automated Software Refactoring" and RefactoringMirror

### Takeaway
LLMs can often recommend good refactorings: ChatGPT's solutions were comparable to or better than expert solutions in 63.6% of cases. However, about 7% of their solutions are unsafe, meaning they change behavior or break syntax. The authors' fix, RefactoringMirror, keeps the LLM's intent and re-executes the refactoring through a tested IDE engine. This is conceptually the closest precedent to ReStep's "LLM decides, engine executes" split.

### Cited Findings
- Citation: Bo Liu, Yanjie Jiang, Yuxia Zhang, Nan Niu, Guangjie Li, Hui Liu. "An Empirical Study on the Potential of LLMs in Automated Software Refactoring." arXiv:2411.04444 (7 Nov 2024). Journal reference: Automated Software Engineering 32(1), 2025. — [arXiv abs](https://arxiv.org/abs/2411.04444)
- Setup: ChatGPT and Gemini on 180 real-world Java refactorings from 20 projects. — [arXiv abs](https://arxiv.org/abs/2411.04444)
- Opportunity identification: ChatGPT found 28/180 (15.6%) and Gemini found 7/180. Explaining the expected refactoring subcategories and narrowing the search space raised ChatGPT to 86.7%. — [arXiv abs](https://arxiv.org/abs/2411.04444)
- Solution recommendation: ChatGPT proposed solutions for 176/180, and 63.6% of them were comparable to or better than the human experts' solutions. — [arXiv abs](https://arxiv.org/abs/2411.04444)
- Unsafe refactorings (changed functionality or introduced syntax errors): ChatGPT 13/176 (≈7.4%), Gemini 9/137 (≈6.6%). The percentages are my calculations from the counts in the abstract. — [arXiv abs](https://arxiv.org/abs/2411.04444)
- RefactoringMirror: a detect-and-reapply tactic. It detects which refactorings the LLM performed, presumably with a refactoring-detection tool such as RefactoringMiner (unverified), then reapplies them to the original code with well-tested IDE refactoring engines. — [arXiv abs](https://arxiv.org/abs/2411.04444)

### Inferences
- RefactoringMirror applies the engine *after* the LLM has written code (post hoc). ReStep never lets the LLM write code; it uses the engine from the start, and the LLM output is limited to a JSON decision. This is a clear point of difference to state in the paper.

### Gaps
- The abstract gives no quantitative RefactoringMirror result, such as how many of the 22 unsafe cases it fixed or its success rate. The full paper is needed. Unverified.
- The full list of refactoring types is not in the abstract.

---

## Q3. IDE + LLM assistants from the Dig/Tsantalis groups: EM-Assist (Extract Method), MM-assist (Move Method), CoRenameAgent (Rename)

### Takeaway
This line of work uses the same recipe each time. The LLM proposes, IDE static analysis filters hallucinations, the candidates are ranked, and the IDE's own refactoring engine executes the change. MM-assist is the most direct prior work for ReStep's Move Method engine. It found that up to 80% of raw LLM Move Method suggestions are hallucinations, and it uses IDE pre-checks plus LLM ranking. It is evaluated by recall of the target class, not by compile, test and verify success on a benchmark like SWE-Refactor.

### Cited Findings
**EM-Assist**
- Citations: Dorin Pomian et al. "Together We Go Further: LLMs and IDE Static Analysis for Extract Method Refactoring," arXiv:2401.15298, the research paper. "EM-Assist: Safe Automated ExtractMethod Refactoring with LLMs," arXiv:2405.20551, FSE Companion '24 demo, DOI 10.1145/3663529.3663803. — [arXiv 2401.15298](https://arxiv.org/abs/2401.15298v2); [arXiv 2405.20551](https://arxiv.org/abs/2405.20551v1) [search summary]
- Approach: an IntelliJ IDEA plugin. The LLM generates Extract Method candidates, and IDE static analysis validates, enhances and ranks them. The formative study found that up to 76.3% of LLM suggestions are hallucinations. — [arXiv 2401.15298](https://arxiv.org/abs/2401.15298v2) [search summary]
- Numbers: on 1,752 real refactorings, recall is 53.4% (in the top 5) vs 39.4% for the best previous static-analysis tool. In the user survey, 81.3% of 16 industrial developers agreed with the suggestions in the research paper version; 94.4% of 18 developers gave a positive rating in the demo version. The v1 abstract reports different numbers (42.1% recall on 2,849 instances). Check which version you cite. — [arXiv 2401.15298](https://arxiv.org/abs/2401.15298v2); [arXiv 2405.20551](https://arxiv.org/abs/2405.20551v1) [search summary]
- Venue as given in the brief: ICSME 2024 for the research paper. I did not confirm the ICSME 2024 venue for 2401.15298. Unverified.

**MM-assist**
- Citation: Abhiram Bellur, Fraol Batole, Mohammed Raihan Ullah, Malinda Dilhara, Yaroslav Zharov, Timofey Bryksin, Kai Ishikawa, Haifeng Chen, Masaharu Morimoto, Shota Motoura, Takeo Hosomi, Tien N. Nguyen, Hridesh Rajan, Nikolaos Tsantalis, Danny Dig. "Leveraging LLMs, IDEs, and Semantic Embeddings for Automated Move Method Refactoring." ICSME 2025. arXiv:2503.20934 (v2 16 Oct 2025). Note: the first author is Bellur, not Batole. — [arXiv abs](https://arxiv.org/abs/2503.20934)
- Approach: the authors call it the "first LLM fully powered assistant for MOVEMETHOD refactoring," covering recommendation through execution. It filters LLM hallucinations with IDE static analysis, uses self-consistency plus critique plus ranking, and uses refactoring-aware RAG (semantic embeddings) for project-level context beyond the context window. The move is executed by the IDE. — [arXiv abs](https://arxiv.org/abs/2503.20934)
- Formative study: in 2,016 LLM recommendations, up to 80% were hallucinations. LLMs give expert-like suggestions but are unreliable. — [arXiv abs](https://arxiv.org/abs/2503.20934)
- Results: Recall@1 and Recall@3 improved 1.7× over prior work on a widely used benchmark, and recall improved at least 2.4× on 210 recent OSS refactorings. In the one-week user study, 82.8% of recommendations were rated positively by 30 participants. — [arXiv abs](https://arxiv.org/abs/2503.20934)
- Language: Java/IntelliJ is implied by the IDE context. The abstract does not name the LLM(s). — [arXiv abs](https://arxiv.org/abs/2503.20934)

**CoRenameAgent**
- Citation: Abhiram Bellur, Mohammed Raihan Ullah, Dima Golubenko, Fraol Batole, Mohit Kansara, Masaharu Morimoto, Kai Ishikawa, Haifeng Chen, Yaroslav Zharov, Timofey Bryksin, Tien N. Nguyen, Hridesh Rajan, Danny Dig. "Multi-Agent Coordinated Rename Refactoring." arXiv:2601.00482 (v1 1 Jan 2026, v2 10 Nov 2026). No venue is listed. — [arXiv abs](https://arxiv.org/abs/2601.00482)
- Approach: three agents built on LangGraph. A Scope Inference agent states a "Declared Scope," a Planned Execution agent applies the renames via IntelliJ's refactoring APIs, and a Replication agent searches the project for related identifiers. Formative study: 609K commits in 100 OSS projects and a survey of 205 developers. Language: Java. — [arXiv abs](https://arxiv.org/abs/2601.00482); [full text](https://arxiv.org/html/2601.00482v2)
- LLMs: o4-mini and Qwen3.6-35B-A3B. — [full text](https://arxiv.org/html/2601.00482v2)
- Results (precision / recall / F1):

  | Tool | RenasBench (161 sets, 1,349 renames) | Co-renameBench (157 sets, 1,573 renames, post–May 2025) |
  |---|---|---|
  | CoRenameAgent (o4-mini) | 51.5 / 58 / 54.6 | 45 / 53 / 48.5 |
  | Codex (gpt-5.4-mini) | 36 / 83 / 50 | 28 / 73 / 41 |
  | RENAS | 14 / 73 / 24 | 10 / 35.3 / 15.6 (on 75 entries only) |
  | Vanilla o4-mini | 52 / 19 / 28 | 46 / 17 / 25 |

  The paper reports F1 2.3–3.1× higher than RENAS. In the user study, 20 graduate students accepted 91% of suggestions, applying 1,306 renames. — [full text](https://arxiv.org/html/2601.00482v2)

### Inferences
- ReStep differs from MM-assist in two ways. (a) Its execution engine is deterministic and static-delegate rather than an IntelliJ move. (b) It is evaluated end to end on SWE-Refactor with a verification ladder (compile, tests, refactoring detection), whereas MM-assist reports recall of the target class. Both share the "pre-checked candidates → LLM ranks" idea, so ReStep should credit MM-assist for it.
- CoRenameAgent shows that general coding agents such as Codex trade precision for recall. This supports the argument that executing through a refactoring engine improves precision.

### Gaps
- Which LLM MM-assist uses, and its absolute Recall@1 and Recall@3 values: not in the abstract. Unverified.
- The ICSME 2024 venue for the EM-Assist research paper was not confirmed.

---

## Q4. Other LLM refactoring methods and studies: iSMELL, Shirafuji et al., Cordeiro et al., RefAgent

### Takeaway
Outside the IDE-assistant line, LLM refactoring work is either (a) smell-driven, as in iSMELL, Cordeiro et al. and RefAgent, evaluated by smell reduction and test pass rate, or (b) simplification of small programs, as in Shirafuji et al. Few of these evaluate against a ground-truth refactoring on a benchmark. RefAgent is the closest agentic, compile-and-test feedback design (ICSE 2026).

### Cited Findings
**iSMELL**
- Citation: Di Wu, Fangwen Mu, Lin Shi, et al. "iSMELL: Assembling LLMs with Expert Toolsets for Code Smell Detection and Refactoring." ASE 2024, DOI 10.1145/3691620.3695508. — [ASE 2024 page](https://conf.researchr.org/details/ase-2024/ase-2024-research/108/iSMELL-Assembling-LLMs-with-Expert-Toolsets-for-Code-Smell-Detection-and-Refactoring); [PDF](https://kui-liu.github.io/papers/2024-wu-ismell.pdf)
- Approach: a Mixture-of-Experts selects among 7 expert smell-detection toolsets, and their output goes into the LLM prompt to guide refactoring. It covers three smells: Refused Bequest, God Class and Feature Envy. Feature Envy corresponds to the Move Method motivation. Language: Java (per a secondary source). — [ASE 2024 page](https://conf.researchr.org/details/ase-2024/ase-2024-research/108/iSMELL-Assembling-LLMs-with-Expert-Toolsets-for-Code-Smell-Detection-and-Refactoring) [search summary]
- Numbers: detection F1 averages 75.17%, which is +35.05 points over LLM baselines. Refactoring quality is reported as improved on metrics and in human evaluation. The LLM used was not captured. — [ASE 2024 page](https://conf.researchr.org/details/ase-2024/ase-2024-research/108/iSMELL-Assembling-LLMs-with-Expert-Toolsets-for-Code-Smell-Detection-and-Refactoring) [search summary]

**Shirafuji et al.**
- Citation: Atsushi Shirafuji, Yusuke Oda, Jun Suzuki, Makoto Morishita, Yutaka Watanobe. "Refactoring Programs Using Large Language Models with Few-Shot Examples." APSEC 2023, pp. 151–160, DOI 10.1109/APSEC60848.2023.00025. arXiv:2311.11690. — [arXiv](https://arxiv.org/abs/2311.11690v1)
- Approach: GPT-3.5 simplifies user-written Python programs (competitive-programming style). Few-shot examples are chosen per problem based on one-shot performance. — [arXiv](https://arxiv.org/abs/2311.11690v1) [search summary]
- Numbers: with 10 candidates per program (a Best-of-N-style setup), 95.68% of programs could be refactored. After filtering, average cyclomatic complexity fell 17.35% and average line count fell 25.84%. Limitation: unwanted changes such as deleted or translated comments. — [arXiv](https://arxiv.org/abs/2311.11690v1) [search summary]

**Cordeiro et al.**
- Citation: Jonathan Cordeiro, Shayan Noei, Ying Zou. "An Empirical Study on the Code Refactoring Capability of Large Language Models." arXiv:2411.02320 (Nov 2024). — [arXiv](https://arxiv.org/abs/2411.02320)
- Setup: StarCoder2 on 30 Java projects outside its training data, with 5,194 refactoring commits. Smells were measured with DesigniteJava 2.5.2 (46 smell types). — [arXiv](https://arxiv.org/abs/2411.02320) [search summary]
- Numbers: StarCoder2 reduced code smells by 20.1% more than developers. Among outputs that passed unit tests, smell reduction was 44.36% for the LLM vs 24.27% for developers. The LLM did better on systematic smells (Long Statement, Magic Number). Developers did better on context-dependent design smells (Broken Modularization, Deficient Encapsulation). One-shot prompting raised the unit-test pass rate by 6.15% and smell reduction by 3.52%. — [arXiv](https://arxiv.org/abs/2411.02320) [search summary]

**RefAgent**
- Citation: Khouloud Oueslati, Maxime Lamothe, Foutse Khomh. "RefAgent: A Multi-agent LLM-based Framework for Automatic Software Refactoring." arXiv:2511.03153 (v2 Mar 2026). ICSE 2026 Research Track. — [arXiv](https://arxiv.org/abs/2511.03153v1); [ICSE 2026 page](https://conf.researchr.org/details/icse-2026/icse-2026-research-track/111/RefAgent-A-Multi-agent-LLM-based-Framework-for-Automatic-Software-Refactoring)
- Approach: four agents. A Planner finds opportunities, a Generator applies them, a Compiler agent fixes build errors, and a Tester agent runs existing and EvoSuite tests. Compiler and test feedback plus self-reflection loop for up to 20 iterations. Java, 8 OSS projects. — [arXiv](https://arxiv.org/abs/2511.03153v1) [search summary]
- Numbers: median unit-test pass rate 90%, median smell reduction 52.5%, median reusability +8.6%. Opportunity F1 is about 79% against developers and 72.7% against a search-based tool. Compared with a single-agent approach: +64.7% median test pass rate and +40.1% median compilation success. — [arXiv](https://arxiv.org/abs/2511.03153v1) [search summary]

### Inferences
- RefAgent's compiler and tester agents with 20 iterations, and MANTRA's repair agent with 20 attempts, are the state-of-the-art form of the CFL baseline. ReStep can argue that its deterministic execution makes most repair iterations unnecessary.
- Shirafuji et al. is an early example of sampling plus filtering (10 candidates), which corresponds to ReStep's Best-of-N baseline.

### Gaps
- LLM used by iSMELL and by RefAgent: not captured. Per-type numbers and absolute compile rates for RefAgent: not verified against the PDF.
- I did not cover other LLM Extract Method studies beyond EM-Assist and MANTRA. I also did not find a paper named "ECO" for refactoring; the name may refer to an efficiency-optimization paper. Unverified, so it is left out.

---

## Q5. Empirical studies of agentic refactoring in real PRs (Claude Code, Codex, Cursor, etc.)

### Takeaway
Studies of the AIDev dataset show that coding agents do refactor often. Their refactorings, however, are mostly low-level: renames, type changes and annotations, rather than design-level moves like Move Method. Quality gains are small. This motivates targeted tools for structural refactorings.

### Cited Findings
- Kosei Horikawa, Hao Li, Yutaro Kashiwa, Bram Adams, Hajimu Iida, Ahmed E. Hassan. "Agentic Refactoring: An Empirical Study of AI Coding Agents." arXiv:2511.04824, accepted to ACM TOSEM. AIDev dataset, Java. — [arXiv abs](https://arxiv.org/abs/2511.04824)
  - 51,412 refactoring instances across 12,256 PRs and 14,998 commits. Agents explicitly targeted refactoring in 26.1% of commits. The detailed analysis covers 3,907 commits and 32,611 instances. — [arXiv abs](https://arxiv.org/abs/2511.04824)
  - Low-level, consistency-oriented edits are 27.6% of agentic refactorings vs 24.4% for humans. The top operations are Rename Variable (7.6%) and Change Variable Type (6.8%). Stated motivations: maintainability 52.5%, readability 28.1%. Structural metrics improved slightly but significantly, mostly for medium-level changes. — [arXiv abs](https://arxiv.org/abs/2511.04824)
  - Conflict: a search snippet of v1 reported "15,451 refactorings." The current abstract says 51,412. Use the abstract number.
- Lukas Ottenhof, Daniel Penner, Abram Hindle, Thibaud Lutellier. "How do Agents Refactor: An Empirical Study." MSR 2026. arXiv:2601.20160. — [arXiv abs](https://arxiv.org/abs/2601.20160)
  - Covers Claude Code, GitHub Copilot, Cursor, Devin and OpenAI Codex. Java refactoring PRs, 86 projects per group (agent vs developer), analyzed with RefactoringMiner and DesigniteJava 3.0. The five most common agent refactoring types are annotation-related. Cursor is the only agent with a statistically significant increase in smells. — [arXiv abs](https://arxiv.org/abs/2601.20160)
- A May 2026 study of Python refactoring PRs in AIDev (arXiv:2605.21453) reports that many agentic refactoring PRs are merged, including some that introduce lint and security issues. — [arXiv html](https://arxiv.org/html/2605.21453v1) [search summary; authors and numbers not verified]

### Inferences
- Agents rarely perform Move Method on their own initiative. ReStep's focus on a design-level refactoring with low LLM involvement fills a gap that general agents leave open.

### Gaps
- Per-agent breakdowns and the share of Move-type refactorings in these studies: not extracted.

---

## Q6. Self-repair / compiler-feedback loops and Best-of-N sampling: effectiveness and cost

### Takeaway
The evidence is mixed. Self-Debugging reports gains of up to 12% and sample efficiency that matches more than 10× sampling. Olausson et al. (ICLR 2024) show that once compute cost is counted, self-repair often does no better than i.i.d. sampling (Best-of-N), especially at small budgets, and that feedback quality is the bottleneck. This supports ReStep's choice to compare against both CFL and Best-of-N, and to report cost.

### Cited Findings
- Theo X. Olausson, Jeevana Priya Inala, Chenglong Wang, Jianfeng Gao, Armando Solar-Lezama. "Is Self-Repair a Silver Bullet for Code Generation?" ICLR 2024. arXiv:2306.09896. Models: Code Llama, GPT-3.5, GPT-4. Benchmarks: HumanEval, APPS. — [ICLR proceedings](https://proceedings.iclr.cc/paper_files/paper/2024/hash/9ddc141bdbf9d1db510cefff56c586ad-Abstract-Conference.html); [arXiv](https://arxiv.org/abs/2306.09896)
  - Finding: "when the cost of repair is taken into account, we find several instances in which pass rates are higher or equally high with i.i.d. sampling (without repair), especially when the budget is small." Gains are modest and uneven across subsets. Self-repair is bottlenecked by feedback quality, and a stronger feedback model gives substantially larger gains. Human feedback on GPT-4 shows models remain far from human-level debugging. Code: github.com/theoxo/self-repair. — [arXiv](https://arxiv.org/pdf/2306.09896) [search summary]
- Xinyun Chen, Maxwell Lin, Nathanael Schärli, Denny Zhou. "Teaching Large Language Models to Self-Debug." arXiv:2304.05128 (Apr 2023, v2 Oct 2023). Published at ICLR 2024 to my knowledge; this was not confirmed on the abs page, so it is unverified. — [arXiv abs](https://arxiv.org/abs/2304.05128)
  - Spider (no unit tests): +2–3% overall, +9% on the hardest problems. TransCoder and MBPP (with unit tests): up to +12% accuracy. It can "match or outperform baseline models that generate more than 10× candidate programs." — [arXiv abs](https://arxiv.org/abs/2304.05128)

### Inferences
- In refactoring, compiler feedback is cheap and precise. Even so, MANTRA's ablation (−50.7% without repair) and RefAgent (+40.1% compile vs single agent) show that loops help LLM-generated code. ReStep's argument should be framed as "deterministic execution removes the need for loops for the transformation part." It should not claim loops are useless.
- If ReStep's CFL baseline uses more tokens than Best-of-N for similar gains, that matches Olausson et al.'s cost-normalized finding.

### Gaps
- Exact pass@k numbers from Olausson et al. were not extracted, and the papers report no refactoring-specific cost-normalized comparison. ReStep appears to be the first to make one on SWE-Refactor (an inference, not verified).
- Other 2024–2026 refactoring-specific cost analyses were not found within this search budget.

# Computing and explaining "what is settled" in a SAT-encoded world: backbones, entailment, counting, minimal explanations, MaxSAT/MCS, proof certificates, step-wise explanations (2024–2026 focus)

Conventions: newest first within each list. [PR] = peer-reviewed; [Pre] = preprint or not yet peer-reviewed; [Talk] = conference programme entry whose proceedings status I could not confirm. "Implication:" lines say what the result would change in the benchmark (hidden S×R×T world, x(person, place, step) variables, fragment clauses, Glucose 4 via PySAT, RC2 lying-witness stage, planned "with solver" arm). Lines marked "(inference)" are my reasoning, not a claim from a source.

---

## 1. Backbone computation and entailment checking (algorithms, tools, theory of backbone size)

### Takeaway
Backbone extraction is now a commodity: CadiBack (built on CaDiCaL) is the strongest dedicated tool, and PySAT itself (1.9.x) ships `bbscan` with the six classic Janota–Lynce–Marques-Silva algorithms and a `focus_on` option. That lets the benchmark compute *every* settled x(p,r,t) literal (and every settled statement) in one pass, not just the 12 statements and the culprit. I found no 2024–2026 rigorous theory on backbone size for planted or structured instances. The usable theory is older statistical-physics and random-CSP work on frozen variables.

### Cited Findings
- [Talk, SAT 2026] "Backtrackable Inprocessing" (Nadel) lets inprocessing (subsumption, self-subsuming resolution, bounded variable elimination) run at any decision level during *incremental* solving. It is implemented in the Island solver. — [FLoC 2026 SAT programme](https://program.floc26.org/SAT-2026-07-20)
  - Implication: the benchmark issues thousands of assumption-based entailment queries against one growing formula. Incremental solvers that keep inprocessing switched on are where the speed-ups for this workload are going. Glucose 4 does no such inprocessing under assumptions.
- [PR, SAT 2026] "CaDiCaL 3.0" (Pollitt et al.) is listed in Froleyks' publication list. I did not retrieve its contents. — [froleyks.de publications](https://froleyks.de/publications/)
- [PhD thesis, JKU Linz, 2025] Froleyks, *Deep Integration of SAT Solving and Model Checking*. It covers CaDiCaL 2.0 clause assumptions and CadiBack, and it presents a **polynomial-time backbone extraction algorithm evaluated as a preprocessor for CadiBack**. It also uses backbones to sharpen ternary simulation. — [froleyks.de publications](https://froleyks.de/publications/); [thesis PDF](https://froleyks.de/assets/pdf/Deep%20integration%20of%20SAT%20solving%20and%20model%20checking.pdf)
  - Implication: cheap polynomial backbone approximations (e.g. unit propagation / binary-implication-graph reasoning) are a natural "lower tier" of settledness. Facts settled by propagation alone are "easy-settled". Facts that need full SAT reasoning are "hard-settled". This gives a principled 2-level difficulty label per settled fact.
- [PR, SAT 2024] Ignatiev, Tan, Karamanos, "Towards Universally Accessible SAT Technology" (LIPIcs SAT.2024.16). It describes PySAT's current architecture: arbitrary Boolean formula manipulation, CNF preprocessing, and external user-defined propagators. — [DOI 10.4230/LIPIcs.SAT.2024.16](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.SAT.2024.16)
- [Tool docs, PySAT 1.9.dev23] PySAT's `examples` package now includes **`bbscan`** (backbone computation), plus `musx` (deletion MUS), `optux` (optimal/smallest MUS enumeration), `lbx` and `mcsls` (MCS enumeration), `hitman` (min/minimal hitting sets), `rc2`, `fm`, `lsu`, `models` (model enumeration) and `primer` (prime enumeration). An `allies` package wraps **ApproxMC** and **UniGen**. — [PySAT docs](https://pysathq.github.io/docs/html/)
- [Tool docs] `bbscan` implements six algorithms from Janota, Lynce and Marques-Silva (AI Communications 28(2), 2015): `enum`, `iter` (one test per variable, the default), `compl`, `chunk`, `core` and `corechunk`. It has a `rotate` filter for rotatable literals and `chunk_size`, and **`focus_on`, which restricts the computation to a list of literals of interest** and "can be faster than computing the full backbone". It raises `ValueError` on UNSAT input. — [PySAT bbscan](https://pysathq.github.io/docs/html/api/examples/bbscan.html)
  - Implication: a drop-in replacement for the current per-statement pairs of SAT calls. `focus_on` = {culprit literals} ∪ {12 statement literals, after Tseitin-reifying each statement} gives the culprit set and the statement status in one chunked/core-based run on the same Glucose oracle. `focus_on` = all x(p,r,t) gives the full "settled map" of the world, from which new metrics follow (fraction of world settled, settled-cells per person/step).
- [PR, SAT 2023; pre-2024 but still the reference tool] Biere, Froleyks, Wang, "CadiBack: Extracting Backbones with CaDiCaL" (LIPIcs SAT.2023.3). It uses CaDiCaL's transparent inprocessing, single-clause assumptions and improved watch-based model rotation, and it **solves 60% more instances than MiniBones**. Code: github.com/arminbiere/cadiback. — [CadiBack paper](https://drops.dagstuhl.de/storage/00lipics/lipics-vol271-sat2023/LIPIcs.SAT.2023.3/LIPIcs.SAT.2023.3.pdf); [froleyks.de](https://froleyks.de/publications/)
  - Implication: an independent second backbone engine (different solver, different algorithm) to cross-check the Glucose/PySAT ground truth. Disagreement on any literal flags a pipeline bug.
- [PR, FMCAD 2023] "BIG Backbones" (Froleyks, Yu, Biere) works on backbones via the binary implication graph. I found no abstract details. — [froleyks.de publications](https://froleyks.de/publications/)
- [Venue not verified] "Native Backbone Extraction for Pseudo-Boolean Optimization" compares native PB backbone extraction with SAT translation and cites CadiBack as the SAT-side extractor. It notes backbone extraction is co-NP-hard. — [PDF](https://hochbaum.ieor.berkeley.edu/html/pub/Native_Backbone_Extraction_for_Pseudo_Boolean_Optimization.pdf)
  - Implication: exactly-one and movement constraints are naturally PB/cardinality constraints. If the encoding moves to PB, backbones can still be extracted natively.
- Theory (older, random/planted): Molloy and Restrepo determined the exact *freezing* threshold for a family of random Boolean CSPs (rigorous for large k). Above it, almost all solution clusters contain frozen variables. — [Molloy–Restrepo](https://www.cs.toronto.edu/~molloy/webpapers/boolfreezechop.pdf). Krzakala et al. note that naive planting yields atypical instances and propose "quiet planting". They also observe that random K-SAT with frozen variables is hard to generate at large N. — [arXiv 1203.5521](https://ar5iv.labs.arxiv.org/html/1203.5521). Earlier freezing analysis: Semerjian, [arXiv 0705.2147](https://arxiv.org/pdf/0705.2147).
  - Implication: the theory is about *uniform random* k-SAT and gives no usable predictor for structured spatio-temporal worlds. Backbone growth along the fragment stream has to be measured empirically. That measurement is itself a publishable characterization of the item generator.

### Inferences
- (inference) **Monotonicity along the fragment stream.** Adding fragment clauses only removes models. So while the prefix formula stays SAT, backbone(prefix k) ⊆ backbone(prefix k+1), possible-culprit sets shrink monotonically, and an "entailed" status never reverts to "open". Three consequences follow:
  1. The "first prefix with unique culprit" can be found by binary search (O(log n) SAT batches instead of n).
  2. Backbone literals found at prefix k can be passed as known units to later prefixes.
  3. A model's answers can be checked for *monotone consistency*: a model that marks a fact settled at prefix k but open at k+1 is incoherent regardless of ground truth.

  This fails once lying witnesses make the stream UNSAT. There, settledness must be defined relative to the MaxSAT-repaired formula (see §4).
- (inference) **Entailment under assumptions = backbone under assumptions.** "Is statement q settled if we trust only witnesses W?" is a backbone query with selector assumptions. Under the selector-literal design (one soft selector per witness), bbscan or iterative SAT with assumptions answers it without re-encoding.
- (inference) The full settled map enables graded, rather than binary, measures of "knowing what is settled". Examples: precision/recall of the model's claimed-settled set against the true backbone over all cells; and a calibration curve of model confidence versus the true settled status.

### Gaps
- I found no 2024–2026 rigorous or empirical results on backbone size for *planted* instances or for grid/temporal (planning-like) encodings. One search snippet claimed that dense planted instances have a unique solution once density is Ω(log n), but I could not trace it to a primary source, so I omit it.
- I did not retrieve the CaDiCaL 3.0 (SAT 2026) or "BIG Backbones" contents. I could not confirm whether either has new backbone-under-assumptions features.

---

## 2. Exact and approximate model counting (#SAT, projected counting, d-DNNF/SDD, hashing): reporting exact counts of consistent worlds and per-culprit counts

### Takeaway
Exact counting is practical with **Ganak 2** (CAV 2025), **d4** (d-DNNF compiler) and newer entrants (Cara, TiDiDi, gpmc). Over the past six years the competition named Ganak "most competitive" and d4 "most robust". Hashing-based ApproxMC (bundled with PySAT) gives (ε,δ) guarantees and now has a **formally certified** variant. Knowledge compilation (d4 → d-DNNF, queried with a library such as `decdnnf_rs`) is the right architecture for *many* conditional counts per formula: per-culprit, per-statement and per-prefix posteriors. CPOG gives a Lean-verified checker for those counts.

### Cited Findings
- [PR competition report/slides, SAT 2026 @ FLoC Lisbon] **Model Counting Competition 2026** (7th edition; Hecher, Fichte, Shaw). The setup:
  - Tracks: MC; MC with a 120 s budget; weighted MC; projected MC; projected weighted MC; algebraic MC with complex weights.
  - Limits: 1 h and 32 GB per instance; 200 instances, half public and half private.
  - Rankings by precision class: arbitrary precision (0% error), 0.1% error, 0.8 approximation factor, and heuristic (20% error).

  The results:
  - Track 1 (MC), instances solved: CoinCount 77 (heuristic; "approximate anytime solver, ranked in the heuristic category, due to missing guarantees"), Ganak-approx 68, d4 63, Ganak 62, Cara 59, gpmc 57, TiDiDi 56.
  - Track 3 (projected MC): CoinCount 83, Ganak-approx 83, **Ganak 61, d4 52**, TiDiDi 49, gpmc 45.
  - FLoC medals: Ganak was "Most Competitive Solver over the Last 6 Years" and D4 "Most Robust Solver over the Last 6 Years".

  — [MC 2026 results (PDF)](https://mccompetition.org/assets/files/2026/MC2026_awards.pdf)
  - Implication: for exact per-culprit counts, run **Ganak** (strongest exact projected counter) and **d4** (compiles to a reusable d-DNNF), and cross-check one against the other. Ganak-approx and ApproxMC cover items where exact counting times out. CoinCount has no guarantees, so it should not be used for ground truth.
- [Talk, SAT 2026] **`decdnnf_rs`** (Lagniez, Lonca, CRIL) is a library for queries on d-DNNF circuits: satisfiability, model counting, disjoint model enumeration, direct access and uniform sampling, **with implicit conditioning**. — [FLoC 2026 SAT programme](https://program.floc26.org/SAT-2026-07-20)
  - Implication: compile each item's formula once with d4, then answer every conditional query by conditioning on that one circuit, each in time linear in circuit size: #worlds with culprit = p for every p, P(statement_i true), and backbone literals (a literal is in the backbone iff conditioning on its negation gives count 0). The benchmark gets the **exact posterior over culprits** (under a uniform prior over consistent accounts) and exact per-statement probabilities. A model's stated uncertainty can then be scored with log-loss or Brier against that posterior, not just against settled/open labels.
- [Talk, SAT 2026] "Proof Systems Based on Structured Circuits" (Micun, Berkholz) studies proof systems whose lines are SDDs or d-SDNNFs. — [FLoC 2026 SAT programme](https://program.floc26.org/SAT-2026-07-20)
- [Talk, Pragmatics of SAT 2026] "Formalization of Component-Based Projected Model Counting" (Ito, Hashimoto, Sakai, Nabeshima; the gpmc authors) and "Extending CDCL-based Model Enumeration with Weights" (Spallitta, Vardi). — [PoS 2026](http://www.pragmaticsofsat.org/2026/)
- [PR, CAV 2025] Soos and Meel, "Engineering an Efficient Probabilistic Exact Model Counter" (**Ganak 2**; LNCS pp. 72–91). It brings three innovations: residual-formula handling with SAT techniques, a dual independent-set framework (separate sets for SAT eligibility and decisions), and chronological backtracking for counting. It solves **1,121 of 1,600** prior-competition instances in 1 h, versus 1,032 for the previous state of the art. — [Meel publication page](https://www.cs.toronto.edu/~meel/publications/b2hd-SM25a.html); [Springer DOI 10.1007/978-3-031-98682-6_5](https://link.springer.com/chapter/10.1007/978-3-031-98682-6_5)
- [PR, JAIR 82 (2025) 2057–2099; arXiv 2501.12906] Bryant, Nawrocki, Avigad, Heule, "Certified Knowledge Compilation with Application to Formally Verified Model Counting" (extends SAT 2023).
  - The pipeline: D4 produces a decision-DNNF, a proof generator emits a **CPOG** (Partitioned-Operation Graph) file proving equivalence to the CNF, and a checker plus ring evaluator **formally verified in Lean 4** compute the count. The authors call this "the first formally verified toolchain for weighted and unweighted model counting".
  - Limits: it currently handles only D4 output and a subclass of algebraic-model-counting properties.

  — [JAIR](https://jair.org/index.php/jair/article/view/15958); [arXiv 2501.12906](https://arxiv.org/abs/2501.12906)
  - Implication: the recorded log2(#consistent accounts), and any per-culprit counts, can be **certified end-to-end** with D4 → CPOG → Lean checker. That is a strong trust story for a benchmark that scores models against posteriors.
- [Pre, arXiv 2504.13842, 2025] Fichte and Hecher, "The Model Counting Competitions 2021–2023". It gives a comprehensive overview with four tracks (MC, weighted, projected, projected-weighted). The competition site lists MC2024 and MC2025 (both at SAT, with five tracks including negative-weight WMC), with their reports "tba". — [arXiv](https://arxiv.org/abs/2504.13842); [MC past iterations](https://mccompetition.org/past_iterations)
- [PR, KR 2024; arXiv 2408.07059] Shaw and Meel, "Model Counting in the Wild". It covers 2,262 benchmarks from 11 application domains and six counters, and performance "varies significantly across application domains". **SharpSAT-TD** was best on non-projected instances (811/1,080). **ApproxMC** was best on projected instances (1,041/1,182). The authors argue for portfolios. — [arXiv](https://arxiv.org/abs/2408.07059); [KR proceedings](https://proceedings.kr.org/2024/71/kr2024-0071-shaw-et-al.pdf)
  - Implication: performance depends on domain, so benchmark-generator instances should be piloted on several counters (SharpSAT-TD, Ganak, d4, ApproxMC) before choosing a ground-truth counter.
- [PR, CAV 2024; arXiv 2406.11414] Tan, Yang, Soos, Myreen, Meel, "Formally Certified Approximate Model Counting" (LNCS 14681, pp. 153–177; DOI 10.1007/978-3-031-65627-9_8).
  - Method: a one-off **Isabelle/HOL proof of ApproxMC's PAC guarantee**, plus per-run proof certificates for the CNF-XOR solver calls.
  - Results: low generation overhead; **84.7% of instances fully certified** within the same time and memory limits as the counter.

  — [arXiv 2406.11414](https://arxiv.org/abs/2406.11414)
  - Implication: for large worlds (S=30, R=12, T=20 gives 7,200 primary variables, and log2 counts are likely in the hundreds early in the stream), exact counting may time out. Certified ApproxMC gives a *trustworthy* (ε,δ) estimate of log2 #accounts and of per-culprit counts (one run per culprit with a unit assumption).
- [PR, ICCAD 2022; arXiv 2110.09026; pre-2024 but essential] Soos and Meel, **Arjun**, computes an *independent support* (variables whose values determine the projection set) via gate recovery plus definability. ApproxMC4 with Arjun counted 576 more of 1,896 benchmarks. — [arXiv 2110.09026](https://arxiv.org/abs/2110.09026)
  - Implication: if exactly-one or movement constraints use auxiliary-variable encodings (sequential counter, ladder, etc.), an unprojected count can over-count worlds whenever the auxiliaries are not functionally determined. Counts must be **projected onto the x(p,r,t) variables** (projected counting in Ganak/d4/ApproxMC), or the encoding should be restricted to one that adds no free auxiliaries. Arjun-style independent-support detection makes projected counting cheap.

### Inferences
- (inference) **Recommended counting architecture:**
  1. Simplify the CNF, keeping x(p,r,t) as the projection set.
  2. Use Ganak 2 for the scalar count, with d4 as a cross-check.
  3. Compile the formula once with d4 and query the circuit (e.g. `decdnnf_rs`) for per-culprit and per-statement counts and for backbones.
  4. Certify the counts on a sample via CPOG.
  5. Fall back to certified ApproxMC with stated (ε,δ) when compilation fails.
- (inference) **New "settledness" measures enabled by counts:**
  1. Exact posterior entropy over culprits, H(culprit | prefix): a continuous version of "culprit unique".
  2. Per-statement probability P(q | prefix): "open" splits into "open but 99% likely" versus "open and 50/50".
  3. Information gain per fragment, Δlog2 #accounts, used to locate decisive fragments.
  4. Scoring of model-reported probabilities with proper scoring rules (log-loss, Brier, ECE) against the exact posterior.

  Note: the posterior requires a declared prior. "Uniform over consistent accounts" is the natural choice but should be stated, since movement constraints make some trajectories combinatorially more numerous.
- (inference) Per-culprit counts can also flag items where the culprit is *nearly* unique (e.g. 99.9% of accounts agree). Those are prime cases for testing whether models over-claim settledness.

### Gaps
- I could not retrieve the MC 2024 or MC 2025 winners (PDF links only) or the 2025 report (listed as "tba").
- I did not confirm whether Ganak 2's abstract-level description covers projected/weighted counting. The MC 2026 results do show Ganak competing in the projected and weighted tracks.
- A VeriPB-based proof-logging paper for **projected enumeration and projected model counting** (McCreesh, Nordström, Oertel, Tan) is listed as "in review" in Oertel's PhD thesis. Its publication status is unconfirmed. — [Oertel PhD thesis](https://jakobnordstrom.se/docs/publications/AO_PhDthesis.pdf)
- I did not check whether `decdnnf_rs` appears in the SAT 2026 LIPIcs proceedings or only as a talk.

---

## 3. Minimal explanations, abductive explanations, MUS extraction: the smallest set of fragments that entails a fact

### Takeaway
The "minimal settling set" for a fact q is a **group-MUS** of {fragment groups} ∪ {¬q} with the world constraints as hard background. A smallest such set is a **smallest MUS (SMUS)** or an **OCUS** (optimal *constrained* unsatisfiable subset). It is computable with implicit hitting-set dualization: PySAT `optux` or CPMpy `smus`/`optimal_mus`. Formal-XAI theory supplies the vocabulary. Abductive explanations (why) and contrastive explanations (why not) are minimal-hitting-set duals, exactly mirroring MUS/MCS duality. New 2025–2026 work adds MUS enumeration via ASP, MUS counting, branch-and-cut SMUS, and Shapley-style blame attribution from MUS/MCS sets.

### Cited Findings
- [Talk, SAT 2026] "Shapley-Shubik Attribution from Minimal Subsets" (Martínez-Naredo, Mencía, Marques-Silva, Mencía) attributes responsibility for unsatisfiability to individual clauses. It bounds and approximates the Shapley-Shubik index from **partial sets of MUSes and MCSes**. — [FLoC 2026 SAT programme](https://program.floc26.org/SAT-2026-07-20)
  - Implication: a principled **per-witness blame score** for the lying-witnesses stage, beyond the 0/1 "in an optimal removal set". A model's ranking of suspicious witnesses could be scored by rank correlation against the Shapley-Shubik ranking.
- [Talk, SAT 2026] "WhyUnsat: a practical explanation tool" (Nieuwenhuis, Oliveras, Rodríguez Carbonell) explains unsatisfiability at the level of **high-level constraints** using the solver's UNSAT proof. It is anytime and MPI-parallel. — [FLoC 2026 SAT programme](https://program.floc26.org/SAT-2026-07-20)
  - Implication: explanations should be lifted from CNF clauses to *fragments* (group-level), which is the granularity a language model reasons at.
- [Talk, Pragmatics of SAT 2026] "Smallest MUS Extraction via Branch-and-Cut" (Sidorov, van der Linden). Title only; no abstract retrieved. — [PoS 2026](http://www.pragmaticsofsat.org/2026/)
- [PR, ICLP 2025, EPTCS 439 (2026) 18–33; arXiv 2507.03929] Kabir and Meel, "An ASP-Based Framework for MUSes" (**MUS-ASP**). It does online MUS enumeration by translation to answer-set solving, and reports speed-ups for both MUS **enumeration and counting**, especially inside hybrid solvers. — [arXiv 2507.03929](https://arxiv.org/abs/2507.03929)
  - Implication: counting the MUSes for "fact q is entailed" gives a **redundancy measure**. A fact entailed by many disjoint small fragment sets is robustly settled and probably easier. A fact with a single MUS of size 6 is a needle.
- [Pre, arXiv 2406.11873, 2024; published in LNCS (VTSA 2024), DOI 10.1007/978-3-031-75387-9_12] Marques-Silva, "Logic-Based Explainability: Past, Present & Future". It is a survey of formal XAI. Abductive explanations (AXps) answer "why", contrastive explanations (CXps) answer "why not", and **each AXp is a minimal hitting set of the CXps and vice versa**, which mirrors MUS/MCS duality. — [arXiv 2406.11873](https://arxiv.org/abs/2406.11873); [VTSA 2024 slides](https://resources.mpi-inf.mpg.de/departments/rg1/conferences/vtsa24/slides/jms-vtsa24-slides.pdf)
  - Implication: the benchmark can ask for two kinds of justification and score both.
    - "Which reports settle that X is the culprit?" is an AXp, i.e. a group-MUS of fragments ∪ {¬culprit=X}.
    - "Which reports would you need to discard for Y to become possible?" is a CXp, i.e. an MCS of the fragments with respect to culprit=Y.

    Duality gives a consistency check between the two answers.
- [PR, JAIR 78 (2023) 709–746; extends IJCAI 2021; arXiv 2303.11712] Gamba, Bogaerts, Guns, "Efficiently Explaining CSPs with Unsatisfiable Subset Optimization" (**OCUS**).
  - Definition: an OCUS is an unsatisfiable subset that minimizes a cost function subject to a constraint predicate. Its decision problem is Σ2P-complete, the same as SMUS.
  - Algorithm: implicit hitting-set duality between MUSes and MCSes, with incremental reuse across calls.
  - Efficiency: it replaces O(n²) MUS/OUS calls with O(n) OCUS calls when explaining n facts.

  — [arXiv 2303.11712](https://arxiv.org/abs/2303.11712)
- [Tool docs] CPMpy implements `smus` (smallest MUS, i.e. `optimal_mus` with unit weights) and `optimal_mus` (weighted). PySAT ships `optux` (optimal MUS enumeration) and `musx` (deletion-based MUS). — [CPMpy MUS docs](https://cpmpy.readthedocs.io/en/io/api/tools/explain/mus.html); [PySAT docs](https://pysathq.github.io/docs/html/)
  - Implication: SMUS per (item, fact) is implementable in the existing PySAT stack. Weights let you prefer, e.g., fewer *witnesses* over fewer *fragments*, or penalise alibis over sightings.
- [PR, CAV 2021 / AAAI 2021; pre-2024] Bendík and Meel. **CountMUST** reduces MUS counting to projected model counting, and **AMUSIC** is the first approximate MUS counter (no exhaustive enumeration). **CountMSS** counts maximal satisfiable subsets, the complements of MCSes. — [CAV 2021 entry](https://www.cs.toronto.edu/~meel/publications/b2hd-BM21.html); [AAAI 2021 CountMSS](https://ojs.aaai.org/index.php/AAAI/article/view/16481/16288)

### Inferences
- (inference) **Scoring a model's justification J for fact q** needs only a few SAT calls:
  1. Sufficiency: background ∧ fragments(J) ∧ ¬q is UNSAT (one call).
  2. Minimality: for each j ∈ J, dropping j makes it SAT (|J| calls).
  3. Optimality ratio: |J| / |SMUS|.
  4. Hallucination: J cites fragments that are not in the stream.

  Together these give "sound / sound-but-padded / unsound" justification labels.
- (inference) **Needle-in-haystack stage design.** Generate items where the SMUS for the culprit has a chosen size k and the MUS count is 1. This makes a single decisive chain hidden among irrelevant fragments. The MUS count, or the AMUSIC estimate, certifies that the needle is unique.
- (inference) For the "first prefix where culprit unique", the SMUS of the culprit-uniqueness claim restricted to that prefix says *which* earlier fragments were jointly decisive. That supports "which report settled it?" questions with a checkable answer set.

### Gaps
- I did not retrieve details (algorithms, numbers) for the 2026 SMUS branch-and-cut and Shapley-Shubik works. Both are programme entries only.
- I found no 2024–2026 work that measures human or LLM difficulty as a function of MUS size or MUS count specifically. The closest is the step-wise explanation literature (§6).
- An IJCAI 2025 paper (proceedings/2025/0608) and a 2026 preprint by Stuckey and Marques-Silva on minimum-size explanations for tree ensembles came up in search. I did not verify their content, so they are omitted.

---

## 4. MaxSAT, MCS/diagnosis, hitting-set duality, all-optimal enumeration, uniqueness of the optimum

### Takeaway
The lying-witness stage is textbook Reiter diagnosis. The minimum set of witnesses to remove is a minimum-cardinality MCS over witness selectors, i.e. a minimum hitting set of all witness-level MUSes ("conflicts"). Enumerating all optimal sets by blocking (as the benchmark does with RC2) is the standard approach (e.g. LMHS). Recent MaxSAT progress is mostly solver speed (CASHWMaxSAT, SLS-boosted core-guided, the new Comparator Calculus) and **certified MaxSAT** (§5). I found no recent theory on *uniqueness* of the optimum. Note: the MaxSAT Evaluation 2025 was cancelled; MSE 2026 ran at SAT 2026.

### Cited Findings
- [PR, SAT 2026] Bonacina, Levy, Liberal, "Beyond Core-Guided MaxSAT" (LIPIcs SAT.2026.9). It introduces the **Comparator Calculus**, a proof system modelled on core-guided reasoning, and two solvers: CSimple (core-guided) and CSat (non-core-guided). On industrial MSE 2024 instances, "CSimple performs better than the others (including OLL)". The paper's broader finding is that solver performance depends largely on instance structure. — [DOI 10.4230/LIPIcs.SAT.2026.9](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.SAT.2026.9)
- [Event] MaxSAT Evaluation 2026 is the 20th edition, with results presented at SAT 2026. — [MSE 2026 call](https://groups.google.com/g/constraints/c/Rv7HQ6kzd1o). The only winner claims I found are in a solver team's own slides (Aperture anytime solver), so they are unverified. A November 2026 preprint uses "MSE 2024 (most recent due to cancellation in 2025)". — [arXiv 2611.15091](https://arxiv.org/html/2611.15091)
- [Talk/WIP, PoS 2026] "Aperture: an Anytime, Complete, and Incremental Solver for MaxSAT and Beyond" (Nadel, Slonimski, Strichman) and "Revising the Implicit Hitting Set Solver MaxHS" (Justus, Berg, Schidler, Fleury, Paxian, Biere). — [PoS 2026](http://www.pragmaticsofsat.org/2026/)
  - Implication: *incremental* MaxSAT (Aperture) fits the stream setting. Re-solving the lying-witness problem at each prefix could reuse cores instead of restarting RC2.
- [PR, IJCAI 2025] "An Efficient Core-Guided Solver for Weighted Partial MaxSAT" (**CASHWMaxSAT**). It claims the top two places in the exact weighted category of MSE 2024. — [IJCAI 2025](https://www.ijcai.org/proceedings/2025/295)
- [PR, CP 2025] "SLS-Enhanced Core-Boosted Linear Search for Anytime Maximum Satisfiability" (LIPIcs CP.2025.28) combines stochastic local search with SAT-based search. — [DOI 10.4230/LIPIcs.CP.2025.28](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.CP.2025.28)
- [Pre, arXiv 2512.02898, Dec 2025] "Model-Based Diagnosis with Multiple Observations: A Unified Approach for C Software and Boolean Circuits". It gives a MaxSAT diagnosis-enumeration loop: call MaxSAT, stop when cost exceeds the optimum, otherwise **block each diagnosis**. — [arXiv 2512.02898](https://arxiv.org/abs/2512.02898)
- [Pre, 2025, Univ. Ulm; venue not verified] Welt et al. apply hitting-set duality to explaining unsolvable planning problems. They report it beats subset enumeration, especially on medium-sized correction sets. — [PDF](https://www.uni-ulm.de/fileadmin/website_uni_ulm/iui.inst.090/Publikationen/2025/Welt2025Unsolvable.pdf)
  - Implication: unsolvable planning is structurally close to an inconsistent movement-plus-sighting world. Duality-based correction-set enumeration should scale to the S=30, T=20 items.
- [PR, SAT 2016; pre-2024] LMHS (Saikko, Berg, Järvisalo; implicit-hitting-set MaxSAT). It **enumerates the k best or all optimal solutions** by recording the optimum cost and adding a clause that forbids each found solution. Solutions are distinguished by *the set of satisfied soft clauses*. — [LMHS paper](https://www.cs.helsinki.fi/u/jezberg/papers/SAT2016_Saikko_Berg_Jarvisalo.pdf)
  - Implication: this validates the current RC2 block-and-re-solve approach. Block on the **selector set**, not on the full assignment, otherwise the same liar-set is re-enumerated once per consistent world.
- [PR, SAT 2017 / IJCAI 2018; pre-2024] Core caching for MCS enumeration (Previti, Mencía, Järvisalo) and core-guided MCS/core enumeration (Narodytska et al.). Classic duality: a subset is a MUS iff it is a minimal hitting set of all MCSes. — [SAT 2017](https://www.cs.helsinki.fi/u/mjarvisa/papers/pmjm.sat17.pdf); [IJCAI 2018](https://ijcai.org/proceedings/2018/188.md)
- [Tool docs] PySAT `lbx` (LBX-style MCS enumerator), `mcsls` (CLD-style MCS enumerator) and `hitman` (minimum/minimal hitting sets). — [PySAT docs](https://pysathq.github.io/docs/html/)
  - Implication: alongside the *minimum* liar sets from RC2, enumerate **all subset-minimal MCSes** over witness selectors with `lbx`/`mcsls`. This gives the set of "possible liar coalitions", and the union of all MCSes = every witness that *could* be lying under some minimal repair. That is a richer ground truth for "who might be lying" than optimal-only.
- [PR, AAAI 2017; pre-2024] Fremont, Rabe, Seshia, "Maximum Model Counting" (Max#SAT). It generalizes MaxSAT, with an approximation scheme using polynomially many NP-oracle calls. — [AAAI](https://ojs.aaai.org/index.php/AAAI/article/view/11138)
  - Implication: a principled alternative objective for the lying-witness stage. "Which liar-set removal leaves the *most* consistent worlds?" is a different, likelihood-flavoured notion of best repair, whereas cardinality-minimal is an Occam notion.

### Inferences
- (inference) **Uniqueness test for the optimal liar set.** After RC2 returns optimum k* and liar set L*, add the hard constraint Σ selectors-violated ≤ k* (cardinality encoding) and the blocking clause over L*, then make one more SAT call. UNSAT certifies uniqueness. The number of optimal liar sets, already obtained by blocking enumeration, is a natural **ambiguity score** per item. Items with a unique optimum should be the "graded" ones; multi-optimum items test whether models report the ambiguity.
- (inference) **Settledness under repair.** Once witnesses can lie, "settled" has three readings:
  1. Settled in every optimal repair (cautious / skeptical).
  2. Settled in some optimal repair (brave).
  3. Settled in every *minimal* repair (MCS-based).

  These correspond to the cautious and brave consequences of the MaxSAT optimum. They are computable by intersecting or uniting backbones over the enumerated optimal selector sets, or by one backbone call on F ∧ (cost ≤ k*) for the cautious reading. Reporting all three would separate "the model knows what's settled" from "the model guessed the right liars".
- (inference) Reiter duality supports a cheap explanation for the lying-witness answer. Exhibit a set of k* pairwise-disjoint witness-level conflicts (MUSes): this *proves* at least k* liars are needed (lower-bound certificate). The RC2 model proves k* suffice. That is a human- and LLM-checkable optimality certificate, independent of VeriPB.

### Gaps
- I found no 2024–2026 theoretical results on uniqueness of MaxSAT optima, or on the expected number of optimal solutions for structured instances.
- I did not retrieve the official MSE 2026 rankings, nor any official statement explaining the 2025 cancellation (only the preprint's parenthetical).
- I found no 2024–2026 paper dedicated to *all-optimal-solution enumeration* for MaxSAT beyond the blocking approach.

---

## 5. Proof logging and certified results (DRAT/LRAT, incremental proofs, VeriPB, certified MaxSAT/counting)

### Takeaway
Every ground-truth type in the benchmark can now be certified with existing tools:
- SAT answers: by models.
- Assumption-based UNSAT answers: by **incremental proofs (IDRUP/LIDRUP)**. These were added to **Glucose 4.2.1**, MiniSat, CryptoMiniSat and CaDiCaL (LPAR 2024), or alternatively by plain DRAT/LRAT on re-solved non-incremental queries.
- MaxSAT optima: by **VeriPB** proofs from certified core-guided (RC2-family) and solution-improving solvers, with a formally verified checker (CakePB).
- Exact counts: by **CPOG** (Lean-verified).
- Approximate counts: by **certified ApproxMC** (Isabelle-verified).

### Cited Findings
- [Talk/proceedings, PoS 2026] "Trimming Pseudo-Boolean Proofs" (Adame, Bogaerts, … Nordström, Oertel, …) and "PBLean: Pseudo-Boolean Proof Certificates for Lean 4" (Szeider; arXiv 2602.08692). — [PoS 2026](http://www.pragmaticsofsat.org/2026/); [arXiv 2602.08692](https://arxiv.org/abs/2602.08692)
- [PR, CP 2025] Koops et al., "Practically Feasible Proof Logging for Pseudo-Boolean Optimization" (LIPIcs CP.2025.21). It reports that VeriPB/CakePB proof logging and checking for PB optimization is "now quite close to the level of SAT solving". — [DOI 10.4230/LIPIcs.CP.2025.21](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.CP.2025.21)
- [Doc, SAT Competition 2025] The VeriPB/CakePB documentation says the PB proof format supports "decision, enumeration, and optimization problems, as well as problem reformulations" in one format. — [VeriPB doc](https://satcompetition.github.io/2025/downloads/checkers/veripb.pdf)
- [PR, TACAS 2025] Jabs, Berg, Bogaerts, Järvisalo, "Certifying Pareto Optimality in Multi-objective Maximum Satisfiability" (LNCS pp. 108–129; DOI 10.1007/978-3-031-90653-4_6). It is the first VeriPB proof logging for multi-objective MaxSAT. It uses preorders and needs no change to the VeriPB format or checker, with reasonable overhead. — [Crossref](https://api.crossref.org/works/10.1007/978-3-031-90653-4_6)
  - Implication: if the lying-witness stage becomes bi-objective (e.g. fewest liars vs. fewest discarded fragments), Pareto fronts can still be certified.
- [PR, CP 2024] Berg, Bogaerts, Nordström, Oertel, Paxian, Vandesande, "Certifying Without Loss of Generality Reasoning in Solution-Improving Maximum Satisfiability" (LIPIcs CP.2024.4). It is the first proof logging for solution-improving search and produces a certifying **Pacose** that emits VeriPB proofs. — [DOI 10.4230/LIPIcs.CP.2024.4](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.CP.2024.4)
- [PR, LPAR 2024, EPiC vol. 100, pp. 321–340] Fazekas, Pollitt, Fleury, Biere, "Certifying Incremental SAT Solving".
  - Formats: **IDRUP** and the linear, hinted **LIDRUP** (LRAT-style clause IDs and antecedent hints). They record both interactions (input clauses, queries under assumptions) and reasoning. After UNSAT, a `u` step lists the failed assumptions, i.e. the claimed core.
  - Checkers: Idrup-Check and Lidrup-Check (github.com/arminbiere/idrup-check, lidrup-check), which can check online through pipes.
  - Solvers: support was added to CaDiCaL and to "MiniSat 2.2.0, **Glucose 4.2.1**, and CryptoMiniSat 5.11.21". Implementation in MiniSat and Glucose "was straightforward".
  - Results: hints substantially reduce checking time. In BMC experiments "all calls were checked and we did not find any discrepancy". With cvc5 + CaDiCaL piping LIDRUP to the checker, only 21 (1%) fewer SMT problems were solved.

  — [paper PDF](https://cca.informatik.uni-freiburg.de/papers/FazekasPollittFleuryBiere-LPAR24.pdf); [EasyChair](https://easychair.org/publications/paper/TbPs)
  - Implication: **the benchmark's own solver family (Glucose 4) already has an incremental-proof patch.** Every "statement entailed" / "culprit impossible" verdict obtained under assumptions in one incremental session can be certified, including the claimed failed-assumption core. Recording the session as ICNF plus an IDRUP proof and running Idrup-Check makes the whole incremental ground-truth run auditable.
- [PR, CAV 2024] Biere, Faller, Fazekas, Fleury, Froleyks, Pollitt, "**CaDiCaL 2.0**" (LNCS 14681, pp. 133–152). It offers incremental solving without freezing, an online proof-tracer interface, and native **DRAT, FRAT, LRAT and VeriPB** proof output. — [paper](https://cca.informatik.uni-freiburg.de/papers/BiereFallerFazekasFleuryFroleyksPollitt-CAV24.pdf); [CAV 2024 slides](https://kfazekas.github.io/talks/cav2024_talk.pdf); follow-up on in-memory incremental DRUP: [arXiv 2501.02608](https://arxiv.org/abs/2501.02608)
- [PR, IJCAR 2024; arXiv 2404.17316] Ihalainen, Oertel, Tan, Berg, Järvisalo, Myreen, Nordström, "Certified MaxSAT Preprocessing". It uses VeriPB plus formally verified CakePB checking that the original and preprocessed instances have the same optimum. — [arXiv 2404.17316](https://arxiv.org/abs/2404.17316)
- [PR, CADE 2023; pre-2024 but the RC2-relevant result] Berg, Bogaerts, Nordström, Oertel, Vandesande, "Certified Core-Guided MaxSAT Solving". It shows VeriPB can certify core-guided MaxSAT including structure sharing, WCE and hardening, implemented in **CGSS, an extension of RC2**. The companion BNAIC 2023 paper reports the experiments **uncovered two bugs in CGSS and RC2**. — [Springer](https://link.springer.com/chapter/10.1007/978-3-031-38499-8_1); [BNAIC 2023](https://bnaic2023.tudelft.nl/static/media/BNAICBENELEARN_2023_paper_57.3a8f07becf7f1375fe9e.pdf)
  - Implication: RC2 has had real correctness bugs found by proof logging. That is a concrete argument for running the lying-witness ground truth through a certifying core-guided solver (CGSS + VeriPB/CakePB) at least once per released test set.
- Counting certificates: CPOG (JAIR 2025) and certified ApproxMC (CAV 2024). Details are in §2.

### Inferences
- (inference) **Minimal certification plan by ground-truth type:**
  1. *Possible culprit / statement can be true or false*: store a witnessing model and re-check it with an independent clause evaluator (trivial, no proof system needed).
  2. *Culprit impossible / statement entailed*: either (a) Glucose 4.2.1 + IDRUP over the incremental session and Idrup-Check, or (b) re-solve F ∧ assumption-as-unit non-incrementally with CaDiCaL 2.x emitting LRAT and check with a verified LRAT checker. Option (b) is simpler and independent of the PySAT stack.
  3. *Full-account validity*: a model check, no proof needed.
  4. *First unique-culprit prefix k*: models for k−1 showing two culprits, plus UNSAT proofs at k for every other culprit.
  5. *Lying witnesses*: a VeriPB proof from certified CGSS/Pacose for the optimum k*. Each enumerated optimal set is checked by a model, and termination of enumeration by one UNSAT proof (cost ≤ k* ∧ all blocks).
  6. *log2 #accounts*: CPOG for exact counts, certified ApproxMC for approximate ones.
- (inference) Certificates double as explanations. The `u` core in an IDRUP proof is an (unminimised) set of selector assumptions responsible for an UNSAT verdict. Shrinking it to a MUS (§3) gives the justification set.

### Gaps
- I did not confirm whether PySAT's bundled Glucose 4 binding corresponds to Glucose 4.2.1, or whether PySAT exposes IDRUP output. PySAT does expose proofs for some solvers, but the version mapping should be checked locally.
- I found no certified *backbone* extractor as such. A backbone is certified literal-by-literal via UNSAT proofs, which is the inference above.
- I found no 2024–2026 certified *MUS/MCS enumeration* tool.

---

## 6. Explaining solver results to humans and LLMs: step-wise explanation sequences and difficulty measures

### Takeaway
The KU Leuven / VUB line (Bogaerts, Gamba, Guns, Bleukx) gives a principled, propagation-based difficulty scale for puzzle-like items:
- An explicit per-step **cost function**, size-based and weighting clues above implicit constraints.
- Sequence aggregation by max or average.
- **Nested explanations** for hard steps.
- Efficient generation via OCUS (2023), simplification (CP 2023), and, newest, generation from **solver proof logs** (AAAI 2026), extended to **search-heavy problems with nesting depth** as a difficulty signal (CP 2026).

LLM-side evidence (ZebraLogic) shows accuracy collapsing with search-space size and solver conflict counts.

### Cited Findings
- [PR, CP 2026] Bleukx, Stuckey, Guns, "Towards Step-Wise Explanations of Large Search Trees" (short paper; LIPIcs vol. 379, 62:1–62:11; DOI 10.4230/LIPIcs.CP.2026.62).
  - Method: builds explanation sequences from solver **proof logs**. Complex steps are explained by **nested explanations**. The goal is user-level constraints, ideally one constraint per step.
  - Findings: concise user-level explanations are often achievable even when solving needs many search nodes. Open challenges are **deep nesting** and dependence on proof generation.

  — [DOI](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.CP.2026.62)
  - Implication: for items that need search (e.g. S=30, T=20 with alibis interacting over time), **nesting depth** of the step-wise explanation is a principled difficulty label. It measures "how many levels of proof-by-contradiction a reader must hold", which plausibly predicts LLM failure better than raw solver conflicts.
- [PR, AAAI 2026; arXiv 2511.10428] Bleukx, Flippo, Bogaerts, Demirović, Guns, "Using Certifying Constraint Solvers for Generating Step-wise Explanations". It uses an abstract proof framework covering both proofs and step-wise explanations, and converts solver proofs into explanation sequences with trimming and simplification. It "significantly speeds up" generation with quality "similar to the current state of the art". — [arXiv 2511.10428](https://arxiv.org/abs/2511.10428); [AAAI](https://ojs.aaai.org/index.php/AAAI/article/view/38432)
  - Implication: the certification work in §5 (proof logs) can be reused directly to produce human-readable explanation sequences per item. One pipeline then yields both *trust* and *difficulty*.
- [Pre, arXiv 2511.10436, Nov 2025] Foschini, Defresne, Gamba, Bogaerts, Guns, "Preference Elicitation for Step-Wise Explanations in Logic Puzzles". It learns the step-quality objective from pairwise user comparisons with **MACHOP** (Multi-Armed CHOice Perceptron) and dynamic normalisation of multi-scale sub-objectives. It is evaluated on Sudoku and logic-grid puzzles with simulated users plus a real-user validation. — [arXiv 2511.10436](https://arxiv.org/abs/2511.10436)
  - Implication: the step-cost function need not be hand-set. It can be *learned* from human (or LLM) pairwise judgements of which reasoning step is easier, then used to calibrate the difficulty scale.
- [Pre, arXiv 2502.01100, 2025] **ZebraLogic** ("On the Scaling Limits of LLMs for Logical Reasoning"). It has 1,000 logic-grid puzzles over 25 grid sizes. Complexity is measured by **search-space size (N!)^M** and **average Z3 conflicts over 32 runs**. Most models struggle once the search space exceeds about 10^7 or Z3 conflicts exceed about 20. — [arXiv 2502.01100](https://arxiv.org/abs/2502.01100)
  - Implication: a ready-made precedent and baseline. Log2 #accounts (search space after fragments) and solver conflicts should be recorded per item as difficulty covariates. Note that conflicts depend on the solver and are noisy, so average over seeds as ZebraLogic does. Step-cost and nesting measures are less solver-dependent.
- [Repo] CPMpy **XCP-explain**: a tutorial and re-implementation of explainable constraint solving on CPMpy, covering MUS/MCS extraction, step-wise explanations and counterfactual (relaxation) explanations. — [GitHub CPMpy/XCP-explain](https://github.com/CPMpy/XCP-explain)
- [PR, CP 2023] Bleukx, Devriendt, Gamba, Bogaerts, Guns, "Simplifying Step-Wise Explanation Sequences" (LIPIcs CP.2023.11). It uses greedy construction plus two filters that remove redundant steps and unnecessarily complex parts, and significantly simplifies sequences. — [DOI 10.4230/LIPIcs.CP.2023.11](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.CP.2023.11)
- [PR, JAIR 2023] OCUS. Details in §3; it is the efficiency engine for cost-optimal steps. — [arXiv 2303.11712](https://arxiv.org/abs/2303.11712)
- [PR, ECAI 2020 → Artificial Intelligence journal 2021] Bogaerts, Gamba, Claes, Guns, "Step-wise Explanations of Constraint Satisfaction Problems". An explanation step derives new facts N from previously derived facts E (I) and a subset-minimal set of constraints S (C). For logic-grid puzzles the step cost is **f(I, C) = basecost(C) + |I| + |C|**:
  - basecost is 0 for a single implicit (bijectivity/transitivity) constraint;
  - 20 for a combination of implicit constraints with no clue;
  - 20 × (number of clues) otherwise.

  Sequence cost aggregates step costs by max() or average(). The hardest step in their running example cost 28. Average facts used per step was below two. The authors note very hard steps need "suppose…" (proof-by-contradiction) explanations, which motivates nested explanations. — [ECAI 2020 PDF](https://www.bartbogaerts.eu/articles/2020/002-ECAI-Zebra/StepwiseExplanations.pdf); [AIJ framework paper (Semantic Scholar)](https://www.semanticscholar.org/paper/A-framework-for-step-wise-explaining-how-to-solve-Bogaerts-Gamba/2ae350dbf94c8def178d14f4053876c66c37b404)
  - Implication: a directly portable difficulty scale. The benchmark's implicit constraints (exactly-one, movement) play the role of bijectivity/transitivity, and fragments play the role of clues. Per item, record:
    1. The maximum step cost to settle the culprit.
    2. The number of steps.
    3. Whether any step needs nesting.
    4. Whether unit propagation alone settles the culprit (no search).
- [Talk/proceedings, PoS 2026] "SAT-IT: an Online Interactive SAT Tracer" (Bermeo Quito et al.). — [PoS 2026](http://www.pragmaticsofsat.org/2026/)

### Inferences
- (inference) **Proposed composite difficulty profile per item:**
  1. Propagation-settled? (yes/no).
  2. Number of explanation steps to the culprit.
  3. Maximum and mean step cost (Bogaerts-style f with fragments as clues).
  4. Nesting depth (CP 2026).
  5. SMUS size of the culprit-uniqueness claim (§3).
  6. Number of MUSes (redundancy).
  7. Log2 #accounts at the decisive prefix (§2).
  8. Mean CDCL conflicts over seeds (ZebraLogic-style).

  Regressing LLM accuracy on these would show which *kind* of difficulty models fail on (needle size vs. chain length vs. nesting).
- (inference) **"With solver" arm.** Step-wise explanations give a natural *partial-credit* check. If the model translates reports into clauses for the solve tool, its translation can be diffed fragment-by-fragment against the gold CNF. The gold step-wise explanation then shows which mistranslated fragments were *on the critical path* (appearing in the explanation or SMUS) versus harmless.
- (inference) Explanations from proof logs (AAAI 2026) mean the certification pipeline in §5 and the difficulty pipeline here can share one solver run per item.

### Gaps
- I found no study that validates step-cost or nesting measures against *LLM* (as opposed to human or simulated-user) difficulty. That validation is an open opportunity the benchmark could fill.
- I did not retrieve the exact sub-objectives used by MACHOP, or quantitative speed-ups in the AAAI 2026 paper (the abstract gives none).
- ZebraLogic's venue was not verified here, so it is cited as an arXiv preprint.

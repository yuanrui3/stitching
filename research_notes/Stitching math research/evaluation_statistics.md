# Statistics for evaluating LLMs on small, structured, clustered benchmarks (2024–2026)

Scope note: notes compiled 2026-11-18. Newest work first within each list; classical results appear only as short background with the key formula. "Peer-reviewed" means a conference or journal version exists; "preprint" means arXiv only as far as I could verify. Design numbers below use the benchmark's own layout. Stage 1 has about 1,440 items per model (30 worlds x 3 widths x 8 offsets x 2 renderings, so 48 items per world). Stage 2 has 480 items per model (40 worlds, 12 items per world, 10 worlds per size). Stage 3 has 540 items per model (30 worlds, 18 items per world). Unless stated otherwise, worked numbers use alpha = 0.05 two-sided and 80% power, so (z_{a/2}+z_b)^2 = (1.960+0.842)^2 = 7.85. I computed them myself (scipy). They are not taken from the papers.

## 1. Error bars for LLM evals: clustered SEs, paired differences, bootstrap failure, intervals near 0%/100%

### Takeaway
Recent work agrees on three points. (a) Naive i.i.d. SEs are too small when items share a source; for passage-clustered benchmarks they can be more than 3x too small. (b) Model comparisons should be paired on the same items. (c) With fewer than a few hundred items, or with accuracy near 0 or 1, CLT and bootstrap intervals under-cover; Wilson or Beta-posterior intervals should be used instead. For clustered data, only a hierarchical Bayesian (Beta-Binomial) model reached nominal coverage in simulation. A cluster bootstrap over 30 worlds is therefore acceptable as a sensitivity check, but not as the primary interval for near-ceiling cells or for Stage 2's 10-world size cells.

### Cited Findings
- **Bowyer, Aitchison & Ivanova, "Position: Don't Use the CLT in LLM Evals With Fewer Than a Few Hundred Datapoints", ICML 2025 (Spotlight Position Paper; peer-reviewed position track), arXiv:2503.01747.** CLT-based error bars "usually" underestimate uncertainty on small benchmarks. At N=100, nominal 95% CLT intervals reached only about 92.5% coverage, from simulations at N = 3, 10, 30 and 100. When every answer is right (or wrong), the CLT SE is zero and the interval collapses. CLT intervals can also extend outside [0,1] when p̂ or 1−p̂ is below 1/(1+N/z²). Bootstrap intervals also under-cover. — [arXiv abstract](https://arxiv.org/abs/2503.01747); [full text](https://arxiv.org/html/2503.01747)
  - For a single accuracy they recommend the Wilson score interval or a Bayesian Beta(1+S, 1+N−S) posterior under a uniform prior. Clopper–Pearson is valid but "overly conservative". — [full text](https://arxiv.org/html/2503.01747)
  - For clustered questions they recommend a hierarchical Beta-Binomial with a concentration parameter d, priors Beta(1,1) on θ and Gamma(1,1) on d, fitted by importance sampling with K=10,000 prior draws (code in their Appendix E.1). They report that Miller-style clustered CLT SEs "still fail at small N", that they know of "no readily available frequentist method" for this case, and that only the clustered Bayesian method hit target coverage across sample sizes. — [full text](https://arxiv.org/html/2503.01747)
  - For paired comparisons (same questions, two models), the paired CLT interval severely under-performs at small N. Recommended: paired Bayes via importance sampling, which gives narrower intervals, or as an easier fallback, unpaired Bayes. Bayes also gives P(θ_A > θ_B) directly. For metrics such as F1, bootstrap intervals systematically under-cover while Bayesian ones track nominal coverage. — [full text](https://arxiv.org/html/2503.01747); Python library: [github.com/sambowyer/bayes_evals](https://github.com/sambowyer/bayes_evals)
  - Implication: make the primary interval for every cell a world-clustered Beta-Binomial posterior, i.e. Bowyer's clustered model with worlds as clusters. In that model the implied ICC is ρ = 1/(1+d). Keep the cluster bootstrap only as a sensitivity analysis. Use paired Bayes for model-vs-model and alone-vs-solver contrasts, because every model and arm sees the same items.
  - Implication: worked boundary numbers (95%), naive i.i.d. Wilson vs effective-n Wilson:
    - 475/480 correct: Wilson [0.976, 0.996]; Clopper–Pearson [0.976, 0.997]; Beta(1,1) posterior [0.976, 0.995].
    - The same 99.0% with design effect 3 (n_eff = 160): Wilson [0.959, 0.997]. Clustering roughly doubles the downside width.
    - 480/480: Wilson lower bound 0.992; Clopper–Pearson lower bound 0.025^(1/480) = 0.9923.
    - 120/120 (one Stage 2 size cell): Wilson lower bound 0.969.
    - At the world level, "30 of 30 worlds perfect" only bounds the share of perfect worlds below by 0.025^(1/30) = 0.884, and "10 of 10" by 0.025^(1/10) = 0.69.
    - A cluster bootstrap on a 100% cell returns the degenerate interval [1, 1].
    - Report these near-ceiling cells with a Bayesian interval, which needs a prior on d because the ICC cannot be estimated from a cell with no failures. At minimum, also report the Wilson interval at n_eff.

- **Luettgau, Coppock, Dubois, Summerfield & Ududec, "HiBayES: A Hierarchical Bayesian Modeling Framework for AI Evaluation Statistics", arXiv:2505.05602 (preprint, v3 July 2025; UK AI Security Institute).** The framework is built on generalized linear models, Bayesian data analysis and formal model comparison. It targets nested data (responses within items within runs) that t-tests ignore, and it supports inference with fewer than 20 data points per evaluation. In a two-LLM comparison across subdomains, HiBayES found no meaningful difference where t-tests had flagged one. A beta software package is provided. — [arXiv](https://arxiv.org/abs/2505.05602); [AISI write-up](https://www.aisi.gov.uk/blog/hibayes-improving-llm-evaluation-with-hierarchical-bayesian-modelling)
  - Implication: fit one multilevel logistic model per stage instead of many per-cell intervals. For example: `correct ~ model*arm*(width + offset + rendering) + (1 | world) + (1 | world:item)`. Read cell estimates and contrasts off its posterior. The world random effect is the "cluster", and the same model gives paired model/arm contrasts.

- **Miller, "Adding Error Bars to Evals: A Statistical Approach to Language Model Evaluations", arXiv:2411.00640 (preprint, Nov 2024; stat.AP).** — [arXiv](https://arxiv.org/abs/2411.00640); [full text](https://arxiv.org/html/2411.00640v1)
  - CLT SE: SE = sqrt( (1/(n−1)) Σ(s_i − s̄)² / n ); for binary scores sqrt(p̂(1−p̂)/n).
  - Clustered SE: SE_clustered = ( SE_CLT² + (1/n²) Σ_c Σ_i Σ_{j≠i} (s_{i,c} − s̄)(s_{j,c} − s̄) )^{1/2}.
  - On real data the clustered SE is about 3.05x the naive SE on DROP, 1.88x on MGSM and 1.10x on RACE-H: "clustered standard errors can be over 3X larger than naive standard errors."
  - Paired difference: SE_{A−B} = sqrt( SE_A² + SE_B² − 2·SE_A·SE_B·Corr(s_A, s_B) ). With correlation 0.5 in his example, variance falls by one third.
  - Resampling K answers per question divides within-question variance by K. In his example K = 2, 4, 6 cut variance by 1/3, 1/2 and 5/9, with a ceiling of 2/3. He advises against lowering temperature to reduce variance.
  - Power: n = (z_{a/2}+z_b)² (ω² + σ_A²/K_A + σ_B²/K_B) / δ². His example (ω² = 1/9, δ = 0.03) needs about 969 questions. In another example, K = 1 → 10 cuts the minimum detectable effect from 13.2% to 7.5% at n = 198.
  - Implication: the Stage 1 world (48 items) and the Stage 3 world (18 items) are much larger clusters than a DROP passage, so expect a design effect of 3–10 (Section 2). Never report item-level i.i.d. SEs. Always report paired differences between models and between arms, since all of them answer the same items.

- **Few-cluster inference (econometrics; background, peer-reviewed).** Whether cluster-robust t-tests are valid depends mainly on the number of clusters G and how homogeneous they are; they can over-reject badly. The wild cluster bootstrap usually helps but can fail. With very few treated clusters, the restricted version severely under-rejects and the unrestricted version over-rejects. — [MacKinnon & Webb, "The wild bootstrap for few (treated) clusters", Econometrics Journal 21(2) 2018](https://ideas.repec.org/a/wly/emjrnl/v21y2018i2p114-135.html); guide: MacKinnon, Nielsen & Webb, "Cluster-robust inference: A guide to empirical practice", J. Econometrics 2023 ([DOI](https://doi.org/10.1016/j.jeconom.2022.04.001); not read in full here).
  - Implication: 30 worlds is a borderline G, and 10 worlds per size (Stage 2) is few. Do not rely on a percentile cluster bootstrap for between-world factors such as size. For a frequentist check, analyse the 10 world-level means per size with a t distribution on (clusters − 1) df.

- **Classical background (peer-reviewed).** Brown, Cai & DasGupta (Statistical Science 2001) showed that the Wald interval p̂ ± z·sqrt(p̂(1−p̂)/n) has erratic, poor coverage even for large n. They recommend Wilson or Jeffreys for small n and Agresti–Coull for larger n. Wilson interval: [p̂ + z²/2n ± z·sqrt(p̂(1−p̂)/n + z²/4n²)] / (1 + z²/n). — [DOI 10.1214/ss/1009213286](https://doi.org/10.1214/ss/1009213286)

### Inferences
- **Effective-sample-size Wilson/Jeffreys.** A cheap frequentist approximation for clustered proportions is to compute n_eff = n / DEFF with DEFF = 1 + (m−1)ρ̂, set x_eff = p̂·n_eff, and use Wilson or Clopper–Pearson on (x_eff, n_eff). This is the survey-statistics device of Korn and Graubard style intervals. Use it as a cross-check on the Bayesian model, not as a replacement.
- **Paired contrasts across arms and models.** The alone-vs-solver contrast and every model-vs-model contrast are within-item. The best simple frequentist analysis is to form per-world mean differences d_w over the world's items and report d̄ ± t_{0.975, W−1}·sd(d_w)/sqrt(W), with W = 30 worlds. This is valid with clustering and needs no bootstrap. Near ceiling, prefer the Bayesian paired model.
- **Clustering within the certainty sheet.** The 12 statements of one sheet are another clustering level, nested in item, nested in world. Average statements within a sheet before any item-level analysis, or add an item random effect.

### Gaps
- I did not read HiBayES's full text, so its exact default priors and model-comparison criterion (e.g., LOO vs WAIC) are not recorded here.
- I did not read the last third of Bowyer et al. (coverage tables for paired Bayes), so its numeric coverage for the clustered and paired cases is not quoted.
- I found no 2024–2026 paper that benchmarks the cluster bootstrap specifically for LLM evals with 10–30 clusters. The few-cluster evidence comes from econometrics (continuous or linear-model settings).

## 2. Power and sample size for clustered binary outcomes; sequential and adaptive designs

### Takeaway
Classical design-effect arithmetic dominates the budget. With 12–48 items per world, even a modest ICC (ρ = 0.1–0.2) cuts the effective sample by a factor of 2–10. Because worlds are procedurally generated and nearly free, while each item costs model calls, the cost-optimal design spreads items over more worlds with fewer items per world. Conditions should still be crossed within world wherever a contrast is of interest, because within-world contrasts cancel the world effect. Anytime-valid sequential methods appeared at NeurIPS 2026 and allow early stopping in settled (e.g., ceiling) cells without inflating error.

### Cited Findings
- **Hsu & Shekhar, "Efficient Sequential Evaluation of Large Language Models", arXiv:2607.17409 (NeurIPS 2026).** The paper estimates a new LLM's accuracy on a fixed question set. It uses earlier LLMs' correctness records to predict item-level correctness, builds anytime-valid confidence sequences (via reverse information projection, plus a testing-by-betting variant) and chooses queries with a max–min rule. Evaluation can stop once the target precision is reached. Caveats: the growth rate degrades when the new model differs a lot from the historical ones, and low sampling probabilities restrict the betting range. Experiments reported are mainly synthetic. — [arXiv](https://arxiv.org/abs/2607.17409); [NeurIPS 2026](https://neurips.cc/virtual/2026/172182)
  - Implication: once one model has run the full Stage 1 grid, its per-item outcomes plus item features (width, offset, log2 #accounts) can serve as the "historical" predictor for the next model. Stop sampling a cell when its confidence sequence is narrower than the decision margin. With only 1–2 prior models the predictor is weak, so expect modest savings. The main gain is the license to stop early in ceiling cells.
- **Zhou, Vossler, Sivaraman, Mai & Feng, "Adaptive auditing of AI systems with anytime-valid guarantees", arXiv:2605.07002 (NeurIPS 2026).** Auditors who choose which cases to annotate and when to stop break classical assumptions, especially with only 10–50 cases. The paper uses Safe Anytime-Valid Inference (testing by betting, e-processes) to get anytime-valid Type-I error control. It reports rigorous conclusions "sometimes with as few as 20 observations". — [arXiv](https://arxiv.org/abs/2605.07002)
  - Implication: if cells are topped up after looking at interim results ("add 10 more worlds where the CI still straddles the threshold"), fixed-n CIs are no longer valid. Use an e-process or confidence sequence for the stopping rule, or pre-register a group-sequential plan with an alpha-spending function.
- **Cho & Sun, "When Should an AI Workflow Release? Always-Valid Inference for Black-Box Generate-Verify Systems", arXiv:2605.12947 (preprint, May 2026).** E-process-based stopping that stays valid under optional stopping. Tangential, since it is about deployment release decisions, but it is further evidence that e-values have become the standard tool for optional stopping in LLM pipelines. — [arXiv](https://arxiv.org/abs/2605.12947)
- **Miller 2024 (above).** Power formula n = (z_{a/2}+z_b)² ω²/δ² for paired comparisons, plus the K-resample variance reduction. — [full text](https://arxiv.org/html/2411.00640v1)
  - Implication (model-vs-model, paired, Stage 2): for binary paired outcomes, Var(d_i) = p_10 + p_01 − (p_10 − p_01)².
    - Discordance 10%, δ = 5 pp: ω² = 0.0975 and n = 7.85 × 0.0975 / 0.0025 ≈ 306 items before clustering. With a design effect of 2 on the differences that is about 612 items, more than the 480 available.
    - Discordance 20%, δ = 5 pp: n ≈ 620 items before clustering.
    - Discordance 10%, δ = 3 pp: n ≈ 864 items before clustering.
    - So Stage 2 can resolve model gaps of about 7–10 pp, not 3–5 pp, unless discordance is low.
- **Eldridge, Ashby & Kerry, "Sample size for cluster randomized trials: effect of coefficient of variation of cluster size and analysis method", Int. J. Epidemiology 2006 (peer-reviewed; background).** Design effect with unequal cluster sizes: DE = 1 + [(CV² + 1)·m̄ − 1]·ρ, where CV = SD(cluster size)/mean. Secondary sources write it slightly differently, so check the original. Unequal sizes matter when CV > 0.23. — [DOI 10.1093/ije/dyl129](https://doi.org/10.1093/ije/dyl129); secondary: [PMC4660167](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4660167/), [World Bank blog](https://blogs.worldbank.org/en/impactevaluations/different-sized-baskets-fruit-how-unequally-sized-clusters-can-lead-your-power)
  - Implication: all clusters here are equal-sized by design (CV = 0), so the simple DE = 1 + (m−1)ρ applies, unless some items are dropped (e.g., unparsable answers or 1,432 instead of 1,440). Keep it that way.
  - Implication (design effects, computed): DEFF = 1 + (m−1)ρ.

    | Items per world (m) | ρ = 0.05 | ρ = 0.1 | ρ = 0.2 | ρ = 0.4 |
    |---|---|---|---|---|
    | 12 (Stage 2) | 1.55 | 2.1 | 3.2 | 5.4 |
    | 16 (Stage 1 per width) | 1.75 | 2.5 | 4.0 | 7.0 |
    | 18 (Stage 3) | 1.85 | 2.7 | 4.4 | 7.8 |
    | 48 (Stage 1 whole world) | 3.35 | 5.7 | 10.4 | 19.8 |

    Stage 1's ~1,440 items per model are worth only about 140–250 independent items for overall accuracy if ρ = 0.1–0.2.
  - Implication (between-world comparison, unpaired): worlds per group K = 7.85·[p₁q₁ + p₂q₂]·[1 + (m−1)ρ] / (m·δ²).
    - 90% vs 80%, m = 16: ρ = 0.1 needs K ≈ 31 worlds per group; ρ = 0.2 needs K ≈ 49.
    - 95% vs 85%, m = 16, ρ = 0.2: K ≈ 34.
    - 99% vs 95%, m = 16, ρ = 0.2: K ≈ 70.
    - This is the relevant case for Stage 2's size factor, which differs between worlds. With 10 worlds per size and m = 12, a 10 pp size effect is detectable only if ρ is small. Increase worlds per size, for example by making size a within-world factor through nested sub-worlds if that is possible, or by reallocating items away from ceiling cells.
  - Implication (within-world contrast, e.g. width): with per-world differences d_w over 16 items per width level, Var(d_w) ≈ τ² + (p₁q₁ + p₂q₂)/16, where τ is the between-world SD of the true width effect.
    - For 90% → 80%: τ = 0.10 gives K = 7.85 × 0.0256 / 0.01 ≈ 20 worlds; τ = 0.15 gives ≈ 30 worlds.
    - So the current 30 worlds suffice for a 10 pp within-world width effect unless world-to-world heterogeneity in the effect is large.

### Inferences
- **Cost-optimal cluster size.** For cluster sampling with cost c_w per world and c_i per item, the variance-optimal items per world is m_opt = sqrt( (c_w/c_i)·(1−ρ)/ρ ) (classical result). Generating a world costs essentially nothing next to an API call, so c_w/c_i ≈ 0 and m_opt is small. Concretely, the two renderings and eight offsets need not all be run on every world. A balanced incomplete design over more worlds would give more precision per dollar for level estimates. One example: each of 60 worlds gets one rendering, with renderings assigned in a Latin-square pattern across width and offset. Keep full crossing only for factors whose within-world contrast is a pre-registered hypothesis (width, offset near the snap point, arm).
- **Neyman allocation away from ceiling.** For a binary item, the per-item SD is sqrt(p(1−p)): 0.10 at p = 0.99, 0.22 at 0.95, 0.30 at 0.90, 0.46 at 0.70. For a fixed total precision target, a cell at 99% needs only about 1/4.6 the items of a cell at 70%. Cut near-ceiling cells to a spot-check (e.g., 10 worlds) and move the budget to informative cells. A sequential rule (above) makes this decision data-driven and valid.
- **Estimate ρ from data already in hand.** Fit a random-intercept logistic model to the partial grids already collected. On the latent scale, ρ_latent = σ_u²/(σ_u² + π²/3) ≈ σ_u²/(σ_u² + 3.29). Use the observed-scale ICC for the DEFF formulas above.
- **K repeated samples vs more worlds.** Miller's K-resampling reduces only within-item variance. When ρ is non-trivial, between-world variance dominates, and an extra world buys more precision than a second sample of the same item.

### Gaps
- I found no 2024–2026 paper giving ICC estimates for LLM benchmarks with generated-world clusters. Miller's DROP/MGSM ratios are the closest data.
- The NeurIPS 2026 sequential papers are very new. I found no independent replication or open-source package confirming the savings on real LLM grids.
- I did not find a Statistics in Medicine 2024–2026 paper specifically on power for GLMMs with crossed within-cluster factors. The formulas above are classical.

## 3. Item response theory and psychometrics for LLM benchmarks

### Takeaway
2024–2026 IRT work does three things: picks small informative item subsets (tinyBenchmarks, Fluid Benchmarking), predicts item difficulty from content ("amortized calibration") and diagnoses benchmark quality (PSN-IRT). All of these need many evaluated models to calibrate item parameters. With 3 models x 2 arms, free per-item IRT is not identifiable. The applicable form is explanatory IRT (the LLTM, a logistic mixed model), in which difficulty is a linear function of the generated features (width, offset from the snap point, size, log2 #consistent accounts) plus world and item random effects. One 2024 study found that IRT does not reduce run-to-run variance much.

### Cited Findings
- **Scalable IRT for LLM evaluation, arXiv:2605.07046 (preprint, May 2026).** Targets the computational cost and numerical instability of conventional IRT fitting for LLM evaluation, with identifiability and convergence guarantees, evaluated on MATH-500 and six Open LLM Leaderboard benchmarks. Abstract only. — [arXiv](https://arxiv.org/abs/2605.07046)
- **Bediwy & Mojoyinola, AIMECon 2026 work-in-progress.** Tests whether LLM-rated item features can drive explanatory IRT as well as human-rated features. The linear logistic test model (LLTM) "decomposes item difficulty into weighted feature contributions". — [ACL Anthology PDF](https://aclanthology.org/2026.aimecon-wip.49.pdf)
  - Implication: the benchmark's items need no rating at all. Width, offset, size and log2 #accounts are exact generator outputs, which is the ideal LLTM setting. Fit logit P(correct_{j,i}) = θ_{model×arm} − (β_w·width_i + β_o·g(offset_i) + β_s·size_i + β_a·log2 A_i + β_r·rendering_i) + u_{world(i)} + ε_i. Use model×arm×feature interactions for the hypotheses ("solver flattens the size slope" = arm×size interaction). Here g(·) can be a piecewise-linear function with a knot at the snap point.
- **Task-feature IRT for agentic coding, arXiv:2604.00594 (preprint, 2026).** Extends IRT with task features (issue text, repository state, tests) and splits agent ability into LLM and scaffold components. Features predict success on held-out tasks and held-out LLM–scaffold pairs. — [arXiv HTML](https://arxiv.org/html/2604.00594v1)
  - Implication: the "with solver tool" arm is a scaffold. Model ability as θ_model + θ_arm + θ_model×arm on the logit scale. The size-flatness prediction is then a statement about the arm×size slope, testable within one model.
- **Zhou et al., "Lost in Benchmarks? Rethinking Large Language Model Benchmarking with Item Response Theory" (PSN-IRT), AAAI 2026 (peer-reviewed), arXiv:2505.15055.** A two-network IRT estimates item difficulty, discrimination and guessing. Across 11 benchmarks (41,871 items) it reports measurement-quality problems, including (per the summary) many benchmarks lacking a difficulty ceiling. — [AAAI](https://ojs.aaai.org/index.php/AAAI/article/view/40814); [arXiv](https://alphaxiv.org/abs/2505.15055)
  - Implication: cells at about 99% carry almost no information about ability differences. IRT information for a 1PL item is p(1−p): 0.0099 at p = 0.99 vs 0.25 at p = 0.5, a 25x gap. Widen the difficulty range (larger widths, offsets closer to or before the snap point, more consistent accounts) so that each model sits near 50–80% in at least some cells.
- **Hofmann et al., "Fluid Language Model Benchmarking", COLM 2025 (peer-reviewed), arXiv:2509.11106.** Fits a 2PL IRT model to existing evaluation results and then selects items adaptively, in the style of computerized adaptive testing. On MMLU it improves validity and reduces step-to-step variance with about 50x fewer items. The validity gain comes from IRT, the variance reduction from adaptive selection. The IRT model needs refitting as models surpass the calibration set. — [arXiv](https://arxiv.org/abs/2509.11106)
- **Truong, Tu, Liang, Li & Koyejo, "Reliable and Efficient Amortized Model-based Evaluation", ICML 2025 (PMLR v267), arXiv:2503.13335.** Predicts IRT difficulty from question content ("amortized calibration") and trains a difficulty-conditioned question generator for adaptive testing. Evaluated on 22 benchmarks with 172 models (183 in the ICML version). — [PMLR](https://proceedings.mlr.press/v267/truong25c.html); [arXiv](https://arxiv.org/abs/2503.13335)
  - Implication: this is the large-scale analogue of what this benchmark can do natively. Its generator is a difficulty-conditioned item generator. Once β coefficients are estimated on dev worlds, generate test items targeted at the difficulty where model gaps are most visible.
- **Lin et al., "ZebraLogic: On the Scaling Limits of LLMs for Logical Reasoning", ICML 2025 (PMLR v267), arXiv:2502.01100.** 1,000 logic-grid puzzles over 25 grid sizes, generated from constraint-satisfaction problems. Difficulty is measured by search-space size and by Z3 solver conflicts. Most models collapse once the search space exceeds about 10^7 or Z3 conflicts exceed about 20 (a "curse of complexity"), and pass@128 does not fix it. — [PMLR](https://proceedings.mlr.press/v267/lin25i.html); [arXiv](https://arxiv.org/abs/2502.01100)
  - Implication: this directly supports log2 #consistent accounts (a search-space or residual-entropy measure) as a difficulty covariate. Also log a solver-effort covariate (conflicts, backtracks, propagation steps) for every item and test which of the two better predicts failure, using LOO or AIC on the explanatory IRT model.
- **Polo et al., "tinyBenchmarks: evaluating LLMs with fewer examples", ICML 2024 (peer-reviewed), arXiv:2402.14992.** On MMLU (14K items), 100 curated items estimate accuracy within about 2% on average. Item parameters are learned from previously evaluated LLMs, and the IRT++ estimator is within 1.9% for new models. — [arXiv](https://arxiv.org/abs/2402.14992)
  - Implication: not directly usable here, since there are not enough models to calibrate. The transferable idea is stratified selection: sample worlds stratified on the difficulty features rather than uniformly.
- **Madaan et al., "Quantifying Variance in Evaluation Benchmarks", arXiv:2406.10229 (preprint, 2024).** Item analysis and IRT "struggle to meaningfully reduce variance". Simpler LM-specific changes, such as completion vs multiple-choice framing and continuous metrics, help more. — [arXiv](https://arxiv.org/abs/2406.10229)
  - Implication: use IRT and explanatory models here for interpretation (which feature drives difficulty, and whether the solver removes the size effect), not to shrink error bars.
- **Heineman et al., "Signal and Noise: A Framework for Reducing Uncertainty in Language Model Evaluation", NeurIPS 2025, arXiv:2508.13144.** Defines signal (spread between models) and noise (variability across checkpoints or seeds). Their ratio (SNR), not either alone, predicts decision accuracy across 30 benchmarks and 465 models. Interventions: drop noisy subtasks and switch to higher-SNR metrics. — [arXiv](https://arxiv.org/abs/2508.13144); [NeurIPS](https://neurips.cc/virtual/2025/poster/115712)
  - Implication: on pilot or dev data, compute SNR for each candidate primary metric (binary verdict, mean certainty-sheet score, account validity, liar F1). Pre-register the highest-SNR metric as primary. The 12-statement sheet score is a near-continuous metric and should carry more signal per item than the binary verdict.

### Inferences
- With 6 "respondents" (3 models x 2 arms), use the Rasch/LLTM-as-GLMM view (De Boeck & Wilson's explanatory item response models): fixed effects for features, random effects for world and item residual. A 2PL with free discrimination per item is not estimable.
- Item features are known exactly and the design is balanced, so feature effects are estimated from within-world contrasts. This is far more efficient than estimating 1,440 separate difficulties.
- A model×feature interaction with a 95% interval excluding zero is the formal test of "the solver flattens the size slope". The equivalence version is in Section 5.

### Gaps
- I found no 2024–2026 paper applying IRT to LLMs with as few as 3–6 respondents. Small-N IRT guidance comes from classical psychometrics, not LLM work.
- I did not verify PSN-IRT's quantitative findings beyond the abstract-level summary.

## 4. Proper scoring rules and metrics for true/false/unknown answers, abstention and over-claiming

### Takeaway
Binary accuracy rewards guessing. The 2025 OpenAI analysis shows that any scheme giving 0 for "I don't know" and 0 for a wrong answer makes guessing optimal. The fix is an explicit penalty k = t/(1−t) for confident errors, which makes "answer only if P(correct) > t" the optimal policy. Here "cannot be determined" (CBD) is not an abstention but a correct answer for undetermined statements. So score the sheet with a 3x3 cost matrix and report three separate error rates (over-claim, flip, under-claim). Also report trivial-policy baselines so that always answering CBD is not rewarded.

### Cited Findings
- **Kalai, Nachum, Vempala & Zhang, "Why Language Models Hallucinate", arXiv:2509.04664 (preprint, Sept 2025, OpenAI).** Training and evaluation "reward guessing over acknowledging uncertainty". Under binary grading, abstaining is strictly suboptimal. They propose stating an explicit confidence target in the instructions: "Answer only if you are > t confident, since mistakes are penalized t/(1−t) points, while correct answers receive 1 point, and an answer of 'I don't know' receives 0 points". t = 0.5 gives penalty 1, t = 0.75 gives 2, t = 0.9 gives 9, and t = 0 recovers binary grading. "Behavioral calibration" means answering only when the probability of being correct exceeds t, and can be checked by sweeping t. — [arXiv full text](https://arxiv.org/html/2509.04664)
  - Implication: score each sheet statement with truth τ ∈ {T, F, U} and answer a ∈ {T, F, U}:
    - a = τ: +1
    - a = U when τ ∈ {T, F} (under-claim): 0
    - a ∈ {T, F} when τ = U (over-claim): −k
    - a = ¬τ when τ ∈ {T, F} (flip): −k
  - With k = 2 (t = 0.75), a model with beliefs (p_T, p_F, p_U) should answer T only if p_T − 2(1 − p_T) > p_U. When p_U = 0 this is p_T > 0.75. A 50/50 guess between T and F scores 0.5 − 1 = −0.5, so guessing is penalized.
  - Report the score at t ∈ {0, 0.5, 0.75, 0.9} as a curve. If the instruction states the penalty, the model's answers should move as t changes, which tests behavioural calibration. If the instruction does not state it, the score is purely post hoc.
- **Measuring hallucinations through distributional correctness, arXiv:2510.04302 (preprint, Oct 2025).** Seen via search summary only. Argues that threshold penalties still treat all responses on one side of the threshold alike, and proposes a distributional correctness score that separates hedging toward a wrong answer from hedging toward "I don't know". — [arXiv HTML](https://arxiv.org/html/2510.04302v1)
  - Implication: if the protocol asks for a probability triple per statement, score it with a strictly proper rule (below) instead of thresholding.
- **Wen et al., "Know Your Limits: A Survey of Abstention in Large Language Models", TACL 13 (2025) 529–556 (peer-reviewed), DOI 10.1162/tacl_a_00754.** Surveys abstention methods, benchmarks and evaluation metrics (§4) from query, model and human-value perspectives. Abstention ranges from expressing uncertainty to full refusal. — [ACL Anthology](https://aclanthology.org/2025.tacl-1.26/); [arXiv](https://arxiv.org/abs/2407.18418)
- **WakenLLM, arXiv:2507.16199 (preprint, 2025).** Models output "Unknown" both when the input truly cannot be decided and when it can be decided but the model fails to solve it ("Vague Perception"). Benchmarks mixing T/F/Unknown items get only modest scores even from strong models. — [arXiv](https://arxiv.org/html/2507.16199v4)
  - Implication: CBD can be a failure-masking hedge. Always report the under-claim rate UC = P(a = U | τ ∈ {T, F}) next to the over-claim rate. A model can look "well calibrated" on undetermined statements simply by spamming U.
- **"LLMs' Classification Performance is Overclaimed" (Know-No), arXiv:2406.16203 (preprint, 2024).** When the gold label is removed from the options, models still pick a remaining candidate instead of abstaining. The authors propose OmniAccuracy, which scores performance both with and without the gold label present. — [arXiv](https://arxiv.org/html/2406.16203v3)
  - Implication: this is the same failure as over-claiming settledness before the snap point. The over-claim rate OC = P(a ∈ {T, F} | τ = U) as a function of signed offset from the snap point is the direct test of that prediction.
- **Gneiting & Raftery, "Strictly Proper Scoring Rules, Prediction, and Estimation", JASA 2007 (background).** A scoring rule is strictly proper if reporting one's true distribution uniquely maximizes expected score. Examples are the Brier score −Σ_c (p_c − 1[c = τ])² and the log score log p_τ. — [DOI 10.1198/016214506000001437](https://doi.org/10.1198/016214506000001437)
  - Implication: if the model reports (p_T, p_F, p_U) per statement, the 3-class Brier score is a guess-proof secondary metric. Its Murphy decomposition separates calibration (over-confidence) from resolution (discrimination). It also lets one compute expected calibration error for the "settled" (T ∪ F) vs U split.

### Inferences
- **Metrics that separate "wrong" from "over-confident" (per model x arm x cell):**
  - flip rate FL = P(a = ¬τ | τ ∈ {T, F}) (outright wrong);
  - over-claim OC = P(a ∈ {T, F} | τ = U) (over-confident about settledness);
  - under-claim UC = P(a = U | τ ∈ {T, F}) (under-confident or hedging);
  - precision of determinate claims P(a = τ | a ∈ {T, F}) (the analogue of "correct given attempted") and coverage P(a ∈ {T, F} | τ ∈ {T, F}).

  These are rates over statements nested in sheets nested in worlds, so each needs the clustered intervals from Section 1.
- **Trivial-policy baselines.** Compute the exact expected score from the answer key for: all-U, all-T, all-F, the per-statement majority label and uniform random. Report a normalized score (S − S_best_trivial)/(S_max − S_best_trivial). If 40% of statements are U, then "always U" scores 0.40 under the matrix above, and a model must beat that to show anything.
- **Sheet-level vs statement-level.** All-12-correct exact match is very noisy and floors fast. Use the mean statement score per sheet as primary and exact match as secondary.
- **Liar identification (set-valued answer).** Score with per-liar precision and recall (or F1/Jaccard) plus exact set match. F1 is non-decomposable, so use the Bayesian or bootstrap interval cautiously (Bowyer et al.: bootstrap under-covers for F1). Report the random-subset baseline.
- **Account validity.** A binary check, but conditional on the verdict. Report validity among correct verdicts separately, so that "right for the wrong reason" is visible.

### Gaps
- I found no 2024–2026 paper on scoring a three-valued (T/F/undetermined) certainty sheet where "undetermined" is itself a ground-truth label, as distinct from abstention. The cost-matrix proposal above follows from Kalai et al.'s logic but is not a published standard.
- I could not verify the distributional correctness score's formula (search summary only).

## 5. Testing monotone trends, interactions and multiple comparisons

### Takeaway
Test the pre-registered predictions as a few contrasts in one multilevel logistic model with world random effects, not as hundreds of cell-wise tests. Use monotonic or linear trend terms for ordered factors (width, liar count, size). Test "flat with size" with an equivalence test (TOST or ROPE), never with a non-significant slope. Apply Holm only to the small confirmatory family, and use partial pooling (hierarchical shrinkage) for the exploratory cell grid.

### Cited Findings
- **HiBayES (above), arXiv:2505.05602.** Multilevel Bayesian GLMs with formal model comparison for nested AI-eval data. In their example, t-tests flagged differences that the hierarchical model did not support. — [arXiv](https://arxiv.org/abs/2505.05602)
  - Implication: compare nested models (e.g., with vs without the arm×size interaction) by LOO or Bayes factor, in addition to reading coefficient intervals.
- **Bürkner & Charpentier, "Modelling monotonic effects of ordinal predictors in Bayesian regression models", Brit. J. Math. Stat. Psych. 73(3) 2020, 420–451 (peer-reviewed).** The monotonic effect is a scale parameter b times a simplex ζ of normalized gaps between adjacent categories. It enforces monotonicity while letting step sizes differ, generalizes to interactions and multilevel models, and is implemented in brms as `mo()`. — [DOI 10.1111/bmsp.12195](https://doi.org/10.1111/bmsp.12195); [brms vignette](https://rdrr.io/cran/brms/f/inst/doc/brms_monotonic.Rmd)
  - Implication: for "accuracy falls with erasure width" (3 levels), "liar count" (3 levels) and "size" (4 levels), fit `correct ~ mo(width)*arm*model + (1 + mo(width) | world)`. The prediction is P(b_width < 0) > 0.975. Unlike a linear term, this does not assume equal steps between widths.
- **Equivalence testing (background, peer-reviewed).** Lakens, Scheel & Isager 2018 give the TOST tutorial: declare equivalence if the 90% CI lies inside (−Δ, +Δ). — [DOI 10.1177/2515245918770963](https://doi.org/10.1177/2515245918770963). Kruschke 2018 gives the Bayesian ROPE: accept the null value if the 95% HDI lies inside the region of practical equivalence. — [DOI 10.1177/2515245918771304](https://doi.org/10.1177/2515245918771304)
  - Implication ("flat with size when the solver is used", Stage 2): pre-register a margin Δ for the total change across the 4 sizes. My computation assumes 10 worlds per size, 12 items per world, ρ = 0.2 (n_eff ≈ 37.5 per size) and sizes coded 0–3:
    - At p ≈ 0.95, SE(change over full range) ≈ 0.048, so the 90% CI half-width is about 7.8 pp. Flatness can be claimed only for Δ of about 8 pp or more.
    - At p ≈ 0.99, the half-width is about 3.6 pp.
    - To claim flatness within ±5 pp at p ≈ 0.95, roughly 2.5x more worlds per size are needed. Alternatively use a smaller ρ, e.g. by reducing items per world and adding worlds.
- **Gelman, Hill & Yajima, "Why we (usually) don't have to worry about multiple comparisons", J. Research on Educational Effectiveness 5(2) 2012 (peer-reviewed).** Multilevel models with partial pooling shrink noisy group estimates toward each other, which addresses the multiplicity problem without Bonferroni-style corrections. — [DOI 10.1080/19345747.2011.618213](https://doi.org/10.1080/19345747.2011.618213)
  - Implication: the Stage 1 grid has 3 models x 2 arms x 3 widths x 8 offsets x 2 renderings = 288 cells per metric. Report them from one hierarchical model with partial pooling, labelled exploratory. Reserve hypothesis tests for the confirmatory family, for example:
    - width slope per model×arm (6 tests);
    - size equivalence with the solver (3 tests);
    - pre-snap over-claim per model×arm (6 tests).

    Holm over these 15 tests requires the smallest p < 0.05/15 = 0.0033.

### Inferences
- **Classical alternatives for checking robustness:**
  - a Cochran–Armitage trend test with a cluster-robust (GEE) variance;
  - Jonckheere–Terpstra on world-level mean accuracies, so that worlds are the units;
  - isotonic regression (order-restricted inference) for the offset curve around the snap point.

  All three must treat the world as the unit or use cluster-robust variance.
- **Offset curve.** The "over-claim before the snap point" prediction is best modelled as a piecewise (hinge) effect of signed offset with a knot at 0, for the outcome OC. The prediction is that the pre-snap slope or level is positive, i.e. models claim settledness when it is not yet settled.
- **Interactions.** The arm×size interaction tests "the solver removes the size effect". The equivalence test on the solver arm's size slope tests "flat". Both should be pre-registered, because they answer different questions.
- **Renderings.** Two renderings are a nuisance factor. Include them as a fixed effect and check the rendering×model interaction once. If it is negligible, average over renderings.

### Gaps
- I did not find 2024–2026 LLM-eval papers that specifically use ordered-alternative tests or equivalence tests. The recommendations rely on general statistics sources.

## 6. Contamination and "no tuning on test" for procedurally generated benchmarks

### Takeaway
Procedural generation reduces but does not remove contamination risk. Templates, the generator, or released instances can leak, and repeated looks at a test set cause adaptive overfitting. Current practice is to:
- generate disjoint dev and test seed ranges;
- freeze prompts, parsers and scoring before the first test run;
- keep test instances private or canaried;
- regenerate fresh private worlds later and test for a public-vs-fresh gap.

Variance across instances of the same template is large (GSM-Symbolic), which is itself an argument for clustering by world.

### Cited Findings
- **MatheMagic, arXiv:2510.05962 (preprint, Oct 2025).** Counterfactual math benchmarks in which a random seed sets the transformation parameters and in-context examples. Evaluation uses 5 seeded test sets of 405 examples each. Fine-tuning on the induction tasks generalizes poorly. — [arXiv](https://arxiv.org/html/2510.05962v1)
  - Implication: report results over several independently seeded test sets (e.g., 3 seed blocks of 10 worlds). The block-to-block spread is a direct, assumption-light estimate of world-sampling noise.
- **KUMO, "Generative Evaluation of Complex Reasoning in Large Language Models", arXiv:2504.02810 (preprint, 2025).** Questions are generated algorithmically. Simulated contamination (fine-tuning on optimal-search trajectories) yields models that generalize poorly to out-of-domain tasks and to other difficulty levels. — [arXiv](https://arxiv.org/abs/2504.02810)
  - Implication: a contamination check is to compare performance on the frozen test worlds with freshly generated worlds at a different difficulty setting (e.g., an unseen width or size). A model that memorized instances or narrow patterns will drop.
- **Mirzadeh et al., "GSM-Symbolic", ICLR 2025 (peer-reviewed), arXiv:2410.05229.** Performance varies noticeably across instantiations of the same template. It declines when only the numbers change, and adding one irrelevant clause drops it by up to 65%. — [arXiv](https://arxiv.org/abs/2410.05229)
  - Implication: world-to-world variance is real and large in generated benchmarks. This confirms that the world, not the item, is the sampling unit for inference.
- **Seed-based leak detection (informal blog post, not peer-reviewed).** Proposes publishing results alongside seeds and testing for a significant gap between public seeds and fresh private seeds as a leak signal. — [GreaterWrong/LessWrong](https://www.greaterwrong.com/posts/bd9czj8LQBCoSi6HZ/is-procedural-generation-really-contamination-resistant-i)
- **Adaptive overfitting background (peer-reviewed).**
  - Dwork et al., "The reusable holdout", Science 2015. Reusing a holdout adaptively leads to overfitting, and noisy, limited access to the holdout keeps it valid. — [DOI 10.1126/science.aaa9375](https://doi.org/10.1126/science.aaa9375)
  - Blum & Hardt, "The Ladder: A Reliable Leaderboard for Machine Learning Competitions", ICML 2015. — [arXiv:1502.04585](https://arxiv.org/abs/1502.04585)
  - Recht et al., "Do ImageNet Classifiers Generalize to ImageNet?", ICML 2019. On freshly collected test sets, accuracy fell 3–15% (CIFAR-10) and 11–14% (ImageNet), but rankings largely held, and the drop was attributed to distribution shift rather than adaptive overfitting. — [arXiv:1902.10811](https://arxiv.org/abs/1902.10811)
  - Implication: freeze prompts, parsers and the scoring code by commit hash before the first test call. Tune only on dev worlds. If a parser bug is found during test scoring, fix it, re-score all models with the same code and log the change. Never change prompts in response to test outputs.
- **BIG-bench canary string (Srivastava et al., TMLR 2023, arXiv:2206.04615).** Benchmark files embed a unique canary GUID so that training-corpus inclusion can be detected and filtered. — [arXiv](https://arxiv.org/abs/2206.04615)
  - Implication: if any test worlds or items are ever posted publicly, embed a canary string and publish only hashes of the test seeds until the evaluation is finished.

### Inferences
- **A concrete split:**
  - dev seeds (e.g., worlds 0–99), used for prompt, parser and difficulty calibration and for estimating ρ and SNR;
  - sealed test seeds (a disjoint range, generated once, hash committed), touched only by the frozen pipeline;
  - a fresh audit block of new seeds drawn after all runs, at least 10 worlds, run on one model. Test the test-vs-audit gap with the clustered paired machinery above; a gap with a 95% interval excluding 0 flags leakage or overfitting.
- **Pre-registration.** Before the test run, record the confirmatory hypotheses, the margins Δ (Section 5), the primary metric (Section 3, chosen by SNR on dev) and the scoring matrix k (Section 4) in a committed file. This prevents choosing among many possible metrics after seeing results (the multiplicity in Section 5).

### Gaps
- I found no peer-reviewed 2024–2026 paper that formally evaluates the public-vs-fresh-seed leak test. The protocol rests on the informal post and on the dynamic-benchmark papers above.
- MatheMagic, KUMO and similar 2025 dynamic-benchmark papers are preprints. Their venues (if any) were not verified.

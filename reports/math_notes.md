# Mathematical notes on Stitching

Status: 2026-11-18. CPU only, no API calls. Every number here comes from one command:

    python scripts/math_checks.py          # writes reports/math_checks.json

It reads the generated case files (Stage 1: 90 dev + 90 test; Stage 2: 30 + 30; Stage 3: 90 + 270) and the answers already collected: `s1-haiku` (1,432 test items), `s1-gemini-flash-lite` (431 test items so far), `pilot-haiku` and `pilot-gemini-flash-lite` (478 dev items each). The Gemini test numbers are a snapshot at 431 items. Rerunning the script on 2026-11-19, when the run had 890 items, changed only those rows; every model-free number reproduced exactly. Current Gemini figures are in `runs/s1-gemini-flash-lite/explore.md`. Nothing here changes a prompt, a parser or a test case. The literature behind these notes is in `reports/Stitching math research.md`.

## Summary

1. **Width changes the kind of task, not just how hard it is.** At width 2 or 3, no single anonymous report can rule anyone out; only named reports (alibis) can. At width 1 the snap point is almost exactly a coupon-collector time over alibis (predicted 24.1 reports, observed 24.5). At widths 2 and 3, 85% and 72% of cases settle earlier than any single-report route allows, so they need reports combined.
2. **Proof depth predicts Gemini's errors within each width.** Settled statements that unit propagation derives in 0–1 rounds: Gemini 69% / 66% / 47% correct at widths 1 / 2 / 3. At 7 or more rounds, or when propagation cannot derive them at all: 7–34%. The errors are mostly "open" answers. Haiku is at ceiling at every depth.
3. **The two models over-claim in different ways.** Haiku rarely over-claims (11 of 712 pre-snap items). When it does, it names the most likely suspect (10 of 11, against 47% by chance). Gemini over-claims on 78% of pre-snap items and picks the most likely suspect less often than chance (31% against 44%). A third of its picks (33%) are suspects already ruled out.
4. **Stage 3: a theorem states when the minimum liar set is the true one.** It holds in all 360 built cases, as it must. It also shows a shortcut: 26–29% of liars contradict themselves, so they can be caught without comparing witnesses.
5. **Stage 2: "size" is partly "repetition" at width 1.** Only about 970 distinct true facts exist at width 1, so 68% of the 3,000-report haystack is repeats. The minimal settling set is 29–41 reports at every size, and its last report is always report N.
6. **Items from one world move together very differently by model.** The intraclass correlation is about 0 for Haiku but 0.09–0.18 for Gemini's sheet and account. With 48 items per world, that is a design effect of 4.6–9.3.

## 1. The problem in mathematical terms

A world is S walks of length T on the room graph with self-loops (G⁺), with exactly one walker in the incident cell (r\*, t\*). Each person has 1ᵀ(A + I)^(T−1)1 possible walks. A report is a constraint. After k reports the consistent accounts form a set Ω_k, which only shrinks as k grows. So "settled" is monotone, and the snap point k\* (the first k at which every account in Ω_k has the same culprit) is a stopping time.

The three tasks are three different logical objects:

- **Verdict:** is the culprit map c constant on Ω_k? Naming a culprit needs a refutation: a proof that each other suspect is impossible (coNP-type). "Undetermined" needs a certificate of two accounts with different culprits (NP-type). The two answers call for different kinds of work.
- **Certainty sheet:** the backbone of Ω_k on 12 atoms, i.e. three-valued supervaluation. "Certain" means true in every account, "impossible" false in every account, "open" otherwise.
- **Account:** any member of Ω_k. This is NP search, but the answer is easy to check.

**Possible is not probable.** Give every account equal weight, and suspect s has posterior p(s) = |{ω ∈ Ω_k : c(ω) = s}| / |Ω_k|. The correct verdict is "undetermined" whenever two suspects have p > 0, however lopsided the split. A reader who answers the probabilistic question (name the most likely suspect) instead of the logical one (is the suspect forced?) over-claims in a recognisable way. Section 4 tests for exactly that.

## 2. When does a case settle?

**2.1 Elimination only.** No report mentions the incident cell, so the culprit is found only by ruling out the other S − 1 suspects. The one alternative is to force someone into the cell through movement, e.g. a person seen at A just before and at B just after, where every 2-step path from A to B goes through r\*.

**2.2 At width w ≥ 2, no single anonymous report rules anyone out.** A width-w sighting says "one of these w people was at (r, t)". To rule j out alone, it would have to clash with every account that puts j in the incident cell. But another member of the set can always stand at (r, t): r ≠ r\* by design, and that member's walk is otherwise unconstrained. The same argument covers movement reports. Absences never touch an occupied cell. So at width ≥ 2 the only reports that rule someone out on their own are the named ones (alibis), and alibis are the same at every width.

*Check.* Single reports that rule out a given non-culprit, per person: **3.03** at width 1, and **1.64 at both width 2 and width 3**. The two wider widths are identical, as predicted.

**2.3 The snap point as a coupon collector.** Suppose each non-culprit j has m_j reports that rule j out on their own, among the M distinct facts in the case, and reports arrive in uniformly random order. The first such report for j arrives after more than k reports with probability C(M − m_j, k) / C(M, k). If only these single-report routes counted, the snap point would be the last of the n = S − 1 first arrivals. For equal m and disjoint sets:

  E[k\*] / (M + 1) ≈ ∫₀¹ 1 − (1 − (1 − x)^m)^n dx = Σ_{i=1..n} (−1)^(i+1) C(n, i) / (m·i + 1)

With n = 4 and m = 3 this gives 0.463, i.e. about 21 reports for M ≈ 45. A Monte Carlo over each case's real (overlapping, uneven) decisive sets gives 24.1. The observed snap point is 24.5.

| width | distinct facts M | observed snap | snap / M | single-report model | cases settled earlier than any single-report route |
|---|---|---|---|---|---|
| 1 | 44.8 | 24.5 | 0.55 | 24.1 | 3% |
| 2 | 88.5 | 37.6 | 0.43 | 63.0 | **85%** |
| 3 | 83.8 | 41.8 | 0.50 | 59.6 | **72%** |

**Reading.** At width 1 the task is look-up: find an alibi for each non-culprit. At widths 2–3 the task is chaining: combine an anonymous sighting with an alibi that removes the other candidate. Width 3 needs chaining less often than width 2 because width-3 sightings rarely pin anyone down, so the case waits for alibis instead. Results should be reported with this split as a covariate ("settled by a single report vs by a combination"), not width alone.

**Stage 2 extrapolation.** With 29 non-culprits, the same integral gives 0.71 / 0.84 / 0.97 of the pool for m = 3 / 2 / 1. Elimination needs nearly every fact. This fits the minimal settling sets the generator found: 29.1 reports at width 1 (about one per non-culprit), 31.3 at width 2 and 40.8 at width 3.

## 3. How much reasoning does a settled fact need?

**Definitions.** For each settled fact (sheet statements marked certain or impossible, and the culprit after the snap point):

- **Level 0:** unit propagation (UP) over the rules and reports derives it.
- **Level 1:** failed-literal probing to a fixpoint derives it (assume the opposite, propagate, hit a contradiction).
- **Level 2:** it is entailed, but neither of the above derives it (case splits needed).

**Depth** is the number of UP rounds before the fact appears. Each multi-person clause goes through one auxiliary variable, which adds a round, the same way for every item. These are the bottom rungs of the bounded-width resolution / k-consistency hierarchy. They are close to the "explanation step" costs of the logic-puzzle literature.

**How often each level occurs** (settled sheet statements across all Stage 1 points):

| width | level 0 | level 1 | level 2 | culprit at level ≥ 1 |
|---|---|---|---|---|
| 1 | 97.3% | 2.7% | 0 | 12.5% |
| 2 | 91.2% | 8.8% | 0.1% | 29% |
| 3 | 86.5% | 12.6% | 0.9% | 26% |

**Accuracy on settled statements by UP depth** (test items; "none" = UP cannot derive it, level ≥ 1):

| model, width | depth 0–1 | 2–3 | 4–6 | 7+ | none |
|---|---|---|---|---|---|
| Gemini, w1 | 69% (1,000) | 35% (189) | 50% (14) | – | 24% (29) |
| Gemini, w2 | 66% (472) | 39% (362) | 40% (278) | 34% (56) | 21% (82) |
| Gemini, w3 | 47% (440) | 22% (302) | 18% (240) | 7.5% (134) | 6.7% (60) |
| Haiku, w1–w3 | 99.8–100% | 99.8–100% | 99.6–100% | 99.1–100% | 98.0–100% |

The dev items show the same pattern. Gemini's w3 accuracy falls 66% → 28% → 30% → 15% → 12% by depth band. On level-1 statements Gemini answers "open" 69–93% of the time. It fails to find the refutation and falls back to "open".

**Reading.**

- **Proof depth explains much of Gemini's width effect, but not all of it.** At depth 0–1, width 3 is still 20 points below width 1.
- **Haiku's depth effect is real but tiny.** Haiku stays at ≥ 96.5% even on its dev items at depth 7+ and width 3. Its ceiling is a property of Stage 1: 86–97% of settled facts are level 0. *Corrected 2026-11-19:* an earlier version said Haiku had no measurable depth effect. Its errors are rare (25 of 11,904 settled test statements), but the world-clustered logistic model in `runs/s1-haiku/explore.md` shows they concentrate on facts unit propagation cannot derive (odds ratio 0.09 [0.03–0.31]).
- **To separate stronger models, a later stage should stratify statements by level and depth.** For example, guarantee that at least 4 of the 8 settled statements need level ≥ 1 or depth ≥ 4. Stage 1 test stays frozen as built; this is a design note for the owner at Gate 2.

## 4. Possible vs probable: what over-claiming looks like

For every pre-snap Stage 1 item, exact counts give each possible culprit's share of the consistent accounts. The most likely suspect's share (p_max) has quartiles 0.50 / 0.56 / 0.67. No pre-snap item has p_max above 0.95, so the cases never come close to settling by weight of numbers alone.

| | Haiku (test) | Gemini (test) | Gemini (dev) |
|---|---|---|---|
| pre-snap items | 712 | 215 | 238 |
| over-claims | 11 (1.5%) | 167 (78%) | 173 (73%) |
| over-claim names the most likely suspect | **91%** | 31% | 32% |
| same, if picking uniformly among possible culprits | 47% | 44% | 43% |
| names the true culprit | 73% | 27% | 34% |
| names a suspect already ruled out | 0% | **33%** | 23% |
| over-claim rate when p_max < 0.5 / 0.5–0.8 / 0.8–0.95 | 0% / 1.5% / 5.6% | 68% / 80% / 83% | 73% / 73% / 71% |

**Reading.**

- **Haiku's rare over-claims are probabilistic near-misses.** They come when one suspect dominates, and the rate rises with p_max.
- **Gemini's over-claims are not a probability shortcut.** It names the likelier suspect less often than chance, and a third of the time names someone already ruled out. Its rate does not depend on p_max. It is neither eliminating nor checking for a second account.
- **This matches the "satisfiability bias" reported in recent SAT benchmarks.** Models find one world and never ask whether another exists, which is also why a solver that answers "is there another account?" lifts Gemini most.

**Use.** Report pre-snap over-claiming against p_max. Split "named a ruled-out suspect" from "named a still-possible suspect".

## 5. Stage 3: when is the minimum liar set the true liar set?

**Setup.** W is the set of witnesses (n of them) and T_w is w's testimony. Cons(X) means the rules plus the testimony of the witnesses in X are satisfiable. Cons is monotone: dropping witnesses never breaks consistency. L is the set of true liars (|L| = f) and H = W \ L the honest ones, so Cons(H) holds.

**Theorem.** Let n ≥ f + 2. Then L is the unique minimum liar set if and only if, for every non-empty A ⊆ L and every B ⊆ H with |B| = |A|, Cons(A ∪ (H \ B)) fails.

*Proof.* (⇐) Take any Z ≠ L with |Z| = f. Write A = L \ Z, which is non-empty, and B = Z ∩ H, so |B| = |A|. The witnesses kept are A ∪ (H \ B), which is inconsistent by assumption. Now take a Z with |Z| < f. Extend it to some Z′ ⊇ Z with |Z′| = f and Z′ ≠ L. This is possible because |H| ≥ 2. If Z were feasible, Z′ would be too, by monotonicity, which contradicts the first case. L itself is feasible, so the minimum is f and it is unique. (⇒) If some A, B break the condition, then Z = (L \ A) ∪ B is a second feasible set of size f. ∎

**Refutation redundancy.** ρ(a) = min{|B| : B ⊆ H, Cons({a} ∪ H \ B)} is the number of honest witnesses that must be dropped before liar a's testimony fits; it is ∞ if a contradicts themself.

- **Corollary 1 (necessary):** ρ(a) ≥ 2 for every liar. A lie contradicted by one honest witness only is a tie: drop the liar, or drop that witness.
- **Corollary 2 (sufficient):** if ρ(a) ≥ f + 1 for every liar, L is the unique minimum. This is the testimony version of the "2f + 1" rule from coding and from attack-resilient estimation: each lie must be refuted by testimony that survives the removal of any f honest witnesses.

*Checks* (all 360 built cases):

| liars | cases | share of random draws accepted | theorem condition holds | ρ = 2 | ρ = 3 | ρ = 4 | ρ = 5 | self-refuting (ρ = ∞) | sufficient condition ρ ≥ f+1 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 120 | 87% | 120 | 17 | 31 | 23 | 14 | **35 (29%)** | 120 |
| 2 | 120 | 83% | 120 | 36 | 74 | 67 | – | **63 (26%)** | 91 |

**Reading.**

- **Random lies are usually identifiable.** 83–87% of draws are accepted.
- **Liars who contradict themselves are a shortcut.** Over a quarter of liars contradict their own other reports (for example two placements of the same person at the same step). Such a liar can be caught by checking each witness alone, with no cross-witness reasoning.
- **Some two-liar cases rest on the joint condition only.** In 29 of 120, some liar has ρ = 2, so the case is identifiable only through the theorem's joint condition. These are the hardest Stage 3 cases.

**Use.**

- Tag self-refuting liars and report liar accuracy separately for them.
- At Gate 2, decide whether a harder variant should require each liar's own testimony to be consistent.
- Give partial credit by checking whether the model's named set is feasible (one SAT call) and of minimum size.
- Report false accusations separately from misses.

**How shallow can liar-finding be? (added 2026-11-19)** Each case is labelled by the shallowest check that names exactly the true liars, using its minimal conflicting sets of witnesses (`stitch/liar_labels.py`):

- checking each witness alone: 27% of 1-liar and 11% of 2-liar test cases;
- checking pairs of witnesses: a further 64% and 79%;
- conflicts among three or more witnesses: the remaining 9% and 10% (17 of 180 test cases with liars).

Model-free strategies scored with the model scorer (`reports/stage3_baselines.md`) get 33% of test cases right by naming nobody, 46% by checking each witness alone, and 97% by checking every pair. Naming the liars is therefore mostly a pairwise-consistency task, though each pairwise check is itself a small SAT problem. A harder variant could keep only cases that need three-witness conflicts; that is a Gate 2 decision.

## 6. Stage 2: what actually grows with size

| width | distinct true facts in the world | minimal settling set | distinct reports at N = 1,000 | at N = 3,000 | repeats at N = 3,000 |
|---|---|---|---|---|---|
| 1 | 971 | 29.1 | 965 | 965 | **68%** |
| 2 | 3,515 | 31.3 | 1,000 | 2,999 | 0% |
| 3 | 3,696 | 40.8 | 1,000 | 3,000 | 0% |

**Reading.**

- **The reasoning content is fixed and only the haystack grows.** The minimal settling set is the same at every size; the extra reports are facts that do not settle the case.
- **At width 1, sizes 1,000 and 3,000 hold the same distinct facts.** The difference is repetition. Analyse that pair as "redundancy", or say so in the report.
- **The settling report is always last.** It sits at position N, while the other 28–40 members of the settling set are scattered. The N − 1 vs N contrast therefore also tests the end of the context, the position long-context studies find easiest. This is a known property of the prefix design and should be stated next to the results.

**Information bound for the with-solver arm.** The case alphabet allows about 444,000 distinct reports: 539 partial descriptions × places × steps for sightings and movements, plus 7,200 alibis and 240 absences. That is **18.8 bits per report**. Plain rendering spends about 91 characters per report (about 36 input tokens), formal about 64. Any translation must write at least about 19 bits per report. A compact line format at 6–10 tokens per report means 18–30K output tokens at N = 3,000, against 120–300K for the current JSON. At width 1, de-duplicating first cuts N = 3,000 to at most 971 facts.

If the tool parsed the reports and the model only resolved descriptions to people (option C in the Gate 2 draft), the model's work would be bounded by 539 descriptions at any N. It would no longer translate the reports, though, so that arm measures something narrower.

## 7. Statistics: how much items from one world move together

One-way ANOVA intraclass correlation (ICC), clusters = worlds (48 items each). Design effect DE = 1 + (m − 1)·ICC.

| run | verdict ICC (DE) | full sheet ICC (DE) | account ICC (DE) |
|---|---|---|---|
| Haiku, test (30 worlds) | 0.00 (1.0) | 0.013 (1.6) | 0.025 (2.2) |
| Gemini, test (10 worlds so far) | 0.02 (1.8) | 0.085 (4.6) | 0.063 (3.7) |
| Gemini, dev (10 worlds) | 0.034 (2.6) | 0.126 (6.9) | 0.176 (9.3) |

**Use.**

- **Haiku:** the world-cluster bootstrap and an item-level interval nearly agree.
- **Gemini's sheet and account:** about 480 items carry the information of only 50–120 independent ones. Worlds cost nothing to generate, so more worlds with fewer items each buy precision cheaply.
- **Near ceiling, and in Stage 2's 10-world cells, the cluster bootstrap misbehaves.** A cell at 100% gets a [100, 100] interval. Use Wilson or Beta intervals there, or a hierarchical Beta-Binomial (see the research report).

## 8. Scoring the certainty sheet

- **Baselines.** Answering "open" to everything scores 4 of 12 on a balanced sheet; uniform guessing scores 1/3. Report both next to every sheet number.
- **Keep the 4/4/4 quota hidden.** The sheet is sampled 4 certain / 4 impossible / 4 open where possible. That is a prior a model could exploit if told, so it stays out of the prompt, as it is now.
- **Errors differ in kind.** Over-claiming ("open" marked certain or impossible) and flips are worse than under-claiming. A cost matrix such as +1 correct, 0 under-claim, −2 over-claim or flip (following Kalai et al.'s threshold argument) rewards answering only when sure. Report it next to plain accuracy, not instead of it.

## 9. What follows (no API spend unless marked)

1. **Add covariates to every Stage 1 score row:** depth, level, p_max for pre-snap items, and "settled by a single report vs by a combination". Use them in `reports/stage1.md` (CPU only). *Done 2026-11-19:* `python scripts/explore_stage1.py --run <run>` writes `runs/<run>/explore.md` with these labels, matched pairs, coherence checks, the cost-matrix sheet score, three kinds of interval and world-clustered logistic models.
2. **Stage 3:** tag self-refuting liars and report them separately. Gate 2 decision: a harder variant without them.
3. **Stage 2:** state the width-1 repetition and the last-position settling report. Gate 2 decision: whether to change either.
4. **Intervals:** Wilson or Beta for cells at the ceiling, and a hierarchical model as the primary interval where there are 10 or fewer worlds per cell.
5. **With-solver arm:** number every report and have the tool refuse a submission that misses any number. A dropped report leaves the formula satisfiable, so the solver cannot notice it; this is the failure seen in the Haiku solver pilot. Use a compact line format, and de-duplicate at width 1.
6. **Later stages:** stratify sheet statements by level and depth so that the sheet still separates strong models.

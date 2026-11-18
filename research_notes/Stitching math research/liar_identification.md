# Identifying liars among witnesses whose testimony must be mutually consistent: searching with lies, codes, Byzantine faults, diagnosis, truth discovery, and inconsistency measures

Scope note: newest results first in each section. "Peer-reviewed" = conference or journal version found; "preprint" = arXiv only, as far as this search could find. Older foundations appear only as background with their key formula. Lines starting "Implication:" map each result onto the benchmark: 6 witnesses, 0 to 2 liars, each liar telling exactly 2 false reports, about 30% of facts corroborated, and ground truth taken from a witness-level MaxSAT minimum that must be unique and equal the true liars.

The searches turned up little 2024 to 2026 work on the Rényi–Ulam game itself. Recent activity sits in feedback coding, BFT forensics and accountability, crowdsourcing with correlated or adversarial annotators, Shapley-style responsibility measures, and LLM liar-puzzle benchmarks.

---

## Q1. Rényi–Ulam searching with lies, liar games, coding with feedback: what do they imply for the number of queries needed with e lies?

### Takeaway
With a fixed number e of adversarial lies, the number of questions needed sits just above the volume (sphere-packing) bound: q ≈ log2 M + e·log2 log2 M + O(1). If instead lies are a fraction r of all answers, adaptive search with feedback works only when r < 1/3, non-adaptive (batch) search only when r < 1/4, and the 2-list-decoding threshold with feedback is 3/7. Recent work (2023 to 2025) has mostly refined the feedback-coding thresholds and query models rather than the classic game. The benchmark is a non-adaptive, one-batch setting, so the stricter non-adaptive regime is the one that applies.

### Cited Findings
- **Gupta & Zhang, ITCS 2025 (peer-reviewed, LIPIcs.ITCS.2025.60).** List decoding for codes with feedback: the 2-list decoding radius with feedback is exactly 3/7, against 1/3 for unique decoding. — [Dagstuhl LIPIcs ITCS 2025.60](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ITCS.2025.60)
  - Implication: allowing the model to output a short list (for example "{A} or {B}") effectively raises the tolerable corruption. A "list" answer format is a natural graded variant. Keep it separate from the unique-answer track, otherwise ambiguous cases leak in.
- **Gupta, Guruswami & Zhang, "Binary Error-Correcting Codes with Minimal Noiseless Feedback", STOC 2023 (peer-reviewed; arXiv 2212.05673).** Tolerates a 1/3 − ε fraction of adversarial bit flips with only O_ε(log k) feedback bits in O_ε(1) rounds. Ω(log k) feedback bits are necessary to go beyond 1/4, the no-feedback threshold. The number of rounds must grow as ε → 0. Erasures can be tolerated up to a 1 − ε fraction. Background cited there: Berlekamp (1964) proved 1/3 is optimal for feedback codes against adversarial errors. — [arXiv 2212.05673](https://arxiv.org/pdf/2212.05673); [DeepAI abstract mirror](https://deepai.org/publication/binary-error-correcting-codes-with-minimal-noiseless-feedback)
  - Implication: erasures are far cheaper than errors (a fraction 1 − ε of erasures versus 1/4 to 1/3 of errors). A "missing" or "I didn't see" report costs much less than a false one. For a harder variant, make liars state false facts rather than omit facts; for an easier control, swap lies for omissions.
  - Implication: the 1/4 (no feedback) versus 1/3 (feedback) gap predicts that an interactive variant, where the model can ask a witness a follow-up question, should be strictly easier than the static batch. If a follow-up track is ever added, it gives a measurable gap.
- **"Ulam–Rényi Games, MV-Algebras, Specker ℓ-Groups", Studia Logica (Springer), published Jan 2025 (peer-reviewed; DOI 10.1007/s11225-024-10162-w).** Studies variable-lie games on infinite search spaces. The logic of Rényi–Ulam games is Łukasiewicz infinite-valued logic. — [Springer](https://link.springer.com/article/10.1007/s11225-024-10162-w)
  - Implication: the "state of knowledge" in a lie game is a vector of per-candidate lie counts, an MV-algebra element. For the benchmark, the analogous object is, per candidate world, the number of witnesses (or reports) it contradicts. That is exactly the MaxSAT cost landscape and a natural graded scoring object (see Q7).
- **DePavia, Medrano Martín del Campo & Tani, "Error-Tolerant Exact Query Learning of Finite Set Partitions with Same-Cluster Oracle" (preprint, arXiv 2305.13402, May 2023).** Learns a set partition from "same cluster?" queries with a bounded number of adversarial errors, in a Rényi–Ulam framework, with upper and lower worst-case query bounds. — [arXiv search listing](https://arxiv.org/search/?query=%22searching+with+lies%22+OR+%22Renyi-Ulam%22+OR+%22Ulam-Renyi%22+OR+%22R%C3%A9nyi-Ulam%22+OR+%22liar+game%22&searchtype=abstract&order=-announced_date_first&size=50&abstracts=show)
  - Implication: "who was in the same room at step t" is a set partition of 5 people into 5 rooms. Sightings and alibis behave like same-cluster answers. This paper is the closest formal model for how many redundant co-location reports are needed to survive e false ones, and is worth reading in full before tuning corroboration rates.
- **Angelopoulos & Kamali, "Rényi–Ulam Games and Online Computation with Imperfect Advice" (arXiv 2301.01631, Jan 2023).** Links lying-responder games to online algorithms with erroneous advice (time-series search, online bidding, fractional knapsack). — [arXiv 2301.01631](https://arxiv.org/abs/2301.01631)
- **Fraknói, Márton, Simon & Lenger, "On the Rényi–Ulam Game with Restricted Size Queries" (arXiv 2104.01664, 2021).** With at most ℓ lies and queries of size at most k, the lower and upper bounds on the minimum number of queries differ by at most 2ℓ + 1, and the value is exact for n large relative to k. — [arXiv 2104.01664](https://arxiv.org/pdf/2104.01664)
  - Implication: small queries correspond to small testimony fragments. Each witness report touches only a few (person, room, step) cells, so expect an additive overhead of roughly 2 extra reports per tolerated lie for small-scope reports, beyond the information-theoretic minimum.
- **Background (key formulas).**
  - Volume bound for M candidates, q yes/no questions and e lies: M·Σ_{i=0}^{e} C(q,i) ≤ 2^q. The pathological-liar and fixed-lie games are compared against this sphere bound in Ellis, Ponomarenko & Yan, JCTA 2005 (arXiv math/0407504), which gives exact values for e = 1, 2. — [arXiv math/0407504](https://arxiv.org/abs/math/0407504); [JCTA](https://www.sciencedirect.com/science/article/pii/S009731650500035X)
  - Standard survey: Pelc, "Searching games with errors: fifty years of coping with liars", Theoretical Computer Science 2002 (cited in search results; not fetched).
- **Random rather than adversarial lies (noisy comparisons): Gu & Xu, "Optimal Bounds for Noisy Sorting", STOC 2023 (peer-reviewed; arXiv 2302.12440).** Each comparison is flipped independently with probability p, and I(p) = 1 + p·log2 p + (1−p)·log2(1−p) is the BSC capacity.
  - Noisy sorting needs (1 ± o(1))·(1/I(p) + 1/((1−2p)·log2((1−p)/p)))·n·log2 n comparisons.
  - Noisy binary search (predecessor search, error δ) needs (1 ± o(1))·((1−δ)·log2(n)/I(p) + 2·log2(1/δ)/((1−2p)·log2((1−p)/p))) comparisons.
  - [arXiv 2302.12440](https://arxiv.org/abs/2302.12440)
  - Implication: with random lies, the cost splits into a "capacity" term (pinning down the world) and a "confidence" term proportional to log(1/δ) (ruling out alternatives). The benchmark's adversarial-and-unique filter is a δ = 0 regime, the hardest corner. A random-lie track with probabilistic ground truth is a different and easier-to-scale design.

### Inferences
- **Scale of the inference task.** The hypothesis space for liar sets is Σ_{k=0}^{2} C(6,k) = 22, so log2 22 ≈ 4.46 bits must be "spent" on liar identity beyond what pins down the world. Adding which 2 of a liar's r reports are false (C(r,2) per liar, for example 10 when r = 5) raises the full explanation space to about 1 + 6·10 + 15·100 = 1,561 hypotheses. A volume-bound analogy says the redundancy (corroborated facts plus rule constraints) must carry at least about log2 of the number of explanations that are plausible a priori.
- **Lie rate is under the non-adaptive threshold.** Each liar lies on exactly 2 of its reports. If a liar has r ≈ 5 to 8 reports, its personal lie fraction is 25 to 40%. Across all testimony, with 2 liars and about 30 to 48 reports, the lie fraction is about 8 to 13%, well below the 1/4 non-adaptive threshold. The difficulty therefore comes from the sparse, uneven coverage of each fact (low redundancy where it matters), not from the global lie rate.
- **Interactive variant.** A follow-up-question track is the Rényi–Ulam with feedback analogue and should lower the redundancy needed.

### Gaps
- No 2024 to 2026 paper was found that gives new exact values for the classic fixed-lie Ulam game (for example e ≥ 3). The arXiv title and abstract searches returned nothing in that window.
- Spencer–Winkler "three thresholds" (1/3 adaptive, 1/4 non-adaptive, 1/2 prefix-bounded) is recalled from the literature. Only the 1/3 and 1/4 thresholds were confirmed in fetched sources (via Gupta–Guruswami–Zhang).

---

## Q2. Error-correcting-code view: identifiability as a minimum-distance condition; identification versus detection; n > 3f bounds and their analogues for consistency-based diagnosis

### Takeaway
Across coding theory, secure state estimation and system-level diagnosis, the same pattern holds:
- **Detecting** up to f corrupted sources needs "distance" at least f + 1.
- **Uniquely identifying** them needs at least 2f + 1, written as 2f-sparse observability, n ≥ 2t + 1, or honest majority.
- **n > 3f** appears only when liars can equivocate to different listeners without verifiable records. Witness testimony in the benchmark is a public, fixed transcript (a broadcast or "signed" setting), so the relevant bound is the 2f + 1 / honest-majority one.

Recent BFT forensics and accountability work also separates *proof* of culpability from *majority inference*.

### Cited Findings
- **Lewis-Pye, Neu, Roughgarden & Zanolini, "Accountable Liveness", ACM CCS 2025 (peer-reviewed; arXiv 2504.12218, IACR ePrint 2025/693).** Gives an exact parameter regime, in n and f (adversarial nodes), where liveness violations can be attributed to culprits. It shows accountable liveness is harder than accountable safety and is impossible in partial synchrony without extra timing assumptions. A third-party summary states the condition involves f < n/2; this was not verified against the paper. — [arXiv 2504.12218](https://arxiv.org/pdf/2504.12218); [LSE record (CCS 2025)](https://eprints.lse.ac.uk/129316/)
  - Implication: blaming silence (omission) is harder than blaming a provable contradiction. In the benchmark, a liar who *omits* or *refuses to place* someone should be much harder to identify than one who asserts a contradiction. Keep lies as positive false assertions in the main track.
- **Sheng, Wang, Nayak, Kannan & Viswanath, "BFT Protocol Forensics", ACM CCS 2021 (peer-reviewed; arXiv 2010.06785).**
  - Defines forensic support (m, k, d): the maximum number of Byzantine replicas under which forensics still works, the number of honest transcripts needed, and the number of culprits provably identified.
  - For PBFT, HotStuff variants and VABA, when actual faults exceed t, at least t + 1 culpable replicas can be identified (from 2t + 1 − f honest transcripts).
  - Impossibility: with 2t + 1 replicas in synchrony, no protocol can identify more than a single culprit, even with access to all replicas' states.
  - Forensic power depends on small protocol details.
  - [arXiv 2010.06785](https://arxiv.org/pdf/2010.06785)
  - Implication: there are two kinds of evidence. A **self-incriminating** liar has lies that conflict with its *own* other reports or with the world rules alone; it is identifiable regardless of corroboration, like a signed equivocation. An **externally contradicted** liar has lies that only conflict with other witnesses; identifying it needs a majority or corroboration margin. Tag every generated case by evidence type and report accuracy separately. Expect models to do far better on the self-incriminating cases.
- **Secure state estimation (Fawzi, Tabuada & Diggavi, IEEE TAC 59(6) 2014; arXiv 1205.5073).** Treats attacked sensors as errors over the reals and characterises resilience in coding terms. — [arXiv 1205.5073](https://arxiv.org/abs/1205.5073)
  - As summarised in later work: a unique reconstruction with at most s attacked sensors exists **if and only if the system is 2s-sparse observable**, meaning it stays observable after removing *any* 2s sensors (Shoukry & Tabuada 2016).
  - Computing the sparse-observability index is NP-hard.
  - Mao, Mitra, Sundaram & Tabuada show polynomial-time reconstruction when each eigenvalue is observed by at least 2s + 1 sensors and at most s are corrupted.
  - A feasible (non-minimal) solution catches all attacked sensors but may also flag clean ones.
  - [Optimal graph-search method for SSE, arXiv 1903.10620](https://arxiv.org/pdf/1903.10620); survey [Ballotta et al., "Sparsity in control problems", arXiv 2610.09787 (Oct 2026, preprint)](https://arxiv.org/pdf/2610.09787). The exact theorem text could not be extracted from either PDF in this session; the conditions come from search-result summaries.
  - Implication: this is the cleanest **worst-case uniform** condition. To identify up to f = 2 liars whoever they are and whatever they say, the world-relevant facts must remain fully determined after deleting *any* 2f = 4 of the 6 witnesses, i.e. from any 2 witnesses alone. With small fragments that is impossible. So identifiability in the benchmark is necessarily **instance-specific** (it depends on which facts the lies touch), and the per-case MaxSAT uniqueness filter is required, not optional.
  - Implication: the "feasible solution over-flags clean sensors" observation is the formal version of the false-accusation failure mode. Score over-accusation separately (see Q7).
- **System-level diagnosis (PMC model), recent line.**
  - g-good-neighbor conditional diagnosability of product networks, Information and Computation 2025 (peer-reviewed; arXiv 2503.19463). Gives sharp upper and lower bounds for lexicographic products under the PMC (mutual test) model.
  - Related 2025 TCS papers on local and extra-local diagnosability.
  - Known values from this literature: conditional diagnosability 4(n−2)+1 for hypercubes Q_n, and 8n−7 for k-ary n-cubes (k, n ≥ 4).
  - [arXiv 2503.19463](https://arxiv.org/html/2503.19463); [Inf. & Comput. 2025](https://www.sciencedirect.com/science/article/abs/pii/S089054012500077X); [k-ary n-cubes, ACM](https://dl.acm.org/doi/abs/10.1145/2348839.2348850)
  - Background, recalled and not fetched: Preparata, Metze & Chien (1967) showed one-step t-diagnosability needs n ≥ 2t + 1 units, each tested by at least t others.
  - Implication: in PMC terms, each witness "tests" the facts it reports. A liar is diagnosable only if its false reports are "tested" by enough honest coverage. The conditional-diagnosability idea ("not all neighbours of a node fail at once") corresponds to the benchmark's structural restriction (at most 2 liars, 2 lies each), which buys identifiability above the unconditional bound.
- **Byzantine background.**
  - Agreement with oral (unsigned) messages requires n ≥ 3f + 1.
  - With signed (unforgeable) messages, agreement and broadcast are possible for any number of traitors.
  - Source: Lamport, Shostak & Pease, "The Byzantine Generals Problem", ACM TOPLAS 1982 (DOI 10.1145/357172.357176), recalled. The Sheng et al. paper above restates the n versus t versus f trade-offs.
  - Implication: witnesses cannot tell different stories to different listeners (the solver sees one fixed transcript per witness), so the 3f + 1 bound does not apply. The relevant thresholds are 2f + 1 (honest majority on each contested fact) and the self-incrimination route.

### Inferences
- **Code formulation for the benchmark.** For each valid world W, define the honest-testimony vector t(W) = (t_1(W), …, t_6(W)), where t_i(W) is what witness i would truthfully report. The "code" is C = {t(W)}, with one symbol per witness. Let d be the minimum number of witness-symbols in which two worlds differing on a scored quantity (who is the culprit, who is where) disagree. Then:
  - all patterns of ≤ f lying witnesses are **detectable** iff d ≥ f + 1;
  - all patterns of ≤ f lying witnesses are **uniquely correctable** iff d ≥ 2f + 1;
  - in the combined erasure/error form, s known-unreliable (erased) witnesses plus e liars are correctable iff 2e + s < d.
  - For f = 2 and 6 witnesses, uniform identification would need d ≥ 5, which small fragments almost never reach. This explains why the generator must filter cases rather than rely on a design guarantee.
- **Instance-level condition (what MaxSAT uniqueness actually checks).** For the true world W*, the set of witnesses inconsistent with W* is exactly the true liar set L, because lies are false in W*. MaxSAT returns L uniquely iff **every other world W′ makes at least |L| + 1 witnesses inconsistent, except worlds that blame exactly L**. Equivalently, there is a margin of at least one witness against every alternative explanation. Store this margin, min over W′ of |D(W′)| − |L| where D(W′) is the set of witnesses inconsistent with W′, as a difficulty feature. Margin 1 means fragile; larger margins mean robust.
- **Per-fact majority analogue.** If two liars both assert the same false fact (coordinated framing) and only one honest witness reports the truth, blaming the honest witness costs 1 and blaming both liars costs 2. MaxSAT then returns the wrong (honest) witness. The true set is identifiable only if each colluded-on fact has at least f + 1 honest supporters, or the lie also clashes with the world rules or the liars' own reports.

### Gaps
- No 2024 to 2026 paper was found that states identification-versus-detection thresholds for *logical (SAT) testimony* specifically, as opposed to real-valued sensors, network tests or BFT transcripts. The code formulation above is an inference, not a cited theorem.
- The exact "Accountable Liveness" condition was not verified from the paper text.

---

## Q3. Model-based diagnosis and minimal hitting sets: when is the minimum-cardinality diagnosis unique and equal to the true faults? Probabilistic arguments for parsimony

### Takeaway
In Reiter-style diagnosis, the benchmark's MaxSAT ground truth is a **minimum-cardinality diagnosis**: a minimum hitting set of the witness-level conflict sets (minimal unsatisfiable groups of witnesses). The classic justification for parsimony is probabilistic: with independent, small per-component fault probabilities, minimum-cardinality diagnoses are the most probable. No recent theorem guarantees that the minimum is unique or equals the truth. It fails when lies go undetected, when conflicts are symmetric (ties), and when liars collude. Current work (2023 to 2025) concentrates on computing and enumerating diagnoses (MaxSAT, hitting sets, memory-limited search), not on identifiability.

### Cited Findings
- **Orvalho, Kwiatkowska, Janota & Manquinho, "Model-Based Diagnosis with Multiple Observations: A Unified Approach for C Software and Boolean Circuits" (preprint, arXiv 2512.02898, Dec 2025).** Combines all failing observations into a single MaxSAT formula ("guarantees consistency across observations"). Outputs only subset-minimal diagnoses, whereas other tools enumerate redundant ones. — [arXiv 2512.02898](https://arxiv.org/abs/2512.02898)
  - Implication: this is the same architecture as the benchmark's ground truth (one soft selector per component, here per witness). Its practice of enumerating *all* subset-minimal diagnoses, not just the minimum one, is the right audit. Log every subset-minimal liar set per case. Flag cases where a subset-minimal but non-minimum set (for example 2 honest witnesses instead of 1 liar) is plausible; those are ideal distractors.
- **"How should I compute my candidates? …" (arXiv 2207.12583, v2 16 May 2024).** Taxonomy and classification of diagnosis-candidate computation algorithms. — [arXiv 2207.12583](https://arxiv.org/pdf/2207.12583)
- **Rodler, "Memory-Limited Model-Based Diagnosis", IJCAI 2023 (extended abstract, peer-reviewed).** RBF-HS enumerates an arbitrary fixed number of fault explanations in best-first order. — [IJCAI 2023](https://www.ijcai.org/proceedings/2023/0789.pdf)
  - Implication: best-first enumeration gives the second-best explanation and its cost gap cheaply. Use the gap between the best and second-best liar set (in number of witnesses, or posterior probability) as the uniqueness-margin feature.
- **Minimal versus minimum diagnoses.** Every minimal-cardinality diagnosis is subset-minimal, but not conversely. A worked example shows two subset-minimal diagnoses of which only one is minimum-cardinality. MaxSAT/SAT compilation is a leading way to compute minimum-cardinality diagnoses. — [Minimal Cardinality Diagnosis with Multiple Observations (PMC open access)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8146232/); [Metodi et al., "Compiling MBD to Boolean Satisfaction", AAAI](https://cdn.aaai.org/ojs/8222/8222-13-11749-1-2-20201228.pdf)
- **Background (recalled, not fetched).**
  - Reiter, "A theory of diagnosis from first principles", AIJ 1987: diagnoses are the minimal hitting sets of the collection of conflict sets.
  - de Kleer, "Using crude probability estimates to guide diagnosis", AIJ 1990: if components fail independently with small probability p, P(diagnosis Δ) ∝ p^{|Δ|}(1−p)^{n−|Δ|}, so minimum-cardinality diagnoses dominate when p ≪ 1/2.
  - Peng & Reggia's parsimonious covering theory (1990) gives the abductive analogue.

### Inferences
**Why the minimum liar set can differ from the true liar set.** Each mode is a concrete generator check:
1. **Undetectable lie.** A liar's 2 false reports are jointly consistent with the rules and all other testimony, so some world W′ satisfies every witness and the minimum set is ∅ or smaller than L. Check: is "all testimony" satisfiable while L ≠ ∅? Reject or relabel.
2. **Symmetric conflict (tie).** Both of a liar's lies clash only with reports of the same single honest witness H, so {L} and {H} both cost 1. The uniqueness filter catches this. Expect a large rejection fraction when corroboration is low. The 30% corroboration rate is the lever that breaks these ties.
3. **Split blame.** Lie 1 clashes only with H1 and lie 2 only with H2. Blaming the liar costs 1 and blaming {H1, H2} costs 2, so the liar is correctly identified, but only by parsimony. These cases test whether the model applies Occam reasoning rather than local voting. Tag them.
4. **Collusion or framing.** Two liars assert the same false fact against one honest witness. The minimum is {H} (cost 1) instead of L (cost 2), so it is wrong. Parsimony fails because the prior assumption of independent faults is violated.
5. **Rule-mediated framing.** A lie, combined with movement or adjacency rules, makes an honest witness's *true* report look impossible. The honest witness becomes part of a conflict set without lying.

**Probabilistic check that parsimony is right *for this generator*.** The generator's prior is over {0, 1, 2} liars, not i.i.d. per witness. The likelihood of a liar set S also depends on how many ways its members could have produced the observed false reports. So the Bayesian MAP liar set need not equal the minimum-cardinality set. Concrete check:
- enumerate all 22 candidate sets S;
- for each, count the worlds and lie placements consistent with the transcript under the exact generative process;
- compute P(S | testimony);
- keep cases where MAP = minimum = true set, and store the posterior margin as a soft label.

**Complexity.** "Is there a set of ≤ k witnesses whose removal restores satisfiability?" is in NP (guess the set and a world). "Is L the *unique* minimum?" adds a coNP check (no other set of size ≤ |L| works), so it is in DP in general. With 6 witnesses this is just 22 SAT calls, so complexity is no bottleneck for the generator. A scaled variant (n witnesses, f liars) grows as Σ_{k≤f} C(n,k) SAT calls.

### Gaps
- No 2024 to 2026 paper was found with a theorem on *when the minimum-cardinality diagnosis is unique and equals the true fault set*, for example as a function of observation redundancy. This appears to be an open gap that the benchmark's generator statistics could help illustrate empirically.
- The de Kleer and Reiter formulas are recalled from the classic literature, not fetched in this session.

---

## Q4. Truth discovery and crowdsourcing with unreliable sources: identifiability and sample complexity, including adversarial or strategic workers (2024 to 2026)

### Takeaway
Statistical truth discovery identifies unreliable sources through *many items per source*. Examples are the Dawid–Skene model, spectral and co-occurrence identifiability, and adversary filtering. These methods need an honest majority and degrade under correlation: 2026 work shows conditional-independence aggregators stay suboptimal when judges are correlated. The benchmark has 6 sources, each with a handful of items, and liars who are mostly truthful (2 lies each). That is far outside the regime where reliability can be estimated statistically, so liar identification must come from hard logical constraints.

### Cited Findings
- **Berti-Equille, "Where Is the Truth When AI Agents Disagree?" (BP-TD) (preprint, arXiv 2611.04805, Nov 2026).** Adds decorrelation weights to a one-coin Dawid–Skene variational model for correlated LLM agents. Mainly a method with empirical results. — [arXiv Dawid–Skene listing](https://arxiv.org/search/?query=Dawid-Skene&searchtype=all&order=-announced_date_first&size=50)
- **Singer et al., "On the Calibration of Crowdsourcing Aggregators" (preprint, arXiv 2610.16815, Oct 2026).** Proves the Bayesian aggregator is calibrated under its own generative model, and studies when weighted majority votes can be calibrated. — [arXiv listing](https://arxiv.org/search/?query=Dawid-Skene&searchtype=all&order=-announced_date_first&size=50)
  - Implication: if models are asked for per-witness liar probabilities, calibrate them against the posterior from Q3, not against 0/1 labels alone.
- **Balasubramanian, Podkopaev & Kasiviswanathan, "Dependence-Aware Label Aggregation for LLM-as-a-Judge via Ising Models" (preprint, arXiv 2601.22336, Jan 2026).** With correlated annotators, conditional-independence methods such as Dawid–Skene can remain suboptimal as the number of judges grows; separation results are proved. — [arXiv listing](https://arxiv.org/search/?query=Dawid-Skene&searchtype=all&order=-announced_date_first&size=50)
  - Implication: colluding liars, who repeat each other's lie, form the correlated-source regime where independence-based voting fails. A "copying liars" variant is principled and should hurt models that count votes rather than reason over constraints.
- **"Dawid–Skene-model-based label-noise …" (Information Sciences, 2026, UCL repository).** The Dawid–Skene model is not strictly identifiable in general, because relabelling latent classes leaves the distribution unchanged; constraints such as diagonal dominance (workers better than chance) are needed. — [UCL Discovery PDF](https://discovery.ucl.ac.uk/10223584/1/1-s2.0-S0020025526003567-main.pdf)
  - Implication: the benchmark's equivalent of diagonal dominance is that honest witnesses outnumber liars on each contested fact, or that the rules break the symmetry. Without it, "honest" and "liar" labels can be swapped (Q3 modes 2 and 4).
- **"Incentive-Aligned Multi-Source LLM Summaries" (preprint, arXiv 2509.25184, Sep 2025).** Scores sources by agreement without ground truth (peer-prediction style) and filters unreliable ones. Robustness to adversarial or untruthful sources holds when weights are fixed before scoring. — [arXiv 2509.25184](https://arxiv.org/html/2509.25184v1)
- **An & Dasgupta, "Convergence Behavior of an Adversarial Weak Supervision Method" (preprint, arXiv 2405.16013, May 2024).** Consistency and convergence rates for a game-theoretic label combiner under log-loss. Argues Dawid–Skene-style probabilistic methods can be inconsistent for the same model class. — [arXiv listing](https://arxiv.org/search/?query=Dawid-Skene&searchtype=all&order=-announced_date_first&size=50)
- **Ibrahim, Fu et al., "Learning From Crowdsourced Noisy Labels: A Signal Processing Perspective" (preprint/survey, arXiv 2407.06902, 2024).** Spammers have rank-one confusion matrices (all columns identical), which second-order spectral methods can flag. Adversaries are treated as outliers to filter. — [arXiv 2407.06902](https://arxiv.org/pdf/2407.06902)
- **Background.**
  - Jagabathula, Subramanian & Venkataraman, JMLR 18(93), 2017: identifies unreliable honest workers, deterministic-strategy workers and worst-case "sophisticated" adversaries, under the key assumption that **honest workers are the majority**. — [JMLR 2017](https://jmlr.org/papers/v18/15-650.html)
  - Ma & Olshevsky, NeurIPS 2020: adversarial crowdsourcing as robust rank-one matrix completion, trimming the F largest and smallest values. — [NeurIPS 2020](https://proceedings.neurips.cc/paper_files/paper/2020/file/f86890095c957e9b949d11d15f0d0cd5-Paper.pdf)
  - Pairwise co-occurrence identifiability without third-order moments (arXiv 1909.12325). — [ar5iv 1909.12325](https://ar5iv.labs.arxiv.org/html/1909.12325)
  - Gao & Zhou minimax theory: majority voting is inconsistent when most workers are spammers, while the Dawid–Skene estimator still works (via [JMLR summary in search](https://jmlr.org/papers/v18/15-650.html)).
  - Xiao et al., "A Truth Discovery Approach with Theoretical Guarantee", KDD 2016: asymptotic consistency via MLE. — [ACM DL](https://dl.acm.org/doi/10.1145/2939672.2939816)

### Inferences
- **Two regimes, two reasoning skills.** Statistical source reliability needs Θ(log(1/δ)/gap²)-type item counts per source, which the benchmark does not provide. Benchmark liars are 75 to 90% accurate per report, so their accuracy profile is close to honest witnesses'. A model that tries "who seems least reliable overall" should fail. Correct identification needs locating the conflict sets. This makes a good diagnostic: compare models' accuracy on cases where the liar has *more* reports (lower lie fraction, statistically harder) against cases where it has fewer.
- **Baselines to report.** "Blame the witness with the most pairwise contradictions" (vote-counting baseline) versus the MaxSAT truth. A gap between the two shows the benchmark is testing parsimony and constraint reasoning, not counting.

### Gaps
- No 2024 to 2026 theory paper was found that gives identifiability or sample-complexity guarantees for Dawid–Skene-type models with a bounded number of *adversarial* workers. The adversarial-worker theory found is 2017 to 2021.
- Exact minimax rates (Gao–Zhou, Zhang–Chen–Zhou–Jordan) were not re-fetched.

---

## Q5. Belief merging, inconsistency measures, argumentation: graded "how much is each witness to blame" scores

### Takeaway
Inconsistency-measurement work in KR and databases gives ready-made graded blame scores:
- the minimal-inconsistent-subset (MI) Shapley value, where each minimal conflict splits one unit of blame equally among its members;
- repair- or hitting-set-based measures, whose value is the minimum number of items to delete, i.e. the MaxSAT optimum;
- tractable minimal-support-based responsibility measures (PODS 2025).

Variants that treat some formulas as indisputable match the benchmark's split between hard world rules and soft witness testimony.

### Cited Findings
- **Bienvenu, Figueira & Lafourcade, "Shapley Revisited: Tractable Responsibility Measures for Query Answers", PODS 2025 (peer-reviewed; extended journal version arXiv 2503.22358, v3 Jan 2026).** Shapley-based responsibility is #P-hard even for simple queries. Proposes **weighted sums of minimal supports (WSMS)**, each provably the Shapley value of a suitable game, tractable in data complexity for all unions of conjunctive queries. — [arXiv 2503.22358](https://arxiv.org/abs/2503.22358)
  - Implication: replace "query answer" by "inconsistency" and "minimal supports" by "minimal conflict sets of witnesses". A WSMS-style witness blame (sum over minimal conflict sets containing the witness, weighted by 1/|set| or another weight) is cheap to compute for 6 witnesses. It also has a Shapley interpretation, so it is defensible as a partial-credit reference.
- **Corea, Kampik & Potyka, "Privacy-Preserving Inconsistency Measurement" (preprint, arXiv 2505.23825, May 2025).** Measures the inconsistency of two agents' combined knowledge bases via secure multi-party computation. — [arXiv listing](https://arxiv.org/search/?query=inconsistency+measure&searchtype=title&order=-announced_date_first&size=50)
- **Mohapatra, Gilad, He & Kimelfeld, "Computing Inconsistency Measures Under Differential Privacy" (preprint, arXiv 2502.11009, Feb 2025).** Uses conflict-graph statistics; some measures are intractable or highly sensitive. — [arXiv listing](https://arxiv.org/search/?query=inconsistency+measure&searchtype=title&order=-announced_date_first&size=50)
- **Weinzierl & Corea, "(Neural-Symbolic) Machine Learning for Inconsistency Measurement" (preprint, arXiv 2502.02963, Feb 2025).** Regression and neural models predict inconsistency degrees, with rationality postulates as symbolic constraints. — [arXiv listing](https://arxiv.org/search/?query=inconsistency+measure&searchtype=title&order=-announced_date_first&size=50)
- **"The Shapley Value in Database Management" (survey, arXiv 2401.06234, Jan 2024).** Responsibility for inconsistency combines (1) an inconsistency measure and (2) a sharing rule (Shapley), used to prioritise facts for explanation and repair. — [arXiv 2401.06234](https://arxiv.org/pdf/2401.06234)
- **Livshits & Kimelfeld, "The Shapley Value of Inconsistency Measures for Functional Dependencies", LMCS 2022 (peer-reviewed; arXiv 2009.13819).** Tractability dichotomies. Shapley values are polynomial for I_MI (number of violations) and I_P (number of problematic facts); other measures are intractable and approximation is studied. — [arXiv 2009.13819](https://arxiv.org/html/2009.13819v4); [LMCS](https://lmcs.episciences.org/8618/pdf)
- **Livshits, Kochirgan, Tsur, Ilyas, Kimelfeld & Roy, "Properties of Inconsistency Measures for Databases", SIGMOD 2021 (arXiv 1904.06492).** Covers repair-based measures (minimum number of deletions to restore consistency) and rationality postulates. — [arXiv 1904.06492](https://arxiv.org/pdf/1904.06492)
  - Implication: the benchmark's MaxSAT objective is exactly a repair-based inconsistency measure at witness granularity (I_R = minimum number of witnesses to delete). A model's proposed liar set can be scored by whether it is a valid repair, and by its excess cost over I_R.
- **Culpability in rule bases with indisputable facts (Corea & Thimm line; arXiv 1911.08872, 2103.01108).** The plain Shapley value spreads blame evenly in cases where that seems wrong. An "adjusted" Shapley value treats facts as indisputable and never deletes them when measuring culpability. — [arXiv 1911.08872](https://arxiv.org/html/1911.08872); [arXiv 2103.01108](https://arxiv.org/pdf/2103.01108)
  - Implication: compute blame with world rules (movement, one-room-at-a-time) as hard, non-player constraints, and only witnesses as players. Otherwise the rules absorb blame.
- **Background: Hunter & Konieczny, Shapley inconsistency values (KR 2008; AIJ 2010).**
  - MI-Shapley blame of a formula α is S(α) = Σ_{M ∈ MI(K), α ∈ M} 1/|M|.
  - A formula in no minimal inconsistent subset gets zero blame.
  - Computing inconsistency values is at least FNP-hard (contains SAT).
  - Grant & Hunter use Shapley for the "expected blame" of each statement.
  - [Hunter KR 2008 PDF](http://www0.cs.ucl.ac.uk/staff/A.Hunter/papers/kr08.pdf); [Shapley Inconsistency Values (Semantic Scholar)](https://www.semanticscholar.org/paper/Shapley-Inconsistency-Values-Hunter-Konieczny/6b1b2ccf9bec4b269809c46d878340878ab2962d)
  - Implication: per case, compute witness-level minimal conflict sets (group MUSes, i.e. minimal sets of witnesses inconsistent with the rules) and MI-Shapley blame per witness. In well-formed cases the true liars have strictly the highest blame. Cases where an honest witness's blame is at least a liar's blame are hard or ambiguous. Use the blame gap as a difficulty score and blame-weighted partial credit as a secondary metric.

### Inferences
- **Belief merging connection.** Distance-based IC merging with Hamming distance and Sum aggregation picks worlds minimising total *report-level* disagreement. Witness-level MaxSAT minimises the *number of disagreeing witnesses*, which is closer to a drastic-distance or "count the sources" merging operator. The two can disagree. One liar with 2 lies costs 2 under report-level Sum but 1 under witness-level counting, while two honest witnesses each with 1 conflicting report cost 2 under both. A useful robustness check is to keep only cases where report-level and witness-level optima agree, or deliberately include disagreeing cases as a harder "aggregation-sensitive" split. This combines the cited repair-measure work with standard merging definitions; no 2024 to 2026 merging paper on it was found.
- **Argumentation.** Each witness's reports can serve as arguments, with attacks between contradictory reports. The grounded or preferred extension then corresponds to consistent subsets of witnesses. This is an alternative explanation format for asking models to justify an accusation. No recent paper was fetched on this.

### Gaps
- No 2024 to 2026 KR/IJCAI/AAAI paper was found on *source-level* or *agent-level* culpability (blaming agents who contribute several formulas) as distinct from formula-level blame. The witness-as-player adaptation is an inference.
- No recent belief-merging papers specific to testimony were found in this search.

---

## Q6. Adversarial (framing) liars versus random liars, and the computational complexity of liar identification

### Takeaway
Adversarial lies are far costlier to tolerate than random ones: thresholds of 1/3 (with feedback) and 1/4 (without), against a capacity-based O(log(1/δ)) overhead for random noise. Strategic liars effectively double their influence: k liars distort outcomes like 2k honest deviations in facility location. Identification is NP-hard in general (sparse observability, minimum-cardinality diagnosis, inconsistency values, liar's domination). Recent LLM evidence (2024 to 2026) shows models over-accuse honest sources and struggle with the implications of false statements.

### Cited Findings
- **Nik Khah, "Easy to Catch a Liar, Hard to Clear an Honest One: Language Models Diagnosing a Corrupted Reward Channel from a Verified Record" (preprint, arXiv 2609.17226, Sep 2026).**
  - Setup: a two-option game in which a lying reporter and an honest one produce identical histories until one verified record is added.
  - Results: three frozen large models catch liars almost perfectly but call honest reporters liars 26 to 58% of the time (Qwen-72B 38% / 58%, Llama-70B 26% / 48%, no-change / payout-shift conditions).
  - When the answer is printed in the prompt the models score 0.96 to 1.00, so the failure is in applying evidence, not reading it.
  - The bias follows surface cues such as which round is named or which letter means "honest".
  - [arXiv 2609.17226](https://arxiv.org/abs/2609.17226)
  - Implication: expect a strong over-accusation bias. Report the false-accusation rate (honest witnesses named as liars) and the 0-liar-case accuracy as headline metrics. Randomise witness names and order, and the position of the incriminating report, to detect surface-cue reliance.
- **Gruszecki & Anshelevich, "Strategic Facility Location with Limited Liars" (preprint, arXiv 2604.16829, Apr 2026).** With k of n clients strategically misreporting, Nash equilibria are within a factor (n + 2k)/(n − 2k) of optimum, and the bound is nearly tight. — [arXiv title listing](https://arxiv.org/search/?query=liar&searchtype=title&order=-announced_date_first&size=100&abstracts=show)
  - Implication: the "2k" shows each strategic liar can shift an aggregate as if two honest votes flipped (remove one honest vote, add one adversarial). This matches the collusion mode in Q3: to out-vote framing, honest corroboration on a contested fact must exceed 2× the number of colluding liars' net effect. A "framing" variant, where liars coordinate to place an innocent person at the crime scene, should require noticeably higher corroboration to stay identifiable.
- **Liar's vertex-edge domination: NP-complete on unit disk graphs with a PTAS (arXiv 2509.11775, Sep 2025); linear time on block and proper interval graphs, NP-complete on undirected path graphs (arXiv 2507.04721, Jul 2025); (1/2)(1/8 − ε)·ln|V| inapproximability (arXiv 2310.07465, 2023).** Bhattacharya & Paul, preprints. — [arXiv title listing](https://arxiv.org/search/?query=liar&searchtype=title&order=-announced_date_first&size=100&abstracts=show)
  - Implication: liar's domination asks for sensor (witness) placements that still locate an event when one sensor may lie. Its NP-hardness says *designing* testimony coverage that guarantees identifiability is hard in general. The benchmark's generate-and-filter approach is a reasonable substitute for constructive design.
- **Mondorf & Plank, "Liar, Liar, Logical Mire: A Benchmark for Suppositional Reasoning in LLMs" (TruthQuest), EMNLP 2024 (peer-reviewed; arXiv 2406.12546).** 2,400 knights-and-knaves problems varying in the number of characters and statement types. Llama 3 and Mixtral-8x7B struggle. Weaker models make diverse errors; stronger models mainly fail at deducing the implications of *false* statements. — [arXiv 2406.12546](https://arxiv.org/abs/2406.12546); [ACL Anthology](https://preview.aclanthology.org/credits/2024.emnlp-main.404)
  - Implication: the benchmark's liars are partial (mostly truthful), unlike knights and knaves (always lying), so it tests a harder skill: localising *which* statements are false. TruthQuest's error taxonomy (failing to propagate the consequences of a false statement) is a useful template for classifying model errors.
- **Secure state estimation complexity.** Computing the sparse-observability index is NP-hard; polynomial time is possible under eigenvalue observability by at least 2s + 1 sensors (search-result summaries; see Q2). — [arXiv 1903.10620](https://arxiv.org/pdf/1903.10620)
- **Inconsistency measures.** Computing them is at least FNP-hard (contains SAT); Shapley-based responsibility is #P-hard (Q5). — [Hunter KR 2008](http://www0.cs.ucl.ac.uk/staff/A.Hunter/papers/kr08.pdf); [arXiv 2503.22358](https://arxiv.org/abs/2503.22358)
- **Random-lie baseline.** Gu & Xu's capacity bounds (Q1) quantify the cheaper random-noise case. — [arXiv 2302.12440](https://arxiv.org/abs/2302.12440)

### Inferences
- **Adversarial versus random liar variants for the generator.**
  - *Random liar:* 2 reports flipped uniformly. Many such lies are undetectable or trivially detected.
  - *Plausible liar:* lies chosen to be consistent with the rules in isolation (no self-incrimination).
  - *Framing liar:* lies chosen to push the inferred culprit toward an innocent person.
  - *Colluding liars:* 2 liars repeat the same false fact.

  Each step should lower the identifiable-case yield and model accuracy. Report the generator's acceptance rate per variant as a "how hard is it even to make a fair case" statistic.
- **Complexity shape.** For general n and f, deciding unique-minimum identifiability needs one NP and one coNP check (DP). It is trivially brute-forceable at n = 6, f ≤ 2 (22 subsets). A scaled variant (more witnesses, f = 3) would raise the enumeration cost combinatorially while staying solvable.

### Gaps
- No 2024 to 2026 theoretical paper was found that directly compares adversarial "framing" liars with random liars in a logical-testimony (SAT) setting.
- The exact definition of liar's domination (double domination plus every pair dominated by at least 3) is recalled from Slater (2009) and not verified here.
- Xie et al. 2024 on knights-and-knaves memorisation in LLMs (believed to be arXiv 2410.23123) was not verified in this session and is not cited above.

---

## Q7. How to measure a model's liar identification well (objective item)

### Takeaway
Exact-match accuracy on the liar set is not enough. The literature points to six measurements:
1. False accusation separately from misses (LLMs over-accuse).
2. Results stratified by the true number of liars, 0, 1 or 2 (the 0-liar case is the over-accusation probe).
3. Validity and optimality of the proposed set as a repair, i.e. does removing it restore consistency, and is it minimum.
4. Graded blame via MI-Shapley or WSMS.
5. Calibration of per-witness probabilities against the generator's posterior.
6. Robustness to surface-cue permutations.

### Cited Findings
- Honest-reporter false-accusation rates of 26 to 58% in frontier-scale open models, with near-perfect liar catching, argue for asymmetric metrics. — [arXiv 2609.17226](https://arxiv.org/abs/2609.17226)
- A feasible but non-minimal explanation catches all attacked sources yet may flag clean ones (secure state estimation), so "contains all liars" is a weak criterion on its own. — [arXiv 1903.10620](https://arxiv.org/pdf/1903.10620)
- Repair-based inconsistency measures (the minimum number of deletions restoring consistency) give a principled cost for any proposed set. — [arXiv 1904.06492](https://arxiv.org/pdf/1904.06492)
- MI-Shapley and WSMS responsibility give graded, axiomatically motivated per-source blame. — [Hunter KR 2008](http://www0.cs.ucl.ac.uk/staff/A.Hunter/papers/kr08.pdf); [arXiv 2503.22358](https://arxiv.org/abs/2503.22358)
- Calibration theory for aggregators: Bayesian aggregators are calibrated under their own generative model; weighted majority votes generally are not. — [arXiv 2610.16815 (listing)](https://arxiv.org/search/?query=Dawid-Skene&searchtype=all&order=-announced_date_first&size=50)
- Error analysis by type of false-statement reasoning failure. — [TruthQuest, arXiv 2406.12546](https://arxiv.org/abs/2406.12546)

### Inferences (recommended metric suite)
1. **Primary:** exact liar-set match ∧ correct culprit (joint), reported separately for 0, 1 and 2 true liars, plus the unweighted macro average over the three strata so base rates don't dominate.
2. **Per-witness confusion over 6 × N labels:** false-accusation rate (honest named) and miss rate (liar not named) reported separately, plus Matthews correlation coefficient. Report the 0-liar specificity explicitly.
3. **Repair validity score:** is the model's set S a valid repair (remaining testimony satisfiable with the rules)? Is |S| minimum? Categories: correct; valid but not minimum (over-blame); valid minimum but wrong (only possible if the uniqueness filter failed, so it doubles as a generator sanity check); invalid (under-blame). One MaxSAT/SAT call per answer.
4. **Graded blame:** score the model's ranking or probabilities of witnesses against MI-Shapley or WSMS blame, for example with Spearman correlation or the NDCG of naming true liars first. Give partial credit when a model names a witness with high but not maximal blame.
5. **Report-level localisation:** ask the model to name the false reports (2 per liar) and compute report-level F1. This separates "guessed the liar" from "found the contradiction" (TruthQuest's finding that models misread the implications of false statements).
6. **Calibration:** elicit P(liar) per witness. Score with Brier and log loss against the exact generator posterior (Q3), not just 0/1 truth.
7. **Robustness:** re-score each case under witness-name permutation, report-order shuffles and answer-label swaps. The answer should be invariant (motivated by the surface-cue findings).
8. **Difficulty covariates for analysis:** MaxSAT margin (second-best minus best witness count), blame gap, evidence type (self-incriminating or externally contradicted), corroboration count on each lied-about fact, and liar variant (random, plausible, framing, colluding).

### Gaps
- No paper was found that proposes a standard metric suite specifically for "identify the unreliable sources in a logically constrained testimony set" for LLMs. The suite above is assembled from the cited components and is a recommendation, not an established standard.

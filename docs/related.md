# Related work, and how Stitching differs

**Verdict.** None of the seven named works does any of the four intended contributions:

- solver-exact certainty labels with over- and under-claiming measured;
- a snap point over evidence prefixes;
- an erasure dial;
- evidence-volume scaling with a solver arm.

The project goes ahead. Reading was done 2026-11-14 by three research passes. WitnessDrift and ZebraLogic were read in full; the rest were read from the arXiv full text. One extra paper was found along the way and is listed at the end.

- **WitnessDrift** (M. Hammas, 2026). *A Kaggle dataset (CC BY 4.0), not a paper.*
  - Setup: synthetic events with 3–6 *named*, partly-wrong witnesses. The targets are per-witness reliability scores (hand-weighted sums over a distortion list) and a timeline.
  - Ground truth: generator arithmetic, checked by a verifier that does not import the generator.
  - No model results are reported, and there are no evidence prefixes, no ambiguity dial and no solver.
  - Shared theme: who to trust. Not shared: method.
  - We copy the independent verifier: our parser re-derives every clause from the rendered text.
- **ZebraLogic** (Lin et al., ICML 2025, arXiv 2502.01100).
  - Setup: logic-grid puzzles kept *uniquely solvable by construction*, with minimal (irredundant) clue sets certified by a SAT solver.
  - Difficulty is measured as search space (N!)^M and as Z3 conflicts.
  - It never asks what is undetermined, scales world size rather than evidence volume, and has no solver arm.
  - We borrow solver-side hardness as a covariate.
- **MuSR** (Sprague et al., ICLR 2024).
  - Setup: long GPT-4-written murder mysteries built from gold facts, answered as multiple choice with no "undetermined" option.
  - Truth rests on soft commonsense, and faithfulness to the facts is checked empirically.
  - The closest thing to a tool arm is PAL (translate to Python) on its team-allocation task.
- **TruthQuest** (Mondorf & Plank, EMNLP 2024, "Liar, Liar, Logical Mire").
  - Setup: knights-and-knaves puzzles with 3–6 characters, encoded as exact SAT, keeping only puzzles with a unique solution.
  - Liars are hard constraints. In our Stage 3 they are soft (MaxSAT), and we score the minimum set of liars.
- **"When Truth Is Distributed" / TIDE** (Yan et al., arXiv 2608.03421). This is the nearest on "unknown" answers and liars.
  - Setup: five LLM agents pool partial observations. UNKNOWN votes are allowed, and there is one deceiver.
  - Missing: solver labels, per-statement certainty, and any scoring of which witness lied.
  - Our reading of their App. A.3: the deception condition leaves two coherent worlds under their one-liar assumption, which is exactly the non-unique case our MaxSAT ground truth flags.
- **InferLink** (Ko et al., ICML 2026, arXiv 2603.18382, "From Weak Cues to Real Identities").
  - Setup: de-anonymisation by linking weak cues across tables, with a unique match by construction and success-only scoring.
  - It shares the anonymised-fragment theme but does not control how many people a cue fits.
- **"Modeling Fair Play in Detective Stories"** (Wagner, Keydar & Abend, arXiv 2507.13841; v2 retitled "The Challenge and Reward of Fair Play in Narrative").
  - Setup: readers report probabilistic beliefs after every paragraph of a detective story.
  - Curves are anchored to when the story *reveals* the culprit, not to when the culprit becomes *deducible*. The deducibility point is implicit in their ideal reader but never computed.
  - This is the conceptual neighbour of our snap point. We compute that point exactly.

**What is new here:**
1. Every statement gets a solver-exact label, including *open*, so over- and under-claiming are measured rather than inferred.
2. The snap point is the exact first prefix at which the answer is unique, and queries straddle it.
3. The erasure dial fixes how many suspects each description fits (1, 2 or 3), at matched distance to the snap point.
4. Evidence volume scales independently of world size, from tens to thousands of fragments. This is tested both with a solver arm that the model must translate into, and against a translator ceiling.
5. Lying witnesses are resolved by MaxSAT, with non-unique minimum sets flagged.

**Found along the way:**
- **Steging, Renooij & Verheij** (ICAIL 2025, arXiv 2505.01539) is the closest on witness testimony. It uses witness-attack puzzles from argument graphs with binary yes/no answers, scaling to 25–50 arguments. It has no "undecided" label, no prefixes and no tool arm.
- **Not yet read:** QuestBench (2503.22674), SATBench (2505.14615), HiddenBench, and Richardson & Sabharwal (AAAI 2022).

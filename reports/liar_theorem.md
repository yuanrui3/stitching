# When is the smallest set of liars the true one?

Notes for Stitching's Stage 3, 2026-12-07. The checks come from `scripts/math_checks.py --part liars` (in `reports/math_checks.json`), `scripts/stage3_baselines.py` and `stitch/liar_labels.py`. The related literature is in `reports/Stitching math research.md`.

## Setting

Witnesses W, with |W| = n, each give testimony T_w: a set of constraints on a hidden world. Cons(X), for X ⊆ W, means that the world's rules together with the testimony of the witnesses in X have a model (a consistent account).

Cons is **monotone**: if X ⊆ Y and Cons(Y), then Cons(X). Dropping witnesses never creates a contradiction. Nothing else about the constraints is used, so everything below holds for any monotone consistency check.

L ⊆ W is the true set of liars, with |L| = f, and H = W \ L the honest witnesses. Honest testimony is true, so Cons(H) holds.

The reader is told the rule that defines the liars: **the smallest set of witnesses whose testimony must be set aside so that the rest is consistent.** The benchmark keeps a case only when that set is unique and equals L.

A set M ⊆ W is a **minimal inconsistent set** (MIS) if ¬Cons(M) and Cons(M \ {w}) for every w ∈ M.

## The characterisation

**Lemma (hitting sets).** Cons(W \ Z) holds if and only if Z meets every MIS.

*Proof.* By monotonicity, W \ Z is inconsistent exactly when it contains an MIS, that is, when some MIS misses Z. ∎

So the feasible removal sets are exactly the hitting sets of the MIS family, and the minimum liar sets are its minimum hitting sets. This is Reiter's duality between conflicts and diagnoses. With 6 witnesses, all 63 subsets can simply be checked.

**Theorem.** Let n ≥ f + 2. L is the unique minimum liar set if and only if, for every non-empty A ⊆ L and every B ⊆ H with |B| = |A|, the testimony of A ∪ (H \ B) is inconsistent.

In words: swapping any group of liars back in, in exchange for setting aside the same number of honest witnesses, must always leave a contradiction.

*Proof.*

(⇐) Take any Z ≠ L with |Z| = f, and let A = L \ Z. Since |Z| = |L| and Z ≠ L, A is non-empty. Let B = Z ∩ H, so |B| = |A|. The witnesses kept are W \ Z = A ∪ (H \ B), which is inconsistent by assumption, so Z is not a feasible removal set.

Now take any Z with |Z| < f. Extend it to some Z′ ⊇ Z with |Z′| = f and Z′ ≠ L. This is possible because |H| ≥ 2: add at least one honest witness. If Z were feasible, Z′ would be too, by monotonicity, contradicting the first case. L is feasible, since its complement H is consistent. So the minimum is f and L is the only set achieving it.

(⇒) If some A and B break the condition, then Z = (L \ A) ∪ B is a second feasible set of size f, so the minimum is not unique (or is smaller than f). ∎

## Refutation redundancy: two simple bounds

For a liar a, let

  ρ(a) = min{|B| : B ⊆ H, Cons({a} ∪ (H \ B))},

the fewest honest witnesses that must be set aside before a's testimony fits. Set ρ(a) = ∞ if a's testimony contradicts itself.

**Corollary 1 (necessary).** If L is the unique minimum, then ρ(a) ≥ 2 for every liar a.

*Proof.* Apply the theorem with A = {a} and |B| = 1. ∎

In words: a lie contradicted by a single honest witness is a tie. Drop the liar, or drop that witness; both repairs cost one.

**Corollary 2 (sufficient).** If ρ(a) ≥ f + 1 for every liar a, then L is the unique minimum.

*Proof.* Suppose Cons(A ∪ (H \ B)) for some non-empty A ⊆ L and |B| = |A| ≤ f. Pick a ∈ A. By monotonicity Cons({a} ∪ (H \ B)), so ρ(a) ≤ |B| ≤ f, a contradiction. ∎

**Neither bound is tight on its own** (two liars a, b; honest witnesses h1–h4; the listed sets are the MISes):

- *ρ ≥ 2 is not sufficient.* With MISes {a, h1}, {a, h2}, {b, h1}, {b, h2}, both liars have ρ = 2. Yet {h1, h2} hits every MIS just as {a, b} does, so the minimum is not unique.
- *ρ ≥ f + 1 is not necessary.* With MISes {a, h1}, {a, h2}, {b, h3}, {b, h4}, both liars have ρ = 2 < 3. Yet {a, b} is the only hitting set of size 2.

The exact condition is the theorem's joint condition, or equivalently, that L is the unique minimum hitting set of the MIS family.

## Where this sits

- **Coding and attack-resilient estimation.** Correcting f errors needs minimum distance 2f + 1. A state can be reconstructed with up to s attacked sensors exactly when it stays observable after removing any 2s sensors (Fawzi, Tabuada and Diggavi). Corollary 2 is the testimony version, applied lie by lie: each lie must be refuted by testimony that survives the removal of any f honest witnesses.
  - Those results are uniform: they hold whoever the liars are. With 6 witnesses and small fragments, a uniform guarantee is out of reach, because any 2 witnesses would have to pin down the world alone. So identifiability here is case by case, and the generator filters cases.
- **Byzantine agreement.** Its n > 3f bound does not apply, because each witness gives one fixed transcript and cannot tell different listeners different stories.
- **Byzantine fault forensics** separates culprits convicted by their own contradictory messages from culprits inferred from an honest majority. Here that is ρ = ∞ against finite ρ.
- **Novelty.** The research survey found no 2024–2026 statement of this condition for consistency-based testimony. The result is elementary: it follows from monotonicity and hitting-set duality. Its value is as an exact, cheap test for building identifiable cases, not as deep mathematics.

## Checks on the 360 built Stage 3 cases (dev and test)

| liars | cases | share of random draws accepted | theorem's condition holds | ρ = 2 | ρ = 3 | ρ = 4 | ρ = 5 | contradicts themself | every liar ρ ≥ f + 1 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 120 | 87% | 120 | 17 | 31 | 23 | 14 | 35 (29%) | 120 |
| 2 | 120 | 83% | 120 | 36 | 74 | 67 | – | 63 (26%) | 91 |

- **The theorem's condition holds in every built case**, as it must, since the generator keeps a case only if the minimum liar set is unique and correct. That is an independent check on the MaxSAT ground truth.
- **29 of the two-liar cases rest on the joint condition alone.** In these, some liar has ρ = 2 and only parsimony picks them out. These are Stage 3's hardest cases.

The shallowest check that finds exactly the true liars (`stitch/liar_labels.py`):

| liars | each witness alone | pairs of witnesses | three or more witnesses |
|---|---|---|---|
| 1 (120 cases) | 35 | 74 | 11 |
| 2 (120 cases) | 14 | 94 | 12 |

On the 270 test cases, model-free strategies scored with the model scorer find the exact liar set as follows:

| strategy | exact liar set |
|---|---|
| name nobody | 33% |
| check each witness alone | 46% |
| check every pair of witnesses | 97% |

(`reports/stage3_baselines.md`)

## What this gives the benchmark

1. **A direct test for identifiable cases.** Check the 63 subsets, or the theorem's swaps, instead of relying only on MaxSAT returning a unique optimum. Both are now run, and they agree on all 360 cases.
2. **Knobs for harder splits**, each a Gate 2 decision:
   - require every liar's ρ to be finite, so no liar contradicts themself;
   - require some liar with ρ = 2 (cases that rest on parsimony);
   - require the "three or more witnesses" route.
3. **Graded scoring that follows from the structure** (already in the Stage 3 summary):
   - whether the named set is a valid repair (a hitting set of the MISes);
   - the share of Shapley blame it captures;
   - results by liar kind (contradicts themself, ρ = 2, ρ ≥ 3).

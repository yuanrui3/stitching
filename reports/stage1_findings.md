## Findings (the full grid for all three models)

Hand-written on 2026-11-25, updated 2026-12-17 when Opus's grid was completed. Every number below is in the generated tables of this report, in `runs/<run>/explore.md` or in `reports/translation_drops.md`. Opus has no solver arm or effort check; the budget did not cover them.

0. **Opus is at the ceiling as well.**
   - Opus gets 99% of verdicts right, 96% of items with all 12 sheet answers right, and 99% of accounts valid, level with Haiku. Its verdicts are right from the snap point onwards in 179 of 180 case-and-rendering sequences.
   - Formal rendering makes no difference to it (+0.3 points [−0.3, +1.0]), so prediction 4 holds for Opus.
   - Prediction 1 holds for Opus's sheet only on rates of about 1%, so it says little. Prediction 2 fails for Opus as for the others.
   - Stage 1 therefore separates Gemini from the Claude models, but not the two Claude models from each other.
   - Thinking harder (`high`) moves Haiku only a little: fully right 94.2% → 96.7% (+2.5 points [+0.8, +4.6]), with a median of 5,552 output tokens against 4,408.

1. **Haiku is at the ceiling of Stage 1, so the dials cannot move it.**
   - Haiku gets 99% of verdicts right, 95% of items with all 12 sheet answers right, and 99% of accounts valid.
   - Neither width, distance from the snap point nor rendering shifts it by more than its CIs.
   - Predictions 1, 2 and 4 fail for Haiku for that reason. Prediction 4 misses narrowly: formal minus plain is −0.3 points [−1.4, +0.8], just below the plan's 0 bound.
   - Its rare errors are not random. In a world-clustered model, sheet errors concentrate on facts that unit propagation cannot derive (odds ratio 0.09 [0.03–0.31]).

2. **Gemini, at its default thinking level, is far from the ceiling.**
   - Gemini gets 36% of verdicts right, 10% of items with all 12 sheet answers right, and 19% of accounts valid.
   - Before the snap point it names a culprit on about 78% of items (555 of them).
   - A third of those over-claims (167 of 555) name a suspect the reports have already ruled out, and only 67 of the 555 come with a valid account. So Gemini is mostly not "finding one consistent story and stopping"; it is dropping or misreading reports.
   - Its answers are often incoherent with each other. 10% of its settled sheet answers and 10% of its named culprits contradict its own account. In 175 of 180 case-and-rendering sequences, it names a culprit at one offset and drops that name at a later one, although the set of possible accounts only shrinks as reports arrive.

3. **Proof depth explains the difficulty better than erasure width does.**
   - In Gemini's world-clustered model, the odds of a correct settled sheet answer fall with the number of unit-propagation rounds the fact needs: 0.35 at depth 2–3, 0.30 at 4–6 and 0.16 at 7+.
   - They fall to 0.15 when propagation cannot derive the fact at all (all relative to depth 0–1).
   - Width 3 still adds a smaller effect of its own (0.44).
   - Prediction 2 (width 2 easier than width 3) fails for both models: Gemini's sheet difference is +6.0 points [+0.9, +11.4], but its verdict difference, +2.5 [−4.4, +10.0], has a CI that includes 0. See `reports/math_notes.md`, sections 2–3.

4. **Formal notation helps Gemini a lot, more than the plan predicted.** For Gemini, formal minus plain verdict accuracy is +10.8 points [+6.8, +14.7], just above the plan's 10-point bound, so prediction 4 fails on the high side.

5. **Effort is the largest single lever for Gemini.**
   - At thinking level `high` (221 of the 240 planned items; owner stopped the run when Google's prepaid credit ran out), Gemini's verdict accuracy rises from 33.0% to 82.4% on the same items (+49.3 points [+42.4, +56.8]).
   - Its fully-right rate rises from 10.0% to 47.1%, and its median output grows from 2,635 to 13,955 tokens.
   - The pre-registered results stay at `medium` as planned. Read Gemini's medium numbers as a default-effort result, not as its ceiling.

6. **The solver tool lifts the weak model to the ceiling and leaves the strong one where it was.**
   - On the same 240 items, Gemini goes from 9.6% to 90.8% fully right. Haiku goes from 94.2% to 94.2%, with a small loss in account validity (−2.9 points [−5.4, −0.4]).
   - Counted by meaning, translations keep nearly every report: Haiku 94% in plain English and 100% in formal notation, Gemini 99% and 100%.
   - The losses are concentrated. Haiku drops whole blocks of reports in a few items; Gemini loses only plain-English absences ("nobody was in X").
   - When a translation preserves the answers, the models are fully right 99% (Haiku) and 93% (Gemini) of the time; when it does not, 44% and 30%. This is the mechanism behind prediction 3, which Stage 2 tests at scale.

Not run for lack of budget: Opus's solver arm and Opus's effort check. Projected costs are in `reports/cost_projection.md`.

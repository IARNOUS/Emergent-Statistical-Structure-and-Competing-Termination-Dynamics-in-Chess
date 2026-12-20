# Expanded late-game analysis and manuscript status

20 December 2026 · development analysis · target journal *npj Complexity*

**Status: ready for a scientific read of the expanded draft.** The primary historical tests remain frozen. We resolved the specific missing-support problem in the late landmark experiment. We have not identified a unique behavioral explanation of the observed interaction. The current manuscript can present this as a test of model sufficiency.

## What changed

* We increased the late sample from 28,134 to 144,483 usable positions (5.14 times as many). Of 2,254,170 eligible games continuing beyond move 40 in the sampled prefixes, 145,098 entered the reservoir sample and 615 failed subsequent checks. The replacement frame overlaps the old one. Never add these samples together.
* Across 4 training folds × 336 cells, empty cells fell from 6 to zero and cells below 25 records fell from 528 to zero. The smallest training count and minimum within-cell effective size were both 71. This is coverage for all ongoing games combined, not a claim of 71 observations for every exit type.
* Original model coefficients integrated over enlarged states reduced errors but did not restore the observed separation. The refit reduced errors further. Predictions of the next ten moves improved in all four months with the addition of position, forcing options and indicators of recent evaluation swings. Their mean late log loss dropped from 1.27626 to 1.11880. The full-month empirical transfer remains more accurate at reproducing population responses.
* The original full-model H, the observed H and the original early full-model total log loss were reproduced exactly in every fold. For the new model, H varies in sign with pooling strength. No new inferential claim is attached to these analyses.

| Test month | Late positions | Training minimum | Previously below 25 | Observed H | Original fit and states | Fixed fit, expanded states | Refit |
|---|---:|---:|---:|---:|---:|---:|---:|
| January |36,235|74|132|0.006309|−0.000503|−0.001358|−0.001192|
| September |36,040|79|131|0.006864|−0.000873|−0.000027|0.000266|
| October |35,998|90|130|0.005301|0.000678|0.000350|−0.000198|
| November |36,210|71|135|0.006194|0.000227|0.000357|0.000102|

## Scope and reproducibility

Main source and technical appendix are in [the expanded manuscript](../../manuscript/phase_s). We held the six predictor specifications, 600-node search, windows, model penalty and four-month rotation constant. The first two 512 MiB chunks of each archive were checked against manifests. Each control, mean band and gap received a separate uniform reservoir of at most 110 survivors per month. The move-10 input was unchanged. The original fit used its original sample and weights. Expanded scores and refits use inverse sampling probabilities normalized to mean one per fold. The state integration uses the same normalized weights and retains the 50-pseudocount primary setting. The refit changes total weight in the likelihood relative to the fixed penalty. The fixed-coefficient comparison isolates changes in the distribution supplied to the model, including the frame, weighting and effective shrinkage. Prefix and full-month populations may differ. No new archive was opened.

* [Extraction](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/50681034970) · [late inputs](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/phase-s-expanded-data-50681034970-1/position_counts)
* [Scoring](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/50681472495) · [summary](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/phase-s-expanded-score-50681472495-1/report/comparison.csv) · [detailed diagnostics](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/phase-s-expanded-score-50681472495-1/report/results.json)
* [Original position study](../phase_s_position/README.md) · [preliminary clock study](../phase_s/README.md)

From a clean checkout of phase-s-expanded, with Python, NumPy, SciPy and pandas 2.2 or 2.3, run:

```bash
git fetch origin phase-s-expanded-data-50681034970-1
git restore --source=FETCH_HEAD -- position_counts
mv position_counts late_counts
git fetch origin phase-s-position-data-50679927432-1
git restore --source=FETCH_HEAD -- position_counts
git fetch origin phase-s-results-50678385935-1
git restore --source=FETCH_HEAD -- estimates
OPENBLAS_NUM_THREADS=1 python research_support/phase_s_expanded/predict.py late_counts
```

## Before submission

1. Both authors review claims, figures, prior-draft attribution, order, equal contribution and correspondence.
2. Seek independent review of the finite-gap contrasts, dyadic variance, weighting, clock selection and interpretation of the exploratory reconstruction. The new checks share data across folds and have no new dependence-aware intervals.
3. Resolve review comments. Confirm affiliations, ethics status, funding, competing interests, contribution and AI-use declarations. Check current journal formatting, fees and institutional support.
4. Prepare the submission version, a versioned research release and cover letter. No manuscript has been submitted or sent for review.

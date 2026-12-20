# Which features of competitive outcomes can rating calibration and clock use reproduce?

Exploratory mechanism study • 20 December 2026 • Phase S

Our overarching question concerns how heterogeneous competitive interactions give rise to reproducible population-level structure and how skill organizes that structure. Here we ask whether the same simple explanation can reproduce both the curvature of the rating response and the separation of board and clock endings.

![Full-month rating profiles](profiles.svg)

The dashed reference is the change in expected White score per 100 points of rating advantage, before conditioning on an ending type or duration. Solid curves are White-win responses conditional on a decisive ending in moves 11–20 or 41–50. These are different groups of games. Labels describe recorded outcomes. No player intent is inferred.

## What the data show

* Across 234,202,464 eligible games within four 2026 archives, the pregame response has positive fitted quadratic curvature in **24 of 24** month-by-control profiles. All minima fall in the 1300 or 1500 midpoint band. Pooled responses are 9.55, 7.89, 7.29, 6.98, 7.97, 9.21 and 10.65 percentage points from band 900 to 2100. A nonlinear rating scale or changing population composition can contribute to the U-shape before any selection by how a game ends.
* All 48 early/late board profiles have positive curvature. Across the 67,251,306 selected gradient games, the mean late-minus-early response changes in opposite directions with mean rating. Compute this slope per 100 mean rating points in each control and take an equal-control average. Define H as the clock slope minus the board slope. H averages 0.006167 across the four months.
* The clock sample contains 13,117,020 raw games, 8,217,751 eligible games and 8,197,598 usable clock histories. 20,153 fail the clock plausibility check. There are 518,924,548 completed moves through move 50. Among moves 41–50, balances after a move fall below a quarter of accrued budget in 85.1% of observed moves in 1+0 versus 24.6% in 10+0. With increment, this budget denominator grows. It is not a comparison at equal time remaining.
* Mean clock charges for the higher-rated side are lower in all 30 control-by-stage averages, by about 0.006–0.148 seconds per completed move. This pools months and weights rating bands equally. The estimates are small relative to the one-second clock resolution. Player composition, unplayed moves on flags and selection into later stages remain plausible explanations.

## Reconstruction results

Values × 1,000. RMSE is the square root of mean squared errors over the 336 band, stage, control and target-month responses per channel. MAE is the mean absolute error of the monthly H. Board q is the coefficient on x² − 4, x = (band midpoint − 1500)/200. Lower errors are better.

| Model | Board RMSE | Clock RMSE | Board G | Clock G | H | H MAE | Early board q | Late board q |
|---|---:|---:|---:|---:|---:|---:|---:|
| Observed | — | — | −3.085 | 3.082 | 6.167 | — | 4.289 | 4.157 |
| calendar | 6.742 | 14.842 | -3.055 | 3.127 | 6.183 | 0.585 | 4.298 | 4.113 |
| flat | 20.408 | 21.965 | 0 | 0 | 0 | 6.167 | 0 | 0 |
| scale | 11.926 | 19.211 | 0.002 | 0.001 | -0.001 | 6.168 | 3.228 | 3.232 |
| states | 20.728 | 21.017 | -0.123 | 1.059 | 1.182 | 4.985 | -0.013 | -0.08 |
| both | 12.118 | 18.168 | -0.126 | 0.781 | 0.907 | 5.26 | 3.211 | 3.137 |
| both25 | 12.09 | 19.393 | -0.197 | 0.743 | 0.939 | 5.228 | 3.218 | 3.118 |
| both800 | 12.01 | 18.413 | -0.06 | 0.485 | 0.545 | 5.622 | 3.211 | 3.172 |
| outside | 12.757 | 18.13 | -0.125 | 0.816 | 0.941 | 5.226 | 3.039 | 2.964 |
| proportional | 9.656 | 16.624 | -0.029 | 0.153 | 0.183 | 5.984 | 3.42 | 3.686 |

* **calendar** transfers the entire control-by-band-by-stage-by-channel response from the other three months. This flexible empirical benchmark wins on both channels. It explicitly retains the pattern under study.
* **flat** uses the collapsed state without the calibration offset. **scale** adds the offset. **states** uses measured clock states alone. **both** uses both. The suffix 25 or 800 changes shrinkage from 200. **outside** computes the offset using only games outside the two scored windows, but still trains transitions on all windows of the other months.
* **proportional** multiplies training conditional response means across bands by the ratio of each band’s pregame response to its control average. It forecasts band profiles better than the combined clock model but misses almost the entire H contrast.

| Target 2026 | Observed H | Combined H | Off-window H |
|---|---:|---:|---:|
| January | 0.006309 | 0.001012 | 0.001048 |
| September | 0.006864 | 0.000908 | 0.000937 |
| October | 0.005301 | 0.000758 | 0.000793 |
| November | 0.006194 | 0.000949 | 0.000986 |

The combined model produces 14.7% of the mean observed separation. This is a ratio of contrasts, not variance explained or a causal attribution. It obtains the two pooled signs, while underestimating especially the board trend. Adding measured clock states to calibration reduces clock response RMSE by 5.4% and increases board RMSE by 1.6%. The off-window check leaves the main discrepancy in place. The largest absolute prefix versus full-month clock-share difference among 48 control, window and month slices is 1.03 percentage points. Similar shares do not guarantee similar transitions within every rating cell.

**Interpretation.** A substantial share of the broad response curve is visible before sorting on endpoints. The hard part for these models is how that curve changes with duration and ending. The residual can also reflect coarse state bins, measurement error, selection, omitted board position and incomplete coverage of the clocks. This analysis neither establishes individual strategy nor identifies an emergence mechanism. A useful next discrimination is to compare games with similar clocks and board evaluations at fixed plies, tracking subsequent exits including draws. No new confirmatory claim is made here.

## Data and measurement

Use January, September, October and November 2026 as development data throughout. Training omits the month being scored. These are retrospective splits of previously examined data and can share players. No September 2025 outcomes enter this study. The previous acceptance criteria and manuscript remain untouched.

* Full-month inputs come from the four archived Phase O source histograms. The workflow checks each uncompressed SHA-256 value. Select positive-length games within the original six controls, ratings 800–2199 by pair mean, and signed White-minus-Black gap in [−100,100). Pregame score assigns 1 to White wins, 0 to Black wins and half to draws, including draws on time. Compute the linear response to the gap at eight bin midpoints from −0.875 to +0.875 in hundreds, with equal weights. This operational measure of rating calibration includes all endings and durations. It does not measure latent ability or control for provisional ratings.
* Detailed clocks come from the first two verified compressed chunks of each development month. Omit the last partial game. Apply the same selection and additionally require matching clock tags per ply and no clock increase beyond increment plus one second through ply 100. The sample is chronological and may be unrepresentative. Count time spent as max(0, previous balance + increment − new balance), with integer-second tags. This approximates elapsed clock charges on completed moves, excluding the final unplayed flagging attempt. The higher-rated indicator is strictly positive own rating gap and its comparison group includes ties. Comparisons by stage condition on surviving long enough to play. No individual histories enter the output.
* From the start, propagate probability over five ten-move intervals. At each boundary, surviving games enter six states defined by whether either balance is below a quarter of the accrued budget and whether White leads, trails or is within 10% of that budget. Each interval can also end with a decisive normal result, a decisive time forfeit or a draw. The winner is sampled analytically at exit. Probability conservation is checked after each step. A game ending at exactly 10, 20, 30, 40 or 50 full moves exits during that interval.

## Specification

For control, mean-rating band, gap, step and state, estimate a multinomial transition row, shrinking toward the same row pooled over gaps with 200 pseudocounts. The pooled row uses a 0.01 continuity correction per outcome. Estimate White-win probabilities by control, gap, step, entry state and exit channel, pooling over rating bands and shrinking toward the state-pooled probability with the same strength and a half-count correction. The optional calibration term adds to the winner log odds the pregame logit-score slope for that rating band minus the equal-band mean slope for the control, multiplied by the signed gap midpoint. The same offset applies to both channels and all durations. An equivalent collapsed-state calculation discards clock information while retaining timing and cause. The transition model still uses rating and gap. It does not learn a separate winner-by-rating interaction per ending stage.

These are generative models of aggregate state and exit sequences, with no simulation noise. Exit labels and outcomes are learned on training months. No move policy, tactical board value or causal mechanism is identified. Success is judged against full-month outcomes across all 84 responses per channel per target month. The original 11–20 and 41–50 move windows are used. The two outer sensitivity settings change both shrinkage strengths to 25 and 800.

## Verification and reproducibility

All 48 original control-channel estimates reconcile with Phase O to within 10⁻¹⁰. This is a numerical check using the same underlying histograms. The exploratory predictions have no new dyadic intervals. The four folds share training months and offer no independent sample of four populations.

* [Extraction run](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/50678385935) and [archived aggregate inputs](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/phase-s-results-50678385935-1/estimates)
* [Verified scoring run](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/50678864311), [summary CSV](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/phase-s-study-50678864311-1/report/summary.csv) and [detailed JSON](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/phase-s-study-50678864311-1/report/results.json). Use this run for all tables. It supersedes a preliminary output with a mislabelled clock column.
* To reproduce after fetching the input branch, run `git restore --source=origin/phase-s-results-50678385935-1 -- estimates` in a clean checkout of this study branch and then `python research_support/phase_s/reconstruct.py estimates` with NumPy installed. The script creates report/results.json and report/summary.csv. Full source archive re-extraction depends on artifact retention.

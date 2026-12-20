# Can board position and decision quality reproduce skill-dependent ending patterns?

Phase S · December 20, 2026 · exploratory development analysis

**The model with the best short-term forecasts failed to recover the population pattern.** Adding position, forcing options and recent evaluation swings to ratings and clocks reduced next-window log loss by 6.43% across the four rotated development folds. The mean reconstructed channel separation was −0.000118, compared with +0.006167 in the full monthly cohorts. This discrepancy is a limitation of this reconstruction. It does not identify a new causal effect.

![Matched prediction loss and channel separation](forecast.svg)

## Sample

The four prefixes contain 6,593,136 records. Sampling selected 164,871 before filters and 104,549 were eligible. Only 9,258 (8.86%) contained existing evaluation tags. All scored positions were evaluated afresh with the same Stockfish 17 build. Excluding 4,200 games that ended by move 10 and 141 clock anomalies leaves 100,208 games at move 10. Of these, 28,134 also reached the move-40 analysis. The 128,342 observations are not distinct games. Aggregate transfer is compared with 67,251,306 selected games from full-month tables. No unused archive entered this experiment.

## Conditional forecasts

The rating model contains control, mean band and calibrated signed gap. Clocks adds balance state. Position adds the engine band. Tactics and quality separately add forcing options and recent loss flags to position. Full adds both. Scores use natural logarithms and the sum of squared errors over six outcomes. Lower scores are better.

| Model | After move 10 | After move 40 |
|---|---|---|
| rating | 0.599291 | 1.404699 |
| clocks | 0.595542 | 1.275524 |
| position | 0.579559 | 1.132185 |
| tactics | 0.578736 | 1.12131 |
| quality | 0.578775 | 1.13006 |
| full | 0.578011 | 1.119569 |

The reduction relative to clocks was 2.94% after move 10 and 12.23% after move 40. Position accounts for the largest incremental improvement over clocks. Adding the two recent-error flags after including forcing options reduces pooled loss by only 0.000947. No new significance tests were performed.

| Month | Rating | Clocks | Position | Tactics | Quality | Full |
|---|---|---|---|---|---|---|
| jan | 0.765869 | 0.734283 | 0.69168 | 0.688634 | 0.690829 | 0.687843 |
| sep | 0.786057 | 0.75464 | 0.709897 | 0.706284 | 0.708626 | 0.705182 |
| oct | 0.778485 | 0.748778 | 0.70553 | 0.70288 | 0.705017 | 0.702517 |
| nov | 0.772718 | 0.740429 | 0.695426 | 0.692633 | 0.693745 | 0.691095 |

## Population reconstruction

G is the change with mean rating in the late-minus-early association between signed rating gap and White winning, within an ending channel. H is clock G minus board G. The response errors below are unweighted RMSE over 336 observations per channel, versus the full-month estimates. The calendar benchmark transfers complete profiles from the other three full months. It has a much larger training set and does not make next-window predictions. The sensitivity rows only change state integration and thus share the underlying conditional scores.

| Model | Log loss | Brier | Board G | Clock G | H | Board RMSE | Clock RMSE |
|---|---|---|---|---|---|---|---|
| observed | — | — | -0.003085 | 0.003082 | 0.006167 | — | — |
| calendar | — | — | -0.003055 | 0.003127 | 0.006183 | 0.006742 | 0.014842 |
| rating | 0.775846 | 0.367896 | 0.000594 | -0.000215 | -0.000809 | 0.041664 | 0.065026 |
| clocks | 0.744602 | 0.358907 | 0.00075 | 0.000759 | 0.000008 | 0.041152 | 0.062389 |
| position | 0.7007 | 0.346606 | 0.00122 | 0.000867 | -0.000353 | 0.052075 | 0.063297 |
| tactics | 0.697674 | 0.34501 | 0.000903 | 0.000907 | 0.000004 | 0.051592 | 0.063096 |
| quality | 0.699623 | 0.346157 | 0.00123 | 0.000733 | -0.000497 | 0.051946 | 0.06289 |
| full | 0.696727 | 0.344603 | 0.000888 | 0.00077 | -0.000118 | 0.051338 | 0.062717 |
| clocks5 | — | — | 0.000961 | 0.000895 | -0.000066 | 0.042069 | 0.071025 |
| full5 | — | — | 0.001369 | 0.000619 | -0.00075 | 0.055578 | 0.072488 |
| clocks200 | — | — | 0.000636 | 0.000062 | -0.000574 | 0.041028 | 0.062 |
| full200 | — | — | 0.000332 | 0.00003 | -0.000302 | 0.054892 | 0.06294 |

The observed board response averages 0.0891 early and 0.0967 late. The full model gives 0.0689 and 0.0605. Its late clock response is also too small (0.0383 versus 0.0703). Even before computing H, the model misses important aggregate features. Its restored H changes sign between months. A near-zero average cannot be interpreted as a precise absence of a relationship.

| Month | At 10 | At 40 | Empty at 10 | Empty at 40 | Below 25 at 40 | Observed H | Clocks H | Position H | Full H | Full 5 H | Full 200 H |
|---|---|---|---|---|---|---|---|---|---|---|---|
| jan | 24785 | 6975 | 0 | 1 | 132 | 0.006309 | -0.00031 | -0.000794 | -0.000503 | -0.001208 | -0.000574 |
| sep | 25324 | 7096 | 0 | 1 | 131 | 0.006864 | -0.00062 | -0.001038 | -0.000873 | -0.002295 | -0.000839 |
| oct | 25321 | 7021 | 0 | 3 | 130 | 0.005301 | 0.000885 | 0.000654 | 0.000678 | 0.00057 | 0.000321 |
| nov | 24778 | 7042 | 0 | 1 | 135 | 0.006194 | 0.000078 | -0.000234 | 0.000227 | -0.000066 | -0.000117 |

There are 336 training control–band–gap cells per landmark per fold. Counts of empty cells refer to missing training-state distributions, not missing full-month outcomes. Between 130 and 135 of the 336 late cells have fewer than 25 examples per fold. Estimating state distributions from these small groups can attenuate or destabilize gap responses. The observed improvement in conditional prediction and the weak reconstruction are compatible.

## Measurement reliability

The 3,600-node check covered 4,000 early and 1,144 late landmarks. Exact five-band agreement was 79.8% and 89.8% respectively. For the two recent move indicators, overall agreement was 76.1% and 80.9%, but the fraction of shallow positive flags that were also positive at the higher budget was only 52.7% at both landmarks. The larger budget can also err. Tactical counts are legal forcing options, not an engine-derived measure of search difficulty.

## Implications for the paper

Use this as an exploratory test of sufficiency. Short-term position information helps forecast individual game outcomes, while these particular state variables and their estimated distributions do not reproduce the observed change in rating response. This does not rule out a board-based explanation or establish a behavioral mechanism. The earlier Phase S clock estimate came from a different sample and model. Use only the matched clocks row for comparisons here.

A useful next check is to increase support in sparse late groups and compare predictions integrated over much more precise preterminal state frequencies with the current predictions. Separately test stronger searches for recent decision quality. Changing both simultaneously would make the source of improvement difficult to isolate.

## Design and limits

**Selection.** Use the first verified 512 MiB compressed chunk per development month. The C++ sampler applies a fixed-seed one-in-40 draw at the event header, before checking eligibility or the presence of evaluation tags. The seed is the corresponding archived acquisition run ID, converted by the generator to 32 bits. Omit the incomplete last record. Keep normal or time-forfeit finishes with positive move count, the six Phase S controls, gap in [−100,100) and mean rating in [800,2200). Exclude tagged bots and tournaments. This is a sample of monthly prefixes and shares games with the earlier clock project. The four months remain development data.

**What is measured.** At the completion of moves 10 and 40, require the game to continue beyond the landmark. Reconstruct legal positions from SAN. Check clock alignment against ply count and clock plausibility through the last landmark used. The last move included is Black’s move 10 or 40, so White is always to move. From that point classify the next ten moves as a White or Black board win, a White or Black clock win, draw or continuation. Only the published ending labels are used. The outcome check is separate from predictor construction. Both landmarks can belong to one game. Selection on completion and clock quality can still bias the sample.

* Remaining clocks are binned by the side leading by at least 10% of earned budget, with a separate indicator for either player below 25%. Time control and mean-rating band interact, and signed gaps are scaled by training-only pregame logit-score slopes. The six controls are 1+0, 3+0, 3+2, 5+0, 10+0 and 10+5.
* Evaluate the position at the landmark and immediately before each of the two previous moves with Stockfish, one thread, 1 MiB hash cleared before each search, 600 nodes per position. White-oriented evaluations are capped at ±1,200 centipawns with mate mapped to the relevant endpoint. Boundaries for the five position bands are −250, −60, 60 and 250 centipawns. FEN-based analysis omits repetition history.
* Tactical activity counts legal moves that capture, check or promote, grouped as 0, 1–3 or at least 4. This measures forcing options for White, not general cognitive difficulty. Recent decision quality uses two separate indicators for a deterioration of at least 100 centipawns from each mover’s perspective on their latest completed move. These are noisy before/after evaluation swings, not verified mistakes or estimates of stable individual ability.
* Re-evaluate every 25th sampled eligible record when it reaches a landmark at 3,600 nodes. The higher budget is a robustness probe, not ground truth. All public outputs use counts, with no player IDs, game IDs, SAN or positions.

**Fitting.** Train on three months and score the fourth, rotating over all four. Use a separate six-outcome multinomial logistic model per landmark with a fixed L2 penalty of 5 on summed negative log likelihood (half the coefficient times squared norm). Model names reflect features added to the same pregame predictors. Position interacts with clocks and control. Forcing and recent-error categories interact with position. No test-month outcomes or state frequencies enter fitting. Scores pool matched landmark observations. These are descriptive results without player-level uncertainty estimates.


**Population reconstruction.** For each training fold, integrate the predicted six probabilities over observed training states at each control, band, gap and landmark. Shrink that distribution toward the same control, band and landmark pooled over gaps with 50 pseudocounts. Repeat at 5 and 200. A planned zero-pooling sensitivity was undefined because some training gap cells were empty. After this support check, the lower sensitivity was changed to 5. The primary value remains 50. Empty cells therefore use the training distribution pooled over gaps within the same control, rating and landmark. No target-month information is used to fill them. Normalize White wins by total decisive wins within the channel after integration. This reconstructs conditional probabilities using empirical landmark distributions. It does not simulate moves or link the two landmarks in a single trajectory.

Take the equally weighted slope of these probabilities against eight signed gap midpoints in 100-point units. For each channel subtract early from late slopes, regress the difference on the seven mean-rating bands in hundreds, then average equally over the six controls. The clock gradient minus board gradient is H. The benchmark is the full-month histogram for each held-out development month. The calendar comparison transfers the same outcome profiles directly from the other three full months and has access to substantially more data than the fitted landmark models.

**Interpretation.** The two tasks differ. Predicting the next ten moves uses each observed landmark state. Reproducing H requires recovering small differences between responses after integrating over the distribution of those states. A successful forecast need not reproduce H. Sampling variation, shrinkage, forced-move proxies, rating calibration and the difference between prefixes and full months all limit interpretation. No realized duration or later position is used as an input at a landmark. This is an exploratory extension of Phase S, not a new frozen validation.


## Reproduction

* [Sampling and engine run](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/50679927432) · [Landmark count tables](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/phase-s-position-data-50679927432-1/position_counts)
* [Scoring run](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/50680362810) · [Comparison CSV](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/phase-s-position-score-50680362810-1/report/comparison.csv) · [Detailed results](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/phase-s-position-score-50680362810-1/report/results.json)
* In a clean checkout of the study branch, fetch the two aggregate branches and restore only their count directories. Fit using Python, NumPy, SciPy and pandas 2.2 or 2.3.

```bash
git fetch origin phase-s-position-data-50679927432-1
git restore --source=FETCH_HEAD -- position_counts
git fetch origin phase-s-results-50678385935-1
git restore --source=FETCH_HEAD -- estimates
OPENBLAS_NUM_THREADS=1 python research_support/phase_s_position/predict.py position_counts
```

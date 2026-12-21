# Phase W pilot findings

[Aggregate results](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/phase-w-support-50736839468-1/phase-w-report) · [Analysis revision](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/7f8123f47d9ada116dc3fbbf6af9ccec24950172/research_support/phase_w) · [Run](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/50736839468)

The first 128 MiB of the November 2026 archive contained 413,973 complete games. Among 316,802 eligible games, 2,526 contributed 17,452 draw-preserving choices out of 17,686 informative decisions. The 32 MiB pilot is nested within these data. This convenience sample cannot establish population prevalence.

## Reply risk

D is the fraction of legal replies classified as losing. An error is an observed reply that changes a tablebase draw into a win for the original mover. Missing replies are excluded from the error denominator. The classification is theoretical and does not describe the final game result.

| D | Errors / observed replies | First qualifying choice per game | Mean reply seconds on first choice |
|---|---:|---:|---:|
| Below 25% | 37 / 7,256 | 3 / 865 | 1.82 |
| 25% to below 50% | 125 / 4,412 | 24 / 442 | 1.69 |
| 50% to below 75% | 205 / 3,189 | 34 / 575 | 1.43 |
| 75% or above | 292 / 2,288 | 84 / 602 | 1.38 |

In the first-choice subset with over 30 seconds on the respondent's clock, the extreme groups had 1 error in 483 and 47 in 354. Their mean response times were 2.46 and 1.80 seconds. A mechanical connection between D and errors exists even under uniform random replies. Predictive value beyond simpler human choice models remains open. D measures exposure to losing options. It has not been validated as cognitive effort.

## Selection across equivalent choices

Within normalized board and control groups, require at least 200 points between movers and four distinct players per comparison. Average D of the higher-rated mover's choice minus that of the lower-rated mover's choice within each group, then weight groups equally.

| Specification | Groups | Pairs | Games | Difference in percentage points |
|---|---:|---:|---:|---:|
| Board and control | 381 | 2,389 | 555 | −2.34 |
| Also match halfmove count | 244 | 778 | 383 | −2.09 |
| First qualifying choice per game | 37 | 89 | 101 | −1.85 |
| First choice and halfmove match | 25 | 38 | 59 | −6.93 |

Of 2,389 pairs, 1,618 tied, 308 gave a higher D for the stronger mover, and 463 gave a lower D. The pilot points against the original directional conjecture. Pairs share games and players. The four rows overlap and lack dependence-adjusted intervals. Opponents' skill, time, prior play and selection into drawn endings may confound comparisons.

## Next discriminating test

Compare how well the raw fraction of losing replies and the probability mass assigned to losing replies by an independently trained human move model explain actual errors. Use disjoint training and evaluation games and check player and position overlap. Match or adjust for both clocks, ratings, material, captures and checks. Estimate dependence-aware uncertainty before interpreting the mover-rating difference. Keep survival to an endgame and selection of a draw-preserving move explicit. No inference about early terminations follows from these data.

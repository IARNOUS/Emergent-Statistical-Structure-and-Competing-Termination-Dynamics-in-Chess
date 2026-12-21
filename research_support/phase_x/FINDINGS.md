# Phase X results | The November direction does not generalize consistently

[Methods](README.md) · [Four successful jobs](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/50745799549)

The study screened 1,661,045 complete games from four archive prefixes in 2026. The November run reproduced the pilot to numerical precision. Only October of the three additional samples had a negative point estimate. All three additional intervals include zero. These results support neither a general preference for exposing opponents to more losing moves nor a general preference for fewer. They also do not establish a zero effect.

## Higher-rated minus lower-rated mover

D is the fraction of legal replies that lose a theoretical draw. Report differences in percentage points. Matches require identical normalized board and time control, four distinct participants per pair and a mover rating gap of at least 200. The same game can occur in many pairs. Monthly links lead to the aggregate results.

| Month | Contributing games | Matched pairs | Groups | Difference | Marginal 95% interval | Mean opponent rating gap |
|---|---:|---:|---:|---:|---:|---:|
| [2026-01](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/phase-x-01-50745799549-1/phase-x-report) | 589 | 3227 | 466 | 0.14 | [-2.23, 2.52] | 520 |
| [2026-09](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/phase-x-09-50745799549-1/phase-x-report) | 570 | 3029 | 403 | 0.69 | [-0.78, 2.16] | 483 |
| [2026-10](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/phase-x-10-50745799549-1/phase-x-report) | 562 | 2574 | 425 | -1.60 | [-3.76, 0.56] | 483 |
| [2026-11](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/phase-x-11-50745799549-1/phase-x-report) | 555 | 2389 | 381 | -2.34 | [-4.34, -0.35] | 500 |

The higher-rated movers also faced much stronger opponents. Keeping opponent ratings within 100 points left only 15–23 groups per month. No interval is reported for these sparse subsets. The raw comparison mixes player strength with opponent strength. It cannot isolate strategic intent.

## Sensitivity to composition

| Difference in percentage points (groups) | Jan | Sep | Oct | Nov |
|---|---:|---:|---:|---:|
| First decision per game | -1.17 (29) | 0.73 (28) | 1.65 (42) | -1.85 (37) |
| Comparable clocks | 2.40 (190) | 1.69 (183) | 0.09 (165) | -2.13 (164) |
| Equal count of legal replies | 0.22 (388) | 0.75 (354) | -0.06 (348) | -0.89 (306) |
| Comparable opponent ratings | 2.64 (23) | -0.16 (21) | 8.22 (15) | -1.79 (22) |
| King and pawn against king | 0.12 (378) | 0.39 (297) | -1.92 (333) | -2.46 (279) |
| All other material | 0.25 (88) | 1.53 (106) | -0.41 (92) | -2.02 (102) |

King and pawn against king supplies most groups. Removing this class leaves mixed signs. The distribution of legal options does not directly measure cognitive effort. Distinguish the observed errors of respondents from the choices of movers. In particular, a uniformly random responder already has error probability D by construction.

## Revision decision

Remove strategic simplification as a headline. Keep this as a documented exploratory result. A stronger follow-up asks which losing moves attract human replies among positions with the same numbers of legal and losing options. Compare a model using D and clocks with one adding features of the individual replies. Evaluate on separate games and positions, check participant overlap and report prediction uncertainty. No connection to the original early termination contrast has been established.
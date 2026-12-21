# Can players steer the opponent toward more difficult replies?

This is an exploratory feasibility study. The November 2026 development archive is already familiar. This study does not use a fresh holdout. The Phase U platform audit and the original manuscript are unchanged.

## What is measured

The initial run used the first 32 MiB, and the expanded run uses the first 128 MiB of the November 2026 rated standard PGN zstd stream. Discard the partial final game. Retain the six previously studied time controls and games with numeric ratings and normal or time-forfeit endings. Exclude known bots, arena, Swiss and tournament event labels, setup positions and incomplete clock sequences. At least 28 captures are necessary to reach four pieces from a standard starting position. Replay candidate games. Count parse errors and exclusions.

In a drawn position with at most four pieces, evaluate every legal move with Syzygy WDL. Retain decisions offering at least two draw-preserving choices with different fractions of losing legal replies. Exclude positions with an immediately terminal draw among these choices, repeat appearances of the same normalized board within a game, repeated positions, castling rights and halfmove counts of 70 or more. Count all informative decisions, then analyze difficulty choices conditional on preserving the draw. Making a mistake oneself is a separate outcome.

For each draw-preserving candidate, D equals the proportion of legal replies giving the original mover a tablebase win (+2). Excess equals D for the chosen continuation minus mean D across draw-preserving alternatives. A uniform reference is a diagnostic only. Human replies have very different probabilities. Positive excess alone cannot establish strategic intent. WDL assumes a fresh halfmove counter. This pilot measures theoretical classifications, with rule history requiring a separate analysis for claims about actual convertibility.

## Reading feasibility results

* Board groups normalize mover color by rank reflection and color swap, then allow file reflection. They retain en passant availability. The second grouping also requires identical time control. The third further requires the same halfmove counter. Earlier game history and physical clock readings can still differ.
* The 200-point range concerns the movers observed in a group. Different difficulty and different ratings in the same group are screening criteria. These counts do not count independent pairs or establish balance on opponent ratings.
* Difficulty bins 0–3 are quarters of [0,1], with 1 in the last bin. A missing reply stays missing. Negative inferred clock expenditures are excluded from time averages. Whole-second rounding limits time inference. Bands are lower boundaries of 400-point intervals. All summaries are decision-weighted.
* No player IDs, game IDs, raw PGNs or individual records are published.

## Decision rules for scaling

1. If same-board, same-control overlap is sparse, quantify it before expanding the archive. Do not use coarse material matching to claim exact choice equivalence.
2. Validate whether D predicts actual losses of the draw on the next reply against legal count, check, capture, material class, respondent skill and both clocks. Keep immediate timeouts and nonresponses distinct. Investigate forced or obvious replies separately.
3. At adequate support, estimate choice differences within board and time control. Include both players' ratings, resources, and a realistic move-frequency baseline estimated outside each evaluation fold. Compare a single eligible observation per game with all eligible observations. Cluster uncertainty by both players and check sensitivity to repeated boards.
4. Use both all-opportunity draw preservation and conditional difficulty selection. Test whether the same mover changes choices when the opponent has little time. Distinguish selection from intention. Reserve any mechanistic claim about the early-game gradient for separate early-game evidence.

## References

- [Anderson, Kleinberg and Mullainathan (2016), especially the closing question](https://arxiv.org/abs/1606.04956)
- [Lichess database and PGN conventions](https://database.lichess.org/)
- [Syzygy WDL assumptions](https://python-chess.readthedocs.io/en/latest/syzygy.html)
- [Reference tables bundled with python-chess v1.11.2](https://github.com/niklasf/python-chess/tree/v1.11.2/data/syzygy/regular)

## Expanded descriptive checks

[Initial run](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/50736456029) and [expanded run](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/50736839468). The larger prefix contains the initial sample. Use the size and digest in summary.json. The expanded script fixes the byte count directly.

For each normalized position and control, form pairs with a mover rating gap of at least 200 across different games and four distinct players. Retain equal-difficulty choices. Average higher-rated minus lower-rated D within each group, then weight groups equally. Pair counts reuse games and players. A stricter comparison also matches the halfmove count. The first-choice sensitivity uses the first qualifying draw-preserving choice in each game, selected before forming pairs. Pairs are descriptive as clock and opponent conditions can differ.

For the error comparison, stratify by opponent clock before their response (0–5, 6–30 and over 30 seconds). Restricting to first choices tests whether long games contribute disproportionate numbers of observations. It does not remove dependence across games involving the same player.

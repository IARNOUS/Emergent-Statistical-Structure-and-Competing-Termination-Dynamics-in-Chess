# Phase X | Which replies do stronger players leave?

[Run 50745799549](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/50745799549). The first 128 MiB of November 2026 reproduces Phase W. January, September and October 2026 are different games, already studied for other questions. No month is a prospective holdout. The sample consists of the start of each archive, with the last incomplete game dropped. Months may share players.

## Estimand

Follow [the pilot](../phase_w/README.md) for entry, WDL and symmetry conventions. Among informative positions with up to four pieces in a theoretical draw, compare actual moves that preserve the draw. For each continuation D is the fraction of legal replies that give the original mover a Syzygy +2 win. This is a property of the available moves. It does not measure perceived difficulty or the probability a human makes a mistake.

Pair games with the same normalized board and time control, four distinct players and a mover rating difference of at least 200 points. For each pair subtract the lower-rated mover's D from the higher-rated mover's D. Average within groups including ties, then average the groups equally. The November estimate and pair count must both agree with the original. Positive values would support the original steering prediction.

## Precision and robustness

For a pair i in group g, its score is (difference_i − estimate) / (number of groups × pairs in g). Sum ordered score products once whenever the two comparisons share any participant or board, including recurrence across controls. The implementation uses inclusion–exclusion over all nonempty subsets of four player keys and the board key. All appearances of a game share players. This is an exploratory sandwich approximation with the observed pair weights treated as fixed. It assumes no remaining dependence for disjoint comparisons. Concentrated overlap, small effective samples and chance selection into the paired sample can distort coverage. Report marginal 95% normal intervals only when variance is positive and at least 30 groups contribute. Do not pool months as independent replications.

* first keeps the first eligible draw-preserving decision per game before pairing. halfmove also matches the halfmove clock.
* clock_factor2 requires both the mover's and respondent's respective predecision clock readings plus one second to agree within a factor of two across games. opponent_within100 restricts the rating difference of the two opposing players to 100 or less.
* neither_checks excludes any pair where either chosen move gives check. equal_legal_count requires the same number of legal replies after the two choices. These condition on features of chosen moves, so they describe possible sources of the contrast and can introduce selection.
* Material codes refer to the mover first. Report a class and its omission if at least five different boards contribute. Control codes use seconds plus increment. All sensitivities recompute weights.
* legal, safe and losing compare counts per chosen move. checks compares the frequency of giving check. opponent_gap measures the accompanying difference in opponent ratings. The average of fractions cannot in general be recovered from average counts.

The study does not randomize players or recover intent. Shared changes in opponent strength, clock state, endgame composition and survival can account for associations. Raw identifiers and positions remain on the temporary runner. Only aggregate CSV and sample summaries are published.
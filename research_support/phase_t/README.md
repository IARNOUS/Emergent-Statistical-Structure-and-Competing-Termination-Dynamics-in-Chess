# Phase T | How the winner response separates across endings

These analyses were developed after examining the historical results. The two Phase P decisions remain unchanged. No fresh confirmation is claimed. All model comparisons are exploratory.

## Main finding

The clock gradient is above the board gradient in all 30 month by control combinations. The five months and six controls share participants and are not independent tests. In September 2025 the pooled difference H was 0.005961. The dyadic standard error from the archived two by two covariance matrix is 0.0008854. The original conservative interval remains the primary presentation.

Writing J for the skill gradient of clock minus board gap sensitivity at one stage gives H = −J(early) + J(late). The two terms were +0.004880 and +0.001081. The early contribution was larger in every month. This is a comparison of groups selected by their ending.

## What the experiments establish

1. [Fixed margins](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/dcfef1ac2c4fdc65e4e5a66e4d6edd9d74fbfe43/report/margins.csv). Preserving both marginal winner and clock shares and averaging the log odds ratio over gaps, stages or bands separately leaves less than 2% of the magnitude of H in each archive. Each operation imposes a restriction on the same data. This is a decomposition, not independent evidence of a mechanism.
2. [Landmark interactions](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/bc149e859ed0e853cf0c26aff9b9903e1848ccb9/report/fits.csv) and [linear controls](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/059a30e7b150717898a2b06624c38ac732cfc393/report/fits.csv). Adding band-specific gap coefficients changed mean reconstructed H from −0.000255 to +0.005408 (observed +0.006167). The late component had the wrong sign in all four band-model folds. Explicit gap terms accounted for most of the fitted average. Measured state frequencies alone gave a small average with cancellation across months.
3. [Conditional models](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/e82b39c7f585611a05c5166b1d73bdc2b78e9b43/report/conditional.csv). When the ending and stage are supplied, a separate gap coefficient by band, stage and channel predicted H = 0.006095 for September 2025, using development counts. Its early contribution was too large and its late contribution slightly negative. The corresponding restrictions with additive linear changes gave nearly zero total. These conditional log losses must not be compared with six-outcome forecast losses.
4. [Dyadic replay](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/50684268502). Uses the original stream digest and temporary endpoint IDs to calculate uncertainty for the primary contrast, separate controls, omissions, alternative windows, ply conventions and band ranges. Only robust.csv is retained. Each interval is marginal. Raw IDs never enter the repository.

## Reproduction

The four aggregate workflows in [.github/workflows](../../.github/workflows) begin with phase-t and specify input commits, commands and environments. The separate phase-t-dyads workflow replays the public compressed archive. Use an isolated runner with sufficient RAM and disk space. Replays start on changes to the corresponding workflow on the review branch. The manuscript build uses illustrated-paper.yml and checks its input estimates against the archived results. The posterior choice of these model families makes all comparisons exploratory even when the fitted coefficients exclude the evaluated month.

The model scripts report fold-level loss, the joint RMSE over all 168 responses, and early and late signed contributions. The earlier paper also reports channel-specific RMSE. The original full fit is repeated as an implementation check. The linear and band extensions share the original normalized sample weights, training-only state integration and separate move-10 and move-40 fits. No model simulates paths from opening to exit. Neither self-organization nor a unique behavioral mechanism follows from the fitted interactions.

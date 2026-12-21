# Emergent Statistical Structure in Human Competition: Evidence from Large-Scale Chess Data

An empirical complexity-science investigation of population-level rating response, duration and competing termination categories in online chess. Large-scale analysis, reproducibility checks and model development using the Lichess open database.

## December 20 review draft

**Opposing skill gradients in chess victories on the board and on the clock**

[Manuscript](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/phase-s-illustrated-50685050777-1/phase-s-illustrated/Chess_Skill_Dependent_Organization_Manuscript.pdf) · [Supplement](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/blob/phase-s-illustrated-50685050777-1/phase-s-illustrated/Chess_Skill_Dependent_Organization_Supplement.pdf) · [Plots and source tables](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/phase-s-illustrated-50685050777-1/phase-s-illustrated) · [Phase T code and interpretation](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/phase-s-visual-review/research_support/phase_t)

The historical primary contrasts are unchanged. Exploratory analyses find the clock gradient above the board gradient in 30 of 30 correlated month and control combinations. In September 2025, games ending on moves 11–20 contribute 82% of the fitted separation. A conditional model nearly recovers the total while assigning too much to early endings. The data do not establish a unique decision mechanism.

The linked review PDF reports point estimates for additional sensitivity analyses. [Dyadic replay](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/50684268502) and [interval build](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/50717127119) track the separate uncertainty update. Only a successful build produces the branch `phase-t-intervals-50684268502`. This is a working paper.

## Research status — December 19, 2026

- **A. Replication:** November extraction and central descriptive/fit replication complete (95,146,393 raw games; a 28-game strict-vs-half-open cutoff difference internally reconciled in Phase K).
- **B. Model development:** discovery model A selected; alternatives and negative results preserved.
- **C. Held-month evaluation:** October passed all six primary gates, but failed a secondary directional forecast. Model B was frozen on November/October before September extraction. Locked September joint and interval scores are complete; B has the lowest native joint log loss, while empirical shrinkage has lower interval MAE. See the [September result](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/7206b5147b391dbb0200894fb7d1a239b1399757).
- **D–H. Manuscript and follow-up:** three monthly archives represent 280,158,483 raw rated games and a fixed-support modeling cohort of 207,976,078 games. Post-lock diagnostics characterize termination composition, conditional rating response, duration information, shape restrictions, and strong empirical baselines; they are not fresh confirmatory tests.
- **I. Aggregation transfer:** November-only support (251 mirrored gap pairs, 49 control/rating groups, six controls); early-to-late ending-category TV is roughly 0.366, versus 0.007–0.010 at the same duration across months. Frozen composition predicts aggregate pair contrasts better than zero change overall; time-varying within-category response improves proper winner probability scores. [Phase I report](research_support/phase_i/REPORT.md) and [prospective December lock](research_support/phase_i/FORWARD_LOCK.md). These new comparisons are retrospective on September/October. No prior freeze changed.
- **J. January historical holdout and player reliability:** [completed](research_support/phase_j/JANUARY_REPORT.md); A/B/I frozen criteria pass, Phase J player sensitivity complete in September and January. Four months 374,763,205 raw and 277,663,902 fixed-support modeled. September 2025 is the author-confirmed untouched historical holdout for the later Phase N/O direction under the unchanged acceptance criteria.
- **Current draft:** [complexity-science manuscript](manuscript/PART_D_WORKING_DRAFT.md), [technical supplement](manuscript/TECHNICAL_SUPPLEMENT.md), and [Phase H diagnostic report](research_support/phase_h/REPORT.md). No frozen model, forecast, support or gate changed.
- **K. Final falsification:** [completed report](research_support/phase_k/REPORT.md) — reduced composition model essentially matches signed-gap full model, all four-month directional points verified, both full dyadic uncertainty replays complete, 28-game strict cutoff discrepancy internally reconciled. [Phase L manuscript and independent review](docs/PUBLICATION_PLAN_V2.md) next.

- **O. Skill-dependent organization:** [completed dependence audit](research_support/phase_o/COMPLETION_REPORT.md): 67,251,306 selected gradient games across the four historical archives; all four paired pooled gradient gates pass, with 47/48 control/channel expected point-estimate signs. [Frozen December acceptance lock](research_support/phase_o/frozen/DECEMBER_ACCEPTANCE_LOCK.md) remains unchanged; the [Phase P historical holdout substitution](research_support/phase_p/LOCK.md) is frozen.

- **P. Untouched historical holdout:** [frozen protocol](research_support/phase_p/LOCK.md) and [completed validation](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/runs/50358066170). Independently reconciled 87,049,890 raw games; both locked gates pass, with 15,620,421 eligible gradient games and fixed sensitivity reporting complete. [Permanent aggregate report and figures](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/42a0631ee8bed2436a06eb22ab771ce2b2026807/phase-p-publication). [Publication consolidation and decision plan](docs/PUBLICATION_PLAN_V3.md). A separate aggregate-only report workflow preserves all checked outputs, figures and unfavorable results on an immutable result branch after validation completes. No primary estimand, model, prediction or acceptance threshold changed.

- **Q. Publication consolidation:** [review manuscript source](manuscript/phase_q/main.tex), [supplement](manuscript/phase_q/supplement.tex), and [handoff checklist](docs/PHASE_Q_REVIEW_HANDOFF.md). GitHub builds the review PDFs from the immutable holdout result revision. Independent review and author declarations pending.

## Research archive

Start with the [consolidated Parts A–B research report](archive/PARTS_A_B_RESEARCH_REPORT.md). It records mathematical derivations, numerical comparisons, unsuccessful alternatives, provenance, limitations, and locked Part C criteria. The [chronological research log](docs/RESEARCH_LOG.md) and detailed method notes remain intact. See the [artifact index](archive/PARTS_A_B_ARTIFACTS.tsv), [frozen model](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/461bf82ff8bd2fcc0cff8dde7f9c80bef83a8f6d), and [permanent statistical checkpoints](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/175e276fcbc0aeb38c3dcd740acb1b6d8aebb3a7).

## Part C protocol

Read the [locked validation protocol](docs/PART_C_LOCK.md) and [455 frozen predictions](predictions/part_c_intervals.csv) before starting. October and September extraction and evaluation are completed; for reproduction, dispatch [staged extraction](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/workflows/staged.yml) with month **2026-10**, then [locked external evaluation](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/workflows/part-c-evaluate.yml) with the successful target run ID. Do not refit against the target or confuse training smoke tests with validation. One billion distinct games is a ceiling, not a target.

## Reproduction

See [staged archive](docs/STAGED_ARCHIVE.md), [checkpointing](docs/CHECKPOINTS.md), [extended extraction](docs/EXTENDED_EXTRACTION.md), [final model methods](docs/PART_B_FINAL_METHODS.md), and [literature audit](docs/LITERATURE_NOVELTY.md). The legacy [replication workflow](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/actions/workflows/replicate.yml) is retained; staged extraction is preferred for new archives. Account-specific artifact storage costs are unverified.

## Data and attribution

[Lichess open database](https://database.lichess.org/) (CC0). This repository is public. Retrospective held-month evaluation is complete; January historical transfer and September/January outcome-contrast/player sensitivity diagnostics are complete; Phase K directional composition uncertainty replay is complete in September and January. TV remains descriptive; the locked September 2025 holdout is complete for the Phase N/O direction. December 2026 can be evaluated later. No claim of established novelty, causal mechanism or a physical phase transition.

## Documentation and visualization desk

See [research support](research_support/README.md), the [figure atlas](research_support/FIGURES.md), and [evidence register](research_support/EVIDENCE.md). These are documentation derivatives; research code, frozen predictions, and checkpoint paths remain unchanged.


Permanent paper data: [November merged tables and figures](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/7a0348cccd7137e0ffeba62ed92c8de7b32fc90f/paper-data), [November supplemental metadata](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/8088976fe8faa888a0c4aec21e885f536993f93d/supplement), and [October checkpoint archive](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/5330558e24e6bff6bd248a0eea0732d93384d574). Three distinct monthly archives represent 280,158,483 raw games.

[Consolidated results index](research_support/RESULTS_INDEX.md) · [October validation report](research_support/reports/2026-12-16_october_validation.md) · [Model B development report](research_support/reports/2026-12-16_model_b_development.md).


## Final Model B and September confirmation

[Authoritative October/Model B research report](archive/OCTOBER_MODEL_B_RESEARCH_REPORT.md) · [Computational artifact index](archive/OCTOBER_MODEL_B_ARTIFACTS.tsv) · [Final Model B documentation](research_support/reports/2026-12-16_model_b_frozen.md) · [455 comparative forecasts](archive/model_b_v1_predictions.csv) · [Locked B protocol](docs/MODEL_B_LOCK.md) · [Permanent monthly figure atlas](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/509d6f5c1cda89d1ab403a64014820050790874a/month-figures). Model A remains unchanged. Software verification is not external validation.

## Literature section

[Current literature review and reference registry](archive/literature/README.md) — December 16, 2026; chess physics, rating theory, competing risks, graph-regularized models, exponential tilting, predictive validation and novelty limits.

## September data handoff

[Extraction receipt and archive](research_support/reports/2026-12-16_september_extraction.md) · [Permanent checkpoint](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/aab0a7f220fa1f10cb531a1905888b737784771c). Three distinct months: 280,158,483 raw games. Locked comparative evaluation complete; see [September result](https://github.com/IARNOUS/Emergent-Statistical-Structure-and-Competing-Termination-Dynamics-in-Chess/tree/7206b5147b391dbb0200894fb7d1a239b1399757) and [Phase H diagnostic report](research_support/phase_h/REPORT.md).

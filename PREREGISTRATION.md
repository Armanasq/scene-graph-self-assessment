# Pre-registration: does an open-vocabulary scene graph know which of its objects are wrong?

Written 2026-12-02, before any signal was compared with any error label. The LEXI-SG run and its GT scoring already existed: per-object accuracy (16/106 labels correct under the documented mapping) was known; no signal–error relation had been computed.

## System and data
LEXI-SG (Kassab, Gil, Mattamala, Kim, Fallon; arXiv 2605.13741), unmodified, run on TartanGround P0000 (left RGB, 295 frames, stride 2) with an outdoor room-prompt config. 106 objects. GT: TartanGround per-pixel semantic labels projected through each object's own observation masks.

## Error labels (two, decided now)
- **E1, wrong label:** the object's tag, mapped with the fixed documented tag→class table (`confusion_documented_mapping.csv`, written before this study), differs from the dominant GT class under its masks.
- **E2, impure segment:** the dominant GT class covers < 50 % of the object's masked pixels (`gt_dominant_fraction < 0.5`), i.e. the object merges several GT classes. This label needs no vocabulary mapping.

## Self-assessment signals (all produced by the pipeline itself; no GT)
- `vote_agreement` = top class vote / sum of votes (votes are detection-score weighted)
- `n_labels` = number of distinct tags voted for the object
- `vote_total` = sum of votes
- `n_observations`, `track_span_frames`, `max_gap_keyframes`, `n_points`
Sign is fixed in advance: higher agreement / votes / observations / points = more trustworthy; more labels / longer gaps = less.

## Hypotheses
- **H1 (wrong label):** at least one signal reaches AUROC ≥ 0.70 for E1 with the 95 % bootstrap CI lower bound > 0.5. Refuted otherwise.
- **H2 (impure segment):** same criterion for E2.
- **H3 (agreement is the obvious candidate):** `vote_agreement` is the best E1 signal. Refuted if another signal's AUROC is higher by > 0.05.

## Analysis
AUROC with the pre-declared sign (no flipping); 2000× bootstrap over objects; objects with a single observation reported both included and excluded. Everything else is labelled exploratory.

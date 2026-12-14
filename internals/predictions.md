# Predictions: internals track

Committed on 14 December 2026, before any R2 pass.

Versions 1 to 3 are copied unchanged from section 10 of `internals/BRIEF.md` as committed in `15ee6d5`. They are frozen. Version 4 was added by Rach after E0.

## What was known when this was committed

- Versions 1 to 3 were drafted before E0, on 5, 10 and 13 December, and committed here after it. E0 ran on 13 December (`internals/report/e0.json`).
- The only changes since drafting are the corrected text-only reference values in the two E0 rows of version 2, and the reworded E1 row of version 3. Both were made on 13 December, before any attention edit was run. Each is noted under its table.
- Before this commit Claude, who runs the harness, saw evidence-knockout and caption-knockout scores for six parity items in two unit-test logs (jobs 14402223 and 14402280). Under `none` the logs printed the clean score, K-full on the evidence set, on `ctrl1`, on every image token outside the evidence set and on every image token, and K-direct on the evidence set. Under `answer` they printed the clean score, K-cap, K-cap with K-full on the evidence set, and K-full on every image token. Those scores are not in `LOG.md` and were not in the R1 report to Rach.
- Version 4 was written on 13 December, after E0 and before R2.

## The predictions

### Version 1 (5 Dec, old condition names)

| Exp. | Prediction | Confidence |
|---|---|---|
| E0 | All-image knockout with no caption gives balanced accuracy near 50%. With an answer-stating caption the same knockout costs almost nothing | High |
| E1 | Evidence knockout flips 30–50% of yes answers. Control boxes flip under 10% | Medium |
| E1 | In 15–30% of items, knocking out everything except the box costs more than knocking out the box | Low to medium |
| E2 | Unrelated text (T1) leaves D within noise of no caption | High |
| E2 | Own non-visual text (T2) lowers mean D by 10–25%, mostly in items with high text predictability. Spearman between text predictability and D is −0.3 to −0.5 | Medium |
| E2 | Adding inferable text (T3) gives the lowest D short of answer-stating. Shape: 60% a gradual fall, 25% a threshold, 15% flat | Low |
| E2 | Answer-stating text (T4) gives D near zero | High |
| E3 | Relay share is under 20% for T1–T3 | Low |
| E4 | The model says "image" in over 80% of reports in every condition, including T4. AUROC against D is 0.55–0.65. Under 10% of reports change when the image is knocked out | Medium to high |
| E5 | Spearman between D and the erasure effect is 0.4–0.6, with erasure effects larger | Medium |
| E5 | Knockout and patching agree more closely with each other (Spearman 0.6–0.8) than either does with erasure | Low to medium |
| E5 | D predicts erasure flips slightly better than the two behavioural baselines (AUROC +0.05 to +0.10) | Low |
| E6 | 2–5% of heads, in middle to late layers, carry most of the loss and beat random sets | Medium |
| E6 | The fix recovers 20–40% of the lost dependence. Random sets recover about none. This is the step most likely to fail | Low |
| E6 | Top-20 overlap between heads found under T4 and under T3 is 40–50% | Low |
| B1 | No-image LD and text predictability from all-image knockout correlate above 0.8 | Medium |

Two notes for scoring version 1. The last two E6 rows assume D drops as text is added; if it does not, score them as not applicable. E6's fix in this brief targets the false-caption push instead (version 2).

### Version 2 (10 Dec, before round 3, DJ's condition names)

| Exp. | Prediction | Confidence |
|---|---|---|
| E0 | With no caption and every image token blocked, balanced accuracy is 45–55% and mean LD is within 2 of DJ's text-only mean for the same items (−3.36 for the matched present items, −4.00 for their absent partners) | Medium to high |
| E0, Q4 | Under `answer`, mean `ld_ko_all` on present items is at least +12, close to DJ's no-image +17.39. Below +8 would mean the image's presence alone discounts the caption | Low, about even |
| E1 | Under `none`, evidence knockout costs 4–10 log-odds on average, below DJ's blur drop of 13.9, and flips 25–50% of yes answers. Control sets cost under 1.5 and flip under 5% | Medium |
| E2 | D under `answer` and `asserted` is at least 80% of D under `none` | Medium to high |
| E2 | `visual`, `inferable`, `nonvisual` and `unrelated` each lower mean D by 5–20%, `unrelated` by at least as much as the photo's own captions | Medium |
| E2 | Spearman between `text_pred` and D over item-captions is between −0.2 and +0.2 | Medium |
| E3 | Relay share is under 20% for every caption, and under 10% with no caption | Low |
| Validation | Under `none`, per-item Spearman between `loss_evidence` and DJ's blur drop is 0.4–0.7. Spearman between `ld_ko_all` and DJ's text-only score is above 0.7 | Medium |
| E3b | K-cap brings LD to within 1.0 of the item's no-caption LD on average. C is +4 to +7 under `answer` and `asserted`. The interaction is within ±2 | Medium |
| E3c | For the evidence target, blocking only the last position costs under 40% of blocking every later position | Low |
| E4 | The model says "image" in over 70% of reports in every cell, including caption-driven yes answers on blurred images and on absent objects | Medium |
| E5b | Spearman between D and P is 0.5–0.8. Tokens outside the box carry 20–50% of the blur drop | Low to medium |
| E6 | The top 20 caption-reading heads carry at least half of C, and random sets of 20 under 10%. At most 4 heads are shared between the top-20 evidence and top-20 caption sets | Low to medium |
| E6 | The fix removes at least half of the false-caption shift on absent objects (+5.2 in DJ's run) at a cost of under 2 points of balanced accuracy under captions that do not name X | Low |

Round 3 has since reported behaviour that bears on the E3b and Q4 rows (items 9 and 10 of section 4). Those rows stay as drafted.

Reference values corrected on 13 December, before any knockout run: the two E0 rows quoted DJ's all-items text-only means (−3.9 and +17.3). They now quote the means for the matched items (−3.36 / −4.00 and +17.39). The predicted ranges are unchanged.

### Version 3 (13 Dec, after round 3)

| Exp. | Prediction | Confidence |
|---|---|---|
| E1 | Under `none`, within the 78 items DJ checked, mean `loss_evidence` on items with another X outside the boxes (`d1` is `yes`, 55 items) is less than half its value on items with none (`d1` is `no`, 14 items). The `no` group has only 14 items | Low |
| E3b | `interaction` is between −3 and −1: C is larger when the evidence is blocked than when it is readable. That is the direction of DJ's blur ladder, where the push grew from 4.6 to about 6.5 | Medium |
| E5b | With inpainted donors the patching effect at the evidence tokens is smaller than with blurred donors, as DJ's inpainting drop (11.2) is smaller than his blur drop (13.85) | Medium |

The E1 row was reworded on 13 December, before any knockout run. It first compared `d1 = yes` with all other items at medium confidence. Most of those other items were never checked, because DJ's list holds only items that still said yes after the blur.

### Version 4 (13 Dec, after E0, before R2)

| Exp. | Prediction | Confidence |
|---|---|---|
| E2 | Under `answer` and `asserted`, mean `loss_evidence` is larger than the whole-image loss under the same caption (1.89 and 2.69). Blocking the box alone costs more than blocking the whole image | Medium |
| E2 | D under `answer` and `asserted` is at least 60% of D under `none` | Low |
| Blurred image, `answer` caption | Mean `ld_blur_ko_evidence` is lower than mean `ld_blur_ko_allbut`. With only the rest of the scene readable, the answer is lower than with only the blurred patch readable | Low |

Terms used in version 4:

- The whole-image loss is `loss_all = ld_clean - ld_ko_all`. E0 measured its mean on the 208 matched present items: 1.89 under `answer` and 2.69 under `asserted`.
- `ld_blur_ko_evidence` is the score on DJ's blurred image (`perturb.blur_boxes`) with K-full on the evidence tokens, so only the rest of the scene is readable.
- `ld_blur_ko_allbut` is the score on the same blurred image with K-full on every image token outside the evidence set, so only the blurred patch is readable.

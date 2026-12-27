# What survives a change of ocean background?

The counterfactual encoder recognized two noisy copies of an identical excerpt particularly well. That advantage disappeared when the recordings shared no waveform samples. The planned test did **not** show an improvement over Perch.

[Protocol](plan.md) · [Reproduce](reproduce.md) · [Weights](counter.pt) · [File results](by_file.csv) · [Date differences](paired.csv) · [All conditions](scores.csv)

## First use of the Alaska Field subset

We froze the [protocol](https://github.com/shubhamjoshipromail-svg/orca-lab/commit/f9ce82e), [scoring code](https://github.com/shubhamjoshipromail-svg/orca-lab/commit/4ba8d70) and [checkpoint](https://github.com/shubhamjoshipromail-svg/orca-lab/commit/b89323f) before extracting test embeddings. The reserve provided 56 marks in 16 files across 11 dates after exclusions. Each query had to find its matching excerpt among other marks from the same file. We averaged both directions, then files within a date, then dates. Chance averaged 32.45%.

| Matching accuracy | Counterfactual | Prior SSL | Perch 2 | Mean log spectrum |
|---|---:|---:|---:|---:|
| First to last part, 0 dB (primary) | 41.92% | 40.21% | 44.26% | 52.21% |
| First to last part, −6 dB | 41.79% | 37.75% | 45.27% | 40.66% |
| First to last part, original audio | 47.35% | 44.32% | 43.94% | 55.62% |
| Same first part twice, 0 dB | 92.30% | 76.14% | 83.52% | 74.49% |

After adjusting each file for its number of choices, the primary score was 0.143 versus 0.187 for Perch. We won four dates, lost five and tied two (two-sided exact sign test p = 1.0). The small sample cannot establish equivalence. Simple frequency similarity performed well. Local noise continuity could contribute. These previously unused field excerpts have no verified encounter boundaries or call-type labels. They cannot settle cross-encounter call classification. External pretraining overlap is unknown. Treat this subset as development data going forward.

## What changed during training

We paired two views of each of the same 16,467 DFO detections with distinct real background clips drawn from 3,014 windows in 192 other files across 84 dates. We added power spectra at 0–20 dB. This leaves the original background present. We kept the [prior encoder](../ssl2/), seed and 975 updates. Both the donor pool and mixing levels changed, so this one run cannot isolate their effects. Evaluation added different held-out backgrounds to waveforms.

## Seven known call types

On the [development benchmark](development.csv), accuracy rose from 27.7% to 32.1%, versus 35.0% for Perch. Changing the added background switched 28.9% of predictions versus 48.9% previously and 36.9% for Perch. Correct answers under both mixtures reached 17.1% versus 11.7% previously and 18.6% for Perch. Fewer flips can include stable mistakes.

Claude's design review prompted the disjoint crops and simple baseline. Colab reproduced the scores from local checkpoints, frozen Perch vectors and archived development comparisons. New externally labeled encounters are necessary for a blind comparison.

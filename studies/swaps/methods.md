# How to reproduce the background challenge

The [protocol](plan.md) specifies the direction of transfer, primary outcomes and exclusions. This is a retrospective stress test of fixed representations. The human label belongs to the entire call. A central excerpt can omit defining components.

## Data and controls

The [transition archive](../../outputs/OrcaLab/cadence/timing.csv) contains calls followed by another annotation within ten seconds. We used 127 East Point queries across four dates and 113 Roberts Bank queries across thirteen dates. Reference and query sites always differ, in both directions. We screened for overlap with the factor training annotations by filename and time and removed exact waveform duplicates. The factor encoder was trained on S01 and S04 at some of these sites and dates. The other labels were unseen as targets by this encoder. Perch pretraining overlap is unknown.

From each of seven Boundary Pass and eleven Lime Kiln files, take the first available full pre-call second with no recorded annotation intersecting its first 900 ms. Use the first 600 ms for mixing. Unmarked calls and equipment coloration can remain. Each query has one donor from each site. Donors recur across queries. Scale each component to equal root mean square amplitude before summing, then set mixture RMS to 0.03. This ratio uses the whole foreground, including its original noise.

The [tonal reconstruction](tonal.py) uses 512-sample windows at 16 kHz with 128-sample hops. Keep up to three local spectral maxima per frame between 300 and 6200 Hz with original phase. Invert, normalize and use the identical result in both mixtures. The reconstruction discards harmonics and can preserve other sources. A change of predictions between mixtures is evidence of sensitivity to that donor change. It cannot establish background bias in unaltered recordings.

## Retrieval

Each trial offers seven candidate calls, one per label, with a common reference panel across models. Only the queries change. Perch sees the centered 600 ms resampled to 32 kHz and zero padded to five seconds. The shape branch sees the same interval at 20 kHz. Both use cosine distance. Spectrogram DTW uses 29 frames at 40 ms with 20 ms hop, 48 log-magnitude bands between 300 and 6300 Hz, temporal median subtraction per band, then frame normalization. Cost is cumulative cosine distance with fixed endpoints and horizontal, vertical or diagonal steps. This is a spectrogram baseline, distinct from expert-traced contour DTW. The separate duration baseline uses the full annotation length that the audio systems never receive.

The paired metrics count how often the predicted label changes across donors and how often both predictions are correct. All rates give equal weight to dates within each label, labels within each direction, and both directions. A uniform guess has expected accuracy 1/7. Reused references, repeated donors and dates preclude independent-trial inference.

## Running it

From this directory, NumPy and pandas suffice for `python score.py` followed by `python verify.py`. The [frozen vectors](vectors.npz) follow the row order of [queries](queries.csv) and [donors](donors.csv). The [reference panels](panels.csv) list archive row IDs.

For audio extraction use the [previous environment](../robust/reproduce.md), including the Perch ONNX model and the research release. Run `python prepare.py` then `python listen.py` here. The Python programs accept the project data root as their first argument. Credits and license information for the original recordings appear in [NOTICE](../../NOTICE.md).

# Running the study

Use a clean clone. The benchmark reuses the [background experiment](../swaps/) reference panels, not newly drawn prototypes. NumPy, pandas and threadpoolctl suffice to score the saved representations.

```sh
cd studies/ssl2
OPENBLAS_NUM_THREADS=1 python score.py
python checks.py
```

The three PyTorch checkpoints are the initial random weights and two final models. To train from the published spectra instead of running extraction, run from this folder with PyTorch installed. Save any checkpoints you want to keep elsewhere first. Exact floating-point reproducibility across hardware is not expected.

```sh
python learn.py
python embed.py
python score.py
python checks.py
```

To build the training inputs again, install requests, SciPy, soundfile and threadpoolctl. Run `python prep.py ../../downloads/dfocrp`. This reads the NOAA DCLDE annotations and streams individual FLAC recordings with object checksum verification. The cache contains only spectra and provenance. Check for failed downloads and rerun as needed. Compare the resulting manifest with the committed one. To reproduce AVES2 and the 600 ms evaluation tensors, follow the [discovery setup](../context/) for research assets and AVES2 weights and run `python test_data.py`. The extraction uses the project’s earlier EfficientNet-B0 code and its 128-bin log-mel front end. The waveform is normalized to the same RMS as in the original comparison.

## Scope and controls

* SSL pretraining uses no call labels, site objectives or evaluation scores. Human detections select the windows. Uncertain content, other animals and vessel noise can remain. Only one FLAC channel is used. No audio from the Alaska reserve is used.
* The small set selects 191 files by seeded permutation without stratification. Matched updates isolate the effect of a larger pool imperfectly. Composition changes too, and drawing with replacement repeats individual clips more often in the small run. Fifteen nominal epochs describe the full pool, rounded up to complete batches. The smaller run uses the same number of steps.
* The loss treats two transformed views of the same example as positives. Repeated batch draws of the identical example are masked as negatives. Other clips of the same call type can be false negatives. Added spectra come from other random training draws and can contain calls.
* Retrieval uses uncompressed feature vectors throughout. Probe preprocessing is learned separately in each training fold. Equal mass goes to each site, then type, then date and finally call. The ridge implementation uses an eigendecomposition of the weighted Gram matrix and a training-only scale. The 16-component analysis limits dimensionality. The full representation is a sensitivity check. The check script compares the dual implementation to an independent primal ridge solve on a synthetic dataset.
* The source-site probe predicts East Point or Roberts Bank from unmodified excerpts. The paired donor probe predicts Boundary Pass versus Lime Kiln from original-plus-background mixtures. Both versions of the same call leave training together. In addition to the query date, both assigned donor dates are excluded. The target is donor identity at site level, not whether a recording contains a boat or a whale.
* Only S10, S16 and S17 occur on two or more dates per site. The supported subset averages results for those queries while keeping the original seven-way choices. Few dates, reused background clips, date/site confounding, previous model exposure and one initialization limit inference. We do not treat reference panel redraws as new biological observations.

The source recordings are credited to Fisheries and Oceans Canada (DFO_CRP) through [NOAA DCLDE](https://www.dclde.org/challenges-and-data-sets) and [Palmer et al.](https://doi.org/10.1038/s41597-025-05281-5). The prepared spectra are centered crops, resampled, converted to log power and quantized. Source names, times, sampling rates and crop hashes are in training.csv. See [project credits](../../NOTICE.md).

## Query-date sensitivity

Run `python sensitivity.py` on the saved scores. This supplementary diagnostic reweights each date with a shared exponential draw across models and call types, renormalizing within each site and class. The middle 95% of 5,000 draws describe how changing the relative importance of the observed query days affects model differences. The panels, probes, backgrounds and trained weights stay fixed. These are not confidence intervals for new encounters. Classes with a single date at a site contribute no variation from that cell.

## Matched initial successes

As a secondary diagnostic, `python retention.py` takes only query and reference panel combinations on which both methods initially identified the correct label. The denominator is this subset's share of the original weighted mass. The numerator is the weighted fraction of this subset where a method is also correct with both added backgrounds. This conditions on easy examples and changes the denominator for each comparison. It describes a specific failure mode and cannot rank methods across rows.

## Alignment audit

Run `python alignment.py` using the audio extraction dependencies. The script checks the first, middle and last item of each of the seven input conditions. It verifies hash alignment for the raw crops, exact equality of the SSL input spectra and cosine agreement above 0.9999 for AVES2, Perch and the supervised shape branch. It checks ordering and preprocessing, not human annotation accuracy.

For both SSL runs the encoder accepts 600 ms at 16 kHz. The 48 by 48 representation uses 512-sample Hann analysis windows stepped by 192 samples and 48 groups of four frequency bins from 250 Hz to below 6250 Hz. Each example uses an 80 dB range below its own maximum with three quantization steps per dB. The CNN removes the temporal mean within frequency bands. After three convolutional stages it pools across time and retains three frequency regions, yielding 288 features. A separate projection head provides 96 contrastive features and is discarded at evaluation. Batches contain 256 examples and two views each, with shifts up to four frames, smooth spectral coloration, time masks and power-domain mixtures at random ratios of 3–25 dB. Varying nuisance factors this way also changes useful call information. A scalar loss is an optimization diagnostic, not evidence that the model recovered call structure.

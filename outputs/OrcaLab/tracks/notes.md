# Norway · Is one source followed by another?

**Species correction.** Field notes for recordings 31 and 65 explicitly mention humpbacks with orcas. The prior exclusion of known mixtures was incomplete. Treat the December 29 exchange as unassigned. Original analyses below are preserved for audit. See [updated analysis](../fjord/index.html).

**Inconclusive.** The classifier predicted detections in spatial sectors. Individual identities, species for each sound and true replies were unavailable. Repeated bearings can come from a group, an engine, reflections or a single animal. We cannot infer which whale addressed another. No signals were broadcast.

## What was processed

[Rychen et al., WhaleSonic, ETH Zürich](https://doi.org/10.3929/ethz-b-000722140), [public archive](https://libdrive.ethz.ch/index.php/s/teraP2NGnZWWSAi), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Each UTC excerpt lasts 180 s. One Tetra-A hydrophone on each of four separate buoys was read at 100 kHz with local positions each second, then downsampled to 20 kHz. This gives 21 minutes of elapsed time or 84 channel-minutes. Buoy C listening copies use a 450 Hz high-pass and soft limiting. Spectrograms show power relative to the median for each frequency in that minute. Previews retain background noise and all species.

| ID | UTC start | Location fits | Retained seconds | Moving high tone subset |
|---|---|---:|---:|---:|
|3|2023-11-27 23:21:07|88|11|5|
|9|2023-12-01 10:26:47|0|0|0|
|12|2023-12-02 09:53:00|7|4|2|
|23|2023-12-10 09:12:29|5|0|0|
|31|2023-12-12 10:50:45|0|0|0|
|65|2023-12-29 11:00:05|16|10|9|
|85|2024-01-08 12:09:57|78|45|13|

Google Colab read the catalog, scored eight independent curated examples and extracted multichannel data. The final local analysis used five sessions transferred from Colab and two read directly from ETH. A redundant cloud archive for the latter two was unnecessary. Claude Opus 5.5 and Fable 5.2 reviewed controls. Local code performed the main screening, localization, linking and fitting. Source clips were chosen for described orca activity, so these rates do not represent Norway as a whole.

## Humpbacks

The acoustic summaries missed mixed-species information in other fields. The original analysis included known mixtures. [Google’s humpback model](https://www.kaggle.com/models/google/humpback-whale/tensorFlow2/humpback-whale/1) ran on each channel at 10 kHz. We attached each 3.9124-second context to its final second with a one-second step and dropped the final incomplete output. The first three seconds were ineligible. We verified the alignment using truncated inputs. Any channel scoring at least 0.5 raised a flag, affecting 127 of 1,239 scored seconds. Of 73 geometrically eligible tonal seconds, two were flagged and one lacked a complete context. Seventy remained. The detector can also flag orcas or noise. The score is uncalibrated for these waters.

In the eight example clips (18 minutes total), the field team's humpback song clip had 94.4% positive windows, freestyle 17.0%, and mixed humpbacks and orcas 10.2%. These are fractions of windows flagged, not sensitivity estimates. The examples lack per-window species truth. The example audit retained all model outputs, including the last partial window. The primary analysis excluded partial windows. We cannot certify humpback removal.

## Tracking and controls

For each non-overlapping second, use phase-normalized cross-correlation over 0.8–8.5 kHz, up to four peaks per buoy pair and physically bounded delays. Require all four timing triangles to close within 0.8 ms. Fit one source at 15 m depth using 1470 m/s and current buoy positions, retaining RMS timing error up to 2.5 ms. An independently time-shifted array [0,19,47,73] seconds yielded zero fits versus 194 synchronized fits. This checks coherence. It does not identify the emitter.

Retain a radius of 75–3000 m, direction change up to 10° under alternative assumed depth and speed combinations, and at least ten pairs of consecutive strong, similar-frequency frames on three aligned sensors. A concurrent click may still drive location while a different sound supplies the tone. For each session, link only a single compatible prior observation in the last 20 s, with bearing tolerance capped at 6° and range ratio below 1.8. Multiple matches start a fresh group. No track IDs pass between dates. Thirteen groups contained repeated hits. Six did under the stricter filter. These are short associations, not whale counts.

On January 8, the same 1.17 kHz bin dominated 75 of 78 fitted windows. The additional exploratory filter requires at least eight consecutive frames with a shared peak above 2 kHz moving by three or more frequency bins. It retained 29 seconds overall. Neither gate can prove the tone and location belong to the same individual. On the two arrays spanning more than 1 km, two-second overlapping windows recovered just two location fits per date, excluded from forecasting. Gaps indicate detector limits as well as possible silence.

Injected harmonic sweeps with known positions gave 417/420 estimates within 5° at 0 or +10 dB relative to in-band background. The simulation used the same sound speed and geometric assumptions as the estimator and omitted multipath. It is a software sanity check. It cannot measure accuracy on wild whales.

## Prediction

One session per date, all seven held out in turn. Session labels and bearing group identifiers were excluded from the classifier. No overlap between training and held-out dates. The same whale could recur. Date and encounter are proxies. Earlier calls in a test session were observable. Positions were binned into four 90° sectors around the array center. For seconds 24–174 with no hit in the target sector at the preceding second, predict a new detection there. The baseline uses target history, older shared activity and past amplitude. The competing model adds counts across the array 2–5 seconds earlier. A fixed logistic model (C=0.25) was refitted in each fold. No future information was used as a predictor apart from the explicitly labeled future placebo. One second can produce at most one fitted source. The outcome captures detection and masking, and adjacent predictions are dependent.

| Mean of date-level Brier scores | Error, lower is better |
|---|---:|
| Baseline | 0.0102615 |
| Add opposite sector | 0.0102623 |
| Adjacent sector control | 0.0102608 |
| Future control, diagnostic only | 0.0102622 |

Adding opposite activity improved only one of seven dates. Of 43 new detections, one had an opposite-sector hit 2–5 seconds earlier. There were 180 forecast rows with such prior activity. Our minimum evidence rule required five coincidences on each of four dates. No date met it. Sparse positives make the absolute errors look small. Three dates had no usable onsets. This test cannot establish absence of response. The original plan was saved locally. The evaluator was updated before scoring to trim a partial model output. Additional moving-tone, band and longer-window checks are exploratory.

## Review candidate

December 29, 11:01:58 and 11:02:03 UTC, 113 and 118 seconds into the clip. Estimated bearings 313.4° and 120.7°, RMS residuals 0.66 and 0.11 ms. A low-band fit roughly reproduced both angles. Neither fit closed in the 3–8.5 kHz band alone. The maximum song scores were 0.086 and 0.128. The pair survived the moving-tone check but vanished with the stricter 0.1 song threshold. The 12-second review clip starts 3 seconds before the first candidate. Five seconds is the gap between bins, not a measured response latency.

The most useful next evidence would be independent species and caller observations synchronized to these UTC intervals, ideally matched tag tracks or focal follows. A denser set of spatially separable, verified callers is necessary before testing individual responses.

## Files

The analysis archive includes scripts, exact per-channel screen scores, timing and geometry tables, the field catalog, controls and run logs. Run reproduce.sh from work/tracks in the existing project with Python, requests, h5py, scipy, numpy, pandas, TensorFlow, soundfile, matplotlib and scikit-learn. It can reuse cached results. For a fresh run, use an empty working folder with the scripts, catalog.json and r.txt, retaining the work/tracks folder structure and the parent explorer. Source downloads can take significant time. The two duplicate evaluate.py entries in lock.txt record the before/after context trimming change. Public data access can change.

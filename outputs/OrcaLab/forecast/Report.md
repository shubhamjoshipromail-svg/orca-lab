# Can call-like sound help predict a whale's next descent?

[Listen and inspect forecasts](index.html) · [Locked plan](protocol.md) · [Code and weights](code/) · [Reproducible Colab notebook](OrcaForecast.ipynb) · [Predictions](predictions.csv)

**The call detector failed the prospective test.** Movement had the lowest probability error in both held-out deployments. Adding call scores to movement and environmental audio produced a small benefit on one deployment and a small loss on the other. The same model usually did better when its call features were shifted out of time. These results concern one detector and one physical behavior. They do not tell us whether the whales were communicating.

## What we measured

We downloaded 51 DTAG-2 files and five calibrated movement records (27,655,063,261 bytes) to temporary Colab storage. The study sampled one fixed forecast origin per minute inside the span from first to last recorded dive in the source T table. This retrospective availability filter uses the documented observation span. It does not select individual dives by future success. The five deployments cover two calendar weeks in two years. Deployment is our proxy for an encounter. There is no independent whale identity split.

For a forecast at t, inputs comprised 18 seconds of raw pressure and accelerometer data ending 0.25 seconds before t and 14.5 seconds of first-channel audio beginning about 15 seconds before t. No inputs were taken from calibrated dive outcomes. Reference depth was the median at t+5 to t+6 seconds. The event occurred if the deepest one-second median from t+10 up to t+40 was at least 5 m deeper. This includes continuing descents. It is neither an isolated dive-onset test nor a test of prey capture. The 221 dive rows described in the earlier inventory are a separate foraging subset and were not used as forecast examples.

| Deployment | Role | Windows | Descents | Blocks used |
|---|---|---:|---:|---:|
| oo10_261m | Fit | 39 | 7 | 2 |
| oo10_264m | Fit | 147 | 16 | 6 |
| oo10_265m | Fit | 287 | 70 | 13 |
| oo14_263m | Unseen | 343 | 47 | 13 |
| oo14_264m | Unseen | 28 | 8 | 2 |

The 844 non-overlapping windows contain about 3.4 hours of sampled audio. All 51 blocks were decoded and 36 supplied complete eligible windows. The shorter test contributes only eight positives. Minutes from one deployment are serially related. Treat the two deployments as the replication units.

## How the models performed

Standardized logistic regression, C = 0.1, fixed before scoring. Brier error measures squared error of forecast probabilities. Lower is better. AUC evaluates event ranking, where 0.5 is chance. The primary comparison uses Brier error averaged equally across deployments.

| Inputs | 263m error | 264m error | Mean error | 263m AUC | 264m AUC |
|---|---:|---:|---:|---:|---:|
| Training prevalence | .1218 | .2120 | .1669 | .500 | .500 |
| Movement | .1049 | .1204 | .1127 | .765 | .844 |
| Call scores | .1253 | .2222 | .1738 | .468 | .331 |
| Movement + environment | .1337 | .1516 | .1427 | .679 | .806 |
| Movement + environment + calls | .1304 | .1525 | .1415 | .674 | .825 |

The primary gain was 0.00120. The planned test required positive gains on both deployments and a gain above the 95th percentile of 999 circular shifts (0.00887). Neither condition passed. In 960 of 999 shifts, the gain matched or exceeded the aligned result. Each shift moved all three call features together by at least two forecast positions within each test deployment, leaving other predictors unchanged. This diagnostic can also disrupt correlations with movement or noise. It is not a population-level significance test. The low call-only AUC is not a reason to invert the classifier after seeing these results.

## Leakage, timing and decoder audit

- The protocol, thresholds, model inputs and split were hashed before scoring. The original bundle and lock are retained at the top level. A storage-layout correction was necessary after the original decoder produced zero usable windows. Each 270,336-byte storage block has 14 leading and two trailing bytes outside the frame stream. The revised [code lock](code/lock.sha256) records this change. No target or test score was used to diagnose it. This is a local audit trail without external custody.
- The three 2010 deployments alone determined feature scaling, model coefficients and the prevalence predictor. The separate shore detector used other sites and years. No deployment IDs, timestamps, filenames, future measurements, or dive indices entered the predictors. No file or identical PCM input crossed the split. The separation is at least two seconds between successive complete input-to-outcome intervals. Exact hashes do not detect every possible near-duplicate or repeated encounter with a known animal.
- Every file matched the source MD5. The decoder found 20,722,783 audio frames. Of adjacent frame pairs checked, 20,714,310 matched the next frame's stored sample and three disagreed. This is an independent implementation with residual decoding uncertainty. It has not been compared bit-for-bit to the manufacturer's Windows decoder. The code skips time gaps, but a post-score trace located the three disagreements at 658.605, 375.644 and 16239.466 seconds in their respective files. None intersected any forecast audio. See [block audit](blocks.csv).
- Raw tag pressure correlated with calibrated depth at 0.99974 or higher per deployment. This checks gross clock correspondence, not sample-level synchronization. The five-second guard and direct use of raw sensors limit sensitivity to small offsets and two-sided calibration filters. See [alignment](alignment.csv).
- [Automated guard tests](code/test_guard.py) using simulated inputs confirmed that replacing test labels changed neither fitted weights nor predictions, changing test covariates left weights unchanged, and deliberate duplicate, overlap and cutoff violations failed. Repeating the fit locally on exported features reproduced every probability within 6 × 10⁻¹⁶. Both test deployments are now spent for model development.

## What the microphone detects

A detector trained on 272 human-labeled East Point calls and 272 nearby gap examples used band prominence and spectral change, with no source tag data or behavior labels. It ranked 94/96 Lime Kiln calls above their same-file gap and had an AUC of 0.993 on those shore examples. The detector saw primarily S01 and S04 in training. A shore gap may contain an unannotated signal. Tag microphones encounter flow, clicks, handling noise and sound from other animals. The environment model includes low-frequency flow, broadband level and high-frequency energy and crest factor as proxies. It cannot completely isolate social calls, whale orientation, range or boat noise.

The two 2014 deployments showed correlations of −0.35 and −0.34 between mean call score and the low-frequency flow feature. This post-score diagnostic suggests a possible audibility confound. An identified caller is required to distinguish production from perception.

## Listening audit

The Colab export reconstructed all 844 audio windows and matched each against the SHA-256 of its original 192 kHz first-channel PCM input. The explorer includes the 371 test windows as downsampled and peak-normalized FLACs. Spectrograms show background-relative amplitude. The highlighted half-second is estimated from the listening copy. Median absolute difference in maximum score versus the original was 0.000064, with a maximum difference of 0.0272.

The highest mean scores on oo14_264m include [broadband bursts at 2325 s](audio/oo14_264m_2325.flac), [curved harmonic stacks at 2685 s](audio/oo14_264m_2685.flac) and [regular pulses at 1125 s](audio/oo14_264m_1125.flac). These examples were selected after scoring to illustrate ambiguity. They do not establish source identity or a false positive rate.

## Next test

First obtain independent tag-level annotation of social calls, whistles, clicks, vessels and flow from a blinded sample balanced across detector scores and noise levels. Check detection within noise strata before predicting responses. Prioritize synchronized, localized pairs where the caller and listener can be separated. A useful endpoint is an identifiable listener changing heading or spacing after a call relative to matched moments with the same movement and social context. Reserve fresh deployments before any new confirmatory analysis.

## Data and reproducibility

Data from Tennessen et al. (2024), NOAA Fisheries Northwest Fisheries Science Center and Fisheries and Oceans Canada, CC BY 4.0. [Movement](https://zenodo.org/records/13308835) · [2010 audio](https://zenodo.org/records/13333019) · [2014 audio](https://zenodo.org/records/13328931). The listening excerpts are normalized, downsampled adaptations. The original audio blocks are temporary on Colab. The local notebook embeds the corrected code, detector weights, public inventory and hash checks. Run it on a fresh CPU runtime with at least 32 GB free. The archived weights permit reproduction without retraining the shore detector. The separate detector training script uses the earlier project audio cache.

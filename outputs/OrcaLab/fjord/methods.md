# Tracking possible sources in Norway

[WhaleSonic, Rychen et al., ETH Zürich](https://doi.org/10.3929/ethz-b-000722140) · [Public archive](https://libdrive.ethz.ch/index.php/s/teraP2NGnZWWSAi) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We extracted one 180-second excerpt per file, using Tetra-A at four buoys at 100 kHz, decimated to 20 kHz. Listening copies use buoy C with a 350 Hz high-pass filter and soft limiting. They include rejected audio. No underwater playback took place.


## Results and interpretation

Across 17 excerpts on 14 dates there were 453 location fits, zero fits under the single clock-offset control, 140 retained one-second observations and 23 repeated track numbers. The detector flagged 1,133 of 3,009 complete contexts. These are counts of signals and tracker assignments. They cannot give a whale count.

Neither primary excerpt produced a position fit. The five mixed-risk days yielded 16 forecast origins on four dates. There were 14 without a qualifying later detection and two followed by unresolved low-band detections. ID 17 second 42 was followed at second 47. ID 58 second 38 was followed at second 46. No forecast was followed by a known other track. Only three horizons were free of detector alerts across all ten later seconds. The only repeated track in this group, ID 17 at seconds 47 and 64, was 17 seconds apart and outside the horizon. Shuffles yielded at least as many repeat links about 51% of the time there.

The largest excess in the exploratory spatial shuffle occurred on ID 11, a previously used date. Fifteen repeat observations versus 9.15 on average in the shuffled sequence gave an unadjusted tail fraction of 0.014. This was selected across 17 excerpts and does not survive a Bonferroni correction. An engine near a fishing boat could also persist. All 32 peaks there were at or below 1,250 Hz, immediately above the lower analysis boundary of 1,172 Hz.

**The sound model cannot establish a frequency effect.** All 51 training observations were in the lower band. Forty-eight were at or below 1,250 Hz. Four of the 16 mixed-date origins fell in the high band. Those queries fall back to history. Low-band queries update that baseline with the same training observations, changing smoothing without learning a between-band contrast. A constant prediction of no detection would match 14 of 16 source outcomes. The small loss differences cannot support communication claims. Future training needs independently identified callers and call labels and an explicit training-variation check before scoring.

The retained test set has been inspected and is now development material. The first 60 seconds of recording 57 were also reprocessed from truncated raw audio. All guarded waveforms matched and all four channel veto decisions matched across 57 contexts each. That interval had no location fits. A separate 90-second audio truncation reproduced the three position estimates in its interval.

## Sampling and species

Recording numbers are zero-based catalog indices. The split and reasons are in protocol.md. The field notes guided selection before scoring, so these samples cannot estimate regional prevalence. The two primary recordings have different limitations. ID 39 is fin-whale dominated with isolated orca calls reported in the file. ID 44 has orcas seen during deployment, plus engine and sperm whale sounds. Visual presence does not establish a calling animal. The remaining five new dates are mixed-risk. ID 57 shares its deployment with mixed recordings. IDs 10, 11 and 30 are new excerpts on old dates and receive no test scores.

[Google's humpback model](https://www.kaggle.com/models/google/humpback-whale/tensorFlow2/humpback-whale/1) runs on each channel at 10 kHz. Mark a second unavailable if any score is at least 0.1 or lacks the full context. A 3.9124-second window beginning at the start of second t−3 ends 87.6 ms before the end of second t. This leaves a short blind interval. Regional sensitivity and specificity are unknown, particularly for non-song calls. No positive orca species label is inferred.

## Geometry and labels

The analysis selects at most one sound each second and cannot resolve simultaneous answers. It requires consistent phase delays at all six pairs of receivers, timing closure within 0.8 ms, a fit within 2.5 ms RMS, a range of 75–3000 m, stability under alternative depth and sound speed assumptions and shared tonal ridges. The delay search uses a conservative slow speed bound. The fit assumes a depth of 15 m and speed of 1470 m/s. Large direct peaks can affect the local correlation threshold. Clock offsets of 0, 19, 47 and 73 s test coincidental alignment.

Last-known positions are linked forward for up to 20 seconds within both the original bearing and range gates and 35 m plus 8 m/s of horizontal displacement. Two observations suffice for a displayed track. Conflicting matches create a fresh number. Position error can split a caller or merge a group. The playback axis is estimated bearing rather than position. The post-plan chance diagnostic permutes spatial observations across retained times 999 times within each excerpt. It preserves receiver-relative bearings and their original global coordinates. Recurrent loud directions can generate repeat links by chance. This diagnostic cannot establish individual identity.

## Forecasting

Development uses 47 origins with a full prediction horizon. The timing and source targets are defined in protocol.md. Recent means the most recently detected other source within 20 seconds. Known means another source already in that history. Unresolved includes new sources and failed links. The high or low band is the median shared dominant spectral peak at or above versus below 3 kHz. This is unaligned across receivers and may include noise. It is not a catalog call type. We do not assign Pacific labels to Norwegian whales.

The predictor sees only recent-other presence and current and preceding sound bands. It uses smoothed training frequencies. Each target gets a separate probability distribution. The forecast clock starts at the end of the current one-second bin and the delays compare bin indices. Adjacent bins are skipped. A veto can split a bout. The outcome “none” means no qualifying detection, including missed audio. The coverage table separately counts origins with no veto over the following ten seconds. Scores are sums of squared class probability errors per origin, averaged first within date and then over dates with eligible origins. One recording per evaluation date. Empty dates remain in the session table.

## Reproduction

Extract code.zip into a fresh directory. Use Python 3 with NumPy, SciPy, pandas, requests, h5py, soundfile and TensorFlow. From work/fjord set PYTHONPATH to include ../tracks and put the Google SavedModel in hb. Run reproduce.py to retrieve excerpts, then intake.py, finish.sh with bash, coverage.py and verify.py. Use an empty Downloads directory for fresh runs to avoid importing precomputed excerpts. The large raw files and model are excluded. The independently replayable scoring stage needs only forecast.py and inputs.json. Run python3 -I forecast.py with inputs.json as stdin and compare stdout against probabilities.json. See audit.md for limitations.

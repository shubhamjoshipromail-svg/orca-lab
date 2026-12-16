# Shared pattern test · Northeast Pacific

We used 897 labeled transitions in 114 files from the NOAA DCLDE killer whale archive. See the adjacent cadence/methods.md for provenance. The catalog includes only eligible consecutive labels within 10 s. Forecasts are conditional on that selection and cannot predict whether a whale will call at all.

East Point and Lime Kiln contributed 519 training examples on 14 dates. Boundary Pass and Roberts Bank contributed 378 test examples on 24 different dates. We checked exact call waveform hashes for duplication. No waveform beyond the annotated call end entered the predictors. History uses earlier labels and timings. The held-out archive had been used previously and label availability at test sites informed which types to consider. Dates need not equal independent encounters. Annotation errors, overlapping sound, receiver effects, orientation and shared pods remain possible. There are no individual IDs or independent species checks here. These Pacific clips cannot answer who replied in Norway.

## What transferred

We learned 48 shapes from 240 ms windows every 40 ms at 16 kHz, using spectral contrast and removing each frequency's time mean. These fixed windows can straddle acoustic events. They are not inferred phonemes. We selected prototype 15 across S01 and S10 by the smaller training date-average advantage over reversed frame order. A hit required a best cosine above 0.31919232 and a positive difference from the best reverse match. The threshold is a training reference, not a test false-positive guarantee. Longer calls offer more opportunities. Where all windows fail filtering, scores are zero. Playback uses a 250 Hz high-pass filter and peak normalization for listening only.

Boundary Pass had 5/88 S01 hits and 0/4 S10 hits. Roberts Bank had 0/30 and 0/6. Three hits also occurred in other types. All eight were at least 120 ms from both edges. S01 mean margins were positive at both sites, but restricting to the first 400 ms changed Roberts Bank to negative. S10 margins were negative at both sites. The combined equal-date margin was 0.0110 (95% date bootstrap −0.0083 to 0.0332). Small S10 counts make absence difficult to assess. No shared unit was validated.

## Forecast and controls

Each logistic model uses current type, duration, call history, level and static spectrum. Add 48 features per comparison. Compare squared error within date and average across dates. Intervals resample dates 10,000 times. Pooled AUC weights calls differently. The forward gain was positive at both sites but its interval included zero and reversed patterns had larger mean gain. In transfer.csv match_vs_prior is forward minus preceding score. Earlier audio can include real calls.

The frozen scoring mask yielded all-zero features for 79 test calls and 290 prior windows. A post hoc check retained weak windows, kept the original dictionary, recalibrated the cutoff on reversed training scores (0.346575), and refit the forecast on training only. All test calls and 376 prior windows then had features. S01 hits fell to three, all at Boundary Pass. S10 still had none. Forward gain was −0.00075 (−0.00813 to 0.00657), backward +0.00313 and preceding +0.00272. There is no reliable forecasting advantage or demonstration of noise invariance.

## Reproduction

Extract code.zip at a project root. From work/units verify frozen.sha256 with shasum -a 256 -c frozen.sha256. Run obtain.py, shapes.py, publish.py, sensitivity.py and export_ui.py in order with Python 3, numpy, scipy, pandas, requests, soundfile, scikit-learn, matplotlib and threadpoolctl. Acquisition needs network access. The frozen files document local choices before scoring. The sensitivity check and display were added later.

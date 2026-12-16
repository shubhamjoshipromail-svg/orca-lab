# Overlapping calls · what the experiment establishes

**Species correction.** Field notes for recordings 31 and 65 explicitly mention humpbacks with orcas. The prior exclusion of known mixtures was incomplete. Treat the December 29 exchange as unassigned. Original analyses below are preserved for audit. See [updated analysis](../fjord/index.html).

**Result.** In 49 controlled mixtures with both calls drawn from one original East Point file, a four-buoy beamformer and a two-label classifier assigned S01 and S04 to the correct bearings 37 times. All 49 pairs passed the localization and echo checks used in the assignment test. We have no verified example of two wild individuals responding to each other.

## Why we tested this

The earlier tracker selected one location per second. A single sound arriving at several microphones, a reflection, or one louder animal can obscure an exchange. To test the ability to recover distinct calls, we needed known sources and directions. The Pacific annotations supply call labels. Simulated transmission supplies directions. The Norwegian recordings supply array positions and real background, including sounds from unknown animals. These constructed scenes do not establish that Norwegian orcas use Pacific call categories.

## Multiple location estimates

We used the existing 21 minutes at seven dates, four synchronized 20 kHz channels each. For two-second windows with one-second steps we kept up to ten peaks per pair of sensors. Candidate arrival times had to agree on all four triangles within 0.5 ms. We fitted horizontal locations using 15 m assumed depth and 1470 m/s sound speed, required timing RMS at most 2.5 ms and radius 75–3000 m, and rejected similar delay sets and bearings closer than 15°. Each window can retain up to four estimates. Secondary estimates can belong to different moments in a window. Beamforming shifts channels by estimated delays and averages their common interval.

## Echo challenge

In the first test, Roberts Bank clips were mixed into five sessions. A simple normalized waveform cross-correlation threshold below 0.50 accepted 35/150 echo trials and correctly recovered both bearings in 141/150 two-clip mixtures. Adding the existing moving high-tone screen recovered only 11 of 150 true pairs and still passed four echoes. This screen can discard known calls. We did not use it as a condition for a controlled assignment when both call labels were supplied.

A reflection should produce a related set of within-channel lags across the array. The new check compares four whitened autocorrelation traces after correcting for the two candidate paths. It rejects a peak above or equal to six times the reference RMS on at least three sensors at one common offset. We evaluated this threshold with Boundary Pass calls on two development sessions. Some simulated paths are artificial delayed copies from another direction, without constraints from local bathymetry.

The second stress test used a different call pool of 222 distinct East Point clips across 150 scenarios, each run as a single source, a delayed low-pass filtered copy, and two distinct clips. The five Norwegian sessions were reused. Delays varied from 60 to 350 ms, second-source amplitude from 0.45 to 0.95, and nominal input level from 0 to +12 dB. Bearings were drawn 45–180° apart. Estimates had to be at least 30° apart and within 8° of each true bearing for a correct two-call recovery.

| Check | Echo trials accepted | Single-injection trials accepted | Correctly located two-call trials |
|---|---:|---:|---:|
| Four-buoy echo check | 2/150 | 3/150 | 124/150 |
| Both echo and waveform checks | 1/150 | 3/150 | 116/150 |

The waveform check alone accepted 31/150 echoes on this same challenge. The echo check alone accepted 125 two-clip cases, including one incorrectly located pair. Correct localizations rose from 34/50 at 0 dB to 47/50 at +12 dB. All trials were injections into real recordings that can themselves contain multiple sources. The simulation omitted realistic reverberant fields and propagation variability. These are engineering checks, not estimates of wild caller recognition accuracy.

## Call labels after separation

A standardized logistic classifier used 158 S01 and 30 S04 catalog clips from Boundary Pass and Roberts Bank, with class balancing. Inputs were spectral maxima and frequency contrast summaries. All classifier tests used East Point audio. Each trial included one clip of each type, centered together at the same nominal +6 dB and assigned randomly to paths. No event labels entered localization. Estimated bearings were matched to simulated truth for scoring. The direction with the higher S01 score received S01. This is a forced choice, with a 50% assignment baseline when both bearings are localized.

| Assignment method | 100 pairs | 49 same-file pairs |
|---|---:|---:|
| Reference clips before mixing | 86/100 | 41/49 |
| Delay-and-sum beams | 76/96 localized, 76/100 overall | 37/49 |
| Additional coherence mask | 48/96 localized, 48/100 overall | 33/49 |

The prespecified coherence mask failed in the first run. The simple beam result motivated the same-file check, which is exploratory. The 49 follow-up pairs used 98 distinct non-overlapping annotated clips from 14 files on five dates, with each pair drawn from one file. Source clips can recur between experiments. July 11 supplied 35/49 pairs and 26 correct results. Excluding it leaves 11/14. One Norwegian background had only 3/9 correct. The 49 trials cannot be treated as 49 independent encounters. The original environmental noise, local source conditions and duration cues may still affect the scores. Directional playback is normalized, and the reference clips are bandpassed and tapered. The extra mask is omitted from playback.

## Wild evidence

Across 1,253 overlapping windows we found 259 estimates, compared with zero under one independently shifted channel control. Nine windows had two estimates. None passed all field screens together, requiring separation ≥30°, beam correlation <0.50, echo score <6, at least eight moving high-frequency frames on both aligned views, and a maximum trailing humpback score <0.5. The field song detector misses some humpback sounds. A low score cannot confirm an orca. No inference of an absence of overlap is justified given the weak moving-tone sensitivity.

The December 29 window starting at 11:02:18 UTC had two moving tones but only 24.7° separation and a beam correlation of 0.73. It cannot be treated as two callers. Shared sound can leak into both beams. Validation now needs additional hydrophones or tags that independently confirm sources, along with species and call labels for these waters.

## Reproduction and provenance

[Rychen et al., WhaleSonic, ETH Zürich](https://doi.org/10.3929/ethz-b-000722140), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Excerpts and time shifts are derived from four buoy channels documented in the adjacent tracks folder. Pacific audio and annotations are from the [NOAA DCLDE archive](https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?prefix=dclde%2F2027%2Fdclde_2027_killer_whales%2F&delimiter=%2F), SIMRES East Point and VFPA Boundary Pass and Roberts Bank. The example clips are processed research derivatives. See epclips.csv in code.zip for the file and original time interval of each clip.

For this project, unpack code.zip into work/tracks alongside the existing NPZ extracts, with the original work/flac, work/chorus/events.json, discovery audio, observations and tracks/seconds.csv retained. Run bash rerun.sh. Python dependencies are NumPy, SciPy, pandas, soundfile and scikit-learn. Experiments run locally. The plan file was extended for the fresh call pool after the initial hash was recorded. Later hashes record the corresponding changes. These local timestamps are not external preregistration.

# Orca Lab · Switches and source timing

## Predicting a change of call type

We trained on 519 adjacent transitions from 14 dates at East Point and Lime Kiln. For this task both Boundary Pass and Roberts Bank were excluded from fitting in their entirety. They contributed 378 transitions on 24 other dates. Earlier S01 work used some of the same recordings. These sites were unseen by the switch model, but the archive was already familiar. Previous sequence test dates could enter development here. Recording dates approximate encounters. Pods or individuals may recur across dates, and the split tests geographic transfer to historical data.

The source is the [NOAA DCLDE archive](https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?prefix=dclde%2F2027%2Fdclde_2027_killer_whales%2F&delimiter=%2F), using SIMRES, SMRU and VFPA annotations. We took medium or high confidence Southern Resident S-number labels with optional i/v suffixes. Unknowns, other annotations, overlaps, file boundaries and long gaps interrupt the history. Exact duplicates collapse. Missing annotations can still hide sounds.

At current call end, predict whether the next label differs, conditional on an eligible adjacent event within 10 s. The model uses human call types. It cannot predict silence, exact onset time, individual identity or intention. The next event determines eligibility and outcome only. Earlier observed test calls can enter history, with model weights fixed. We excluded file names, dates, locations, future gaps and next-call measurements from predictors. No audio embeddings were used. This avoids direct noise cues, though detectability and labeling differences can affect these sequences.

Logistic regression with C = 0.1 used one-hot current type and log duration. History adds previous type, log repetition length, previous gap transformed with log1p, history availability, depth and changes over up to four prior calls. The CSV stores duration, run and gap on these transformed scales. The plan and hashes were saved locally before fitting, without external preregistration. Colab reproduced all three runs. To repeat, supply switch.zip to the linked notebook, or unzip and run python model.py with NumPy, pandas and scikit-learn. See results.txt for all metrics. Brier is mean squared probability error, lower is better. Positive gain favors history.

| Evaluation | Dates improved | Equal-date Brier gain | 95% date bootstrap | Pooled AUC baseline → history |
|---|---:|---:|---:|---:|
| 10 seconds | 17/24 | .00995 | .00139 to .01832 | .671 → .693 |
| High confidence only | 16/22 | .00615 | −.00021 to .01329 | .663 → .711 |
| 5 seconds | 13/23 | .00287 | −.00477 to .01072 | .652 → .661 |

The planned criterion passed. Boundary Pass improved on 5/7 dates and Roberts Bank on 12/17. Ten thousand bootstrap draws resampled whole dates, assuming independent days. Three dates had one transition each. Per-transition Brier improved overall from .1766 to .1733 but worsened at Roberts Bank from .2028 to .2040. The small number of dates and sensitivity to weighting limit the conclusion.

Exploratory checks on the same holdout found mean AUC .693 → .753 across 17 days with both outcomes, and .549 → .564 within 26 day and type groups with both outcomes. Only 13 of those groups improved. Among triples, consecutive switches occurred in 5/12 versus 4/81 after repeats at Boundary Pass and 15/34 versus 15/63 at Roberts Bank. Matching day and current type left 11 groups with variation in both past and future switches, covering 81 transitions. Fixing margins and randomly pairing prior and next switches within each group gave 12.53 expected against 12 observed. This is descriptive because overlapping triples are dependent. Further hypotheses need fresh encounters.

## Norwegian array

[Rychen et al. 2026, WhaleSonic, ETH Zürich](https://doi.org/10.3929/ethz-b-000722140) · [Public files](https://libdrive.ethz.ch/index.php/s/teraP2NGnZWWSAi) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We excerpted Recordings/2023-12-21--09-37-31--00-55-56.hdf5, seconds 947 through 977 exclusive, one Tetra-A channel per buoy, A through D. WhaleSonic.npz holds pressure_Pa at 100 kHz and xyz_m tracks at 1 Hz. All 12 million samples were finite. Positions span 146–282 m pairwise. WAV previews are resampled to 20 kHz, high-pass filtered at 300 Hz and individually normalized. The buoy C spectrogram subtracts each frequency's median level.

Each one-second window uses phase-normalized cross-correlation over 0.8–8.5 kHz on all six pairs. Peak searches were constrained to estimated separation plus 6 m divided by 1430 m/s. A window passes if every triangle of pairwise delays closes to within 2 ms. All four triangles passed in 14 windows. No window passed in 49 circular controls with distinct whole-second shifts for each buoy. This exploratory control tests synchronization only. The excerpt was selected for high animal activity.

Eleven passing windows have A arriving about 145 ms after D. Two have A arriving about 99 ms before D. Second 18 has a third delay and hits the search boundary in a simple straight-line fit. We assumed 15 m depth and 1470 m/s for that diagnostic, with measured profile range 1468–1475 m/s. Distance and depth are uncertain. The dominant correlation can be driven by clicks, machinery, echoes, or a sound other than the visible tone. One-second windows can span multiple sounds. No species or speaker label follows from delay alone.

Next, isolate individual contours across the array, confirm them on withheld channels and match tracks to synchronized independent observations. [Miller et al. 2004](https://www.sciencedirect.com/science/article/pii/S0003347204000636) is the closest published precedent for attributed exchanges. I could not verify public event-level identities for that study, [Orcalize](https://zenodo.org/records/7657352), or [AirWhale](https://www.research-collection.ethz.ch/entities/researchdata/739eef7d-d786-4ec5-a8d8-ff3fe2927121). No external request has been sent.

Suggested request to the WhaleSonic team

Could you share any time-aligned focal follows, photo-ID or tag tracks, species annotations, or validated source locations for 21 December 2023 at 09:53:18–09:53:48 UTC in Jøkelfjord, and a second independent encounter? We would like to validate caller attribution before testing whether one animal's calls predict a different animal's subsequent calls. Anonymized tracks with timing uncertainty and reuse conditions would be sufficient.

## Reproduction

Unpack analysis.zip in work/switches under the project. The code expects the existing local annotation tree for prepare.py. Use the supplied frozen calls.json from switch.zip to bypass that step. Run model.py then check.py. For the array, run extract.py once for each letter A through D as its argument, then spatial.py and bands.py. Those scripts use the public ETH share, requests, h5py, SciPy, soundfile and matplotlib. Run fit.py in the output folder with WhaleSonic.npz and delays.csv. Rebuild the page with page.py from work/switches.

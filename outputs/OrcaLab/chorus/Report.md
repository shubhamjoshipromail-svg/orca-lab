# What did the call sequences tell us?

[Open the player](index.html) · [Study plan](plan.md) · [Reproduce the Colab experiment](reproduce.ipynb) · [Forecast details](forecast.csv) · [Order audit](order_audit.csv)

**The apparent advantage of ordering did not survive a stricter test.** The sequence model mainly learned to anticipate another S04. Of 72 scored targets from 33 bouts, 70 were S04. The model with labeled history missed both S10 targets. No evidence here identifies a second speaker, grammatical rule or meaning.

## Listen to the exceptions

On July 25, 2022 at East Point, the catalog marks four S04s, an S10 and two more S04s in bout B525. [Listen at the recorded pace](bout.wav). The opening is at second 64 in the original file. The S10 begins at 86.151 s, about 22.15 seconds into the clip. Its assigned probability was about 0.25%. The second S10 occurred in a different bout on the same date. The short excerpt player uses 640 ms midpoint crops and removes the pauses.

The layer selector applies spectrogram masks to the 34-second listening copy. A per-frequency lower quartile estimates the background, then time and frequency median filters divide the residual between sustained and impulsive components. All three layers sum to the original before WAV quantization to within 6 × 10⁻¹⁶ peak error. This checks reconstruction only. Whistles, pulsed calls, boats and clicks can occupy more than one layer. No ground-truth isolated sound sources are available. The [review directory](review/) contains 24 other examples split into three 96 kHz layers. The default listening copy is 24 kHz and omits ultrasound.

## What ran

Colab verified 158 unique audio files totaling 6,187,969,968 bytes against Google Cloud MD5 metadata. The [source hashes](hashes.json) preserve the filenames and SHA-256 values. We used 96 East Point recordings on eight development dates, 37 on five different test dates and 25 Lime Kiln recordings on four dates for transfer. These are holdouts from this fit. The project had seen some of the annotation metadata and Lime Kiln before. Dates do not ensure different whales, pods or encounters.

A supervised convolutional encoder classified 640 ms windows from full-band recordings resampled to 96 kHz using spectrum, change relative to the local spectrum and fine-scale amplitude. Its 48-dimensional embeddings went to a recurrent network with 32 hidden units. The network forecasts the next human-marked call type from previous clips. Only the typed variants receive previous catalog labels. The audio-only model still relies on annotated selection and boundaries. No model was trained to translate calls.

There were 2,261 training examples, 662 East Point test windows and 220 transfer windows. All 3,143 window hashes are distinct. Between-call gaps had to be 0.1–10 s. Other annotations, file boundaries and overlapping inputs interrupted the sequence. Training used 419 adjacent transitions from 255 bouts. Testing required at least two prior calls. July 26 supplied no eligible targets. Scaling and vocabulary came from training alone. Several targets in one bout share context and cannot count as independent encounters.

## Next-type prediction

Lower mean negative log probability in nats is better. Accuracy measures only the highest ranked choice.

| Input | Log loss | Accuracy |
|---|---:|---:|
| Ordered audio and past labels | 0.310 | 95.8% |
| Scrambled earlier history, last event fixed | 0.333 | 95.8% |
| Previous label only, Markov | 0.379 | 97.2% |
| Audio history only | 0.678 | 93.1% |
| Most recent audio only | 0.994 | 94.4% |
| Training type frequencies | 1.462 | 97.2% |

| Date | Targets | Ordered | Scrambled | Markov |
|---|---:|---:|---:|---:|
| June 28 | 6 | .158 | .195 | .253 |
| July 25 | 39 | .424 | .438 | .485 |
| August 9 | 4 | .149 | .198 | .253 |
| October 3 | 23 | .185 | .215 | .253 |

The original aggregate and date screen passed. So did the secondary audio-only loss comparison. However, shuffling during training also changes minibatch randomness. The secondary comparison uses different classifier families. Neither comparison isolates order.

**Post-score falsification.** I held the ordered GRU weights fixed, kept the latest call in place and evaluated every permutation of the earlier audio and label pairs. Only 39 prefixes allowed an earlier pair to swap. In just one prefix could the earlier label order change. Scrambling reduced loss by 0.00110 nats on average, helping on three dates. An illustrative 10,000-resample bout bootstrap interval for the ordered advantage was −0.00241 to +0.00019 nats. This does not capture date dependence. A repeat-only rule and diverse type switches are essential controls for future data.

## Separation quality

Macro F1 averages the four categories equally. The original estimates are preserved. The two follow-ups reuse held-out results for diagnosis and need new data for confirmation.

| Classifier | East Point | Lime Kiln |
|---|---:|---:|
| Original CNN | .403 | .472 |
| New balanced linear classifier on frozen embeddings | .537 | .565 |
| Combined learned and acoustic features | .576 | .611 |

The original CNN predicted gap on 233 of 312 held-out numbered calls. The logged loss is the last minibatch of each reported epoch, so the jump at epoch 15 alone cannot establish divergence. In five full-file scans, 65 of 289 time points marked solely as numbered calls were classified as calls. Of 4,244 points without a matching included class at their center, 80 were predicted as calls. These points can include uncertain labels or events elsewhere in the window. They are not verified negatives.

The exploratory combined classifier fit a class-balanced logistic model on the 1,208 development examples with local source audio, using the original embeddings and measured ridge, pulse and noise features. On East Point, 131 of 141 predicted numbered calls were correct, but 181 of 312 actual numbered calls were missed. At Lime Kiln, 97 of 107 predicted calls were correct, with 111 marked calls. Click recall was just 12/34 and 2/19 respectively. A separate acoustic tree model missed every click. Neither exploratory classifier was used to revise the original sequence results. Candidate selection for manual review is the current defensible use. The detector can skip calls and introduce artificial adjacency.

## Where to look for replies

The 37 additional East Point records support sequence work. A single channel cannot reliably separate self-repeats from exchanges. I checked four same-day tag pairs against archive headers and the study's tagID column. Both 2009 day 237 deployments used tag 244. Both deployments on each of 2011 days 224, 244 and 248 used tag 245. They cannot supply simultaneous dual-tag observations. [Tag metadata](https://zenodo.org/records/13308835) · [2009 recordings](https://zenodo.org/records/13333019) · [2011 recordings](https://zenodo.org/records/13328931).

The [ETH Tverrfjord array](https://www.research-collection.ethz.ch/entities/researchdata/739eef7d-d786-4ec5-a8d8-ff3fe2927121) describes seven synchronized hydrophones with localization metadata. Its public record exposed no downloadable audio bundles on inspection. Northern Norway contains a different population and multiple species. A separate source-localization analysis would be needed before inferring countercalling. [Miller et al.](https://www.sciencedirect.com/science/article/pii/S0003347204000636) provide a reference design using individual attribution. No individual-response data were verified in this run.

## Audit trail

The Colab results archive SHA-256 was dd9393672efdad4fa0f78c9546e2434548728f5776118d48f217e0749ae6b092. The frozen code and event inventory matched the [manifest](freeze.sha256). Local refitting from exported embeddings reproduced all 360 primary top choices with maximum log-loss deviation below 0.000001. The separate last-audio logistic control differed by at most 0.000072 nats per target. This verifies the sequence stage, not a second CNN training run.

The [Colab bundle](chorus.zip) contains the exact original training scripts and derived labels. Audio comes from the NOAA-hosted DCLDE killer whale collection, SIMRES East Point and SMRU Lime Kiln, with source URLs constructed in get.py. The local [analysis scripts](code/) use the project cache under work/chorus and work/flac. Post-score analyses include the order audit, alternative classification heads and listening layers. Claude Opus 5.5 contributed code and design review, and Fable 5.2 contributed sequence modeling and control reviews. No third-party model assigned the wildlife labels.

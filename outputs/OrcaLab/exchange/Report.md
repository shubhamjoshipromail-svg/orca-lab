# What follows S01?

[Compare and listen](index.html) · [Pre-scoring plan](plan.md) · [Call audit](audit.csv) · [Full results](results.txt) · [Sensitivity checks](sensitivity.txt)

**Decision.** Keep S01 as a reference for testing whether our measurements work. Stop using these two band changes to predict exchanges. Retain the S03 resemblance as a lead for independent replication. Prioritize predicting behavior from sound.

## What the recordings support

I used all 41 exact H/High S01, 29 S03 and 31 S04 annotations on four previously unused Lime Kiln dates in August 2019. The 25 one-minute source files include neighboring minutes from the same bouts. Two S03 calls extend into the next file and were joined across the boundary. Dates are proxies for encounters and can include the same animals. The date selection and label counts were visible before scoring. [Local checksums](lock.sha256) record the plan and code. There was no external custodian. These dates are now used.

**Do the bands change independently?** The measured changes covary. Lower and upper peak prominence changes had within-date Pearson r = 0.564, or 0.551 after accounting for duration and pre-call level. Daily correlations ranged from 0.077 to 0.682. Among 19 calls without another intersecting annotation, r = 0.478 and adjusted r = 0.360. Call-level permutation p went from 0.0004 to 0.0818 in the smaller set. P values are descriptive because nearby calls can be dependent. The test addresses linear association of particular features. It cannot establish how many sources a whale controls.

In the middle of S01, upper peaks were near integer multiples of lower peaks in 67% of qualifying samples averaged across calls versus 44% after randomly pairing calls within dates. In non-overlapping annotations the comparison was 72% versus 49%. This is compatible with harmonics. A smooth spectral tilt changed the raw 67% to 60–72%. With real background added, alignment was 50% versus 31% shuffled. In gaps alone it was 28% versus 26%. The gap control cautions against interpreting a frequency ratio alone as evidence for a unit.

**Noise and direction.** The original relative shift was positive in 41/41 calls, median +12.84 dB, and in 38/39 with an equal-RMS gap mixed in, median +10.96 dB. Gaps alone were positive in 24/39, median +0.50 dB. Two calls lacked a long enough unmarked gap. The two opposite tilts preserved the sign in 40/41 and 41/41. Correlation fell to 0.34 with added noise and was 0.24 in gaps alone. The large shift appears more robust than the correlation. Unmarked gaps can contain other animals. Tilting a spectrum does not simulate a turning whale, changing distance, reflections or masking. To separate orientation from acoustic production we need simultaneous views of the same call from different directions plus caller position and heading.

**Does an ordered pattern recur?** A template made from Boundary Pass S01 recognized 21/41 lower and 25/41 upper S01 patterns. The central 60% of each annotation was divided into six equal slices. Removing the mean spectrum and each slice's mean level reduced sensitivity to static spectral color and overall volume. A hit had to beat the calibration threshold and the order test across 720 permutations. This tests rough shape at a fixed relative location. A missed upper match can reflect low sensitivity.

| Class | Lower only | Upper only | Both | Total |
|---|---:|---:|---:|---:|
| S03 | 11 | 0 | 2 | 29 |
| S04 | 1 | 1 | 0 | 31 |

S03 cleared the initial screen on both available dates (4/7 and 7/22). All 11 lower-only hits survived both tilts. Five of the original 11 survived noise mixing. No lower-only hits appeared in the 26 S03 gap controls. S03 and S04 have different date distributions and S04 was represented in calibration, so their hit rates are descriptive.

A stricter **post hoc** audit removed intersecting annotations and comments indicating multiple calls, overlap, clicks or whistles. This left 1/3 and 2/7 lower-only hits on the two dates. Of these, LK1058 failed the added-noise test. LK1242 and LK1270 passed on August 27. The stricter set misses the original two-per-date criterion. Similar descending contours or a shared production mechanism could explain the resemblance. No new phoneme, independent channel or meaning is established.

## Forecast of a subsequent annotation

Training used 455 eligible S01 calls from Boundary Pass, Roberts Bank and East Point. The target was any exact high-confidence S01 beginning within five seconds after the call ended. All annotation tables supplied the histories. Restricting to five seconds of available recording on each side left 34 Lime Kiln trials, 10 positive. Overlapping windows can share a future event. The baseline used duration, two preceding call counts and RMS over the 150 ms before onset. The augmented model added both band changes. Each date had equal weight.

| August | Positive / eligible | Baseline Brier | With bands |
|---|---:|---:|---:|
| 17 | 4 / 9 | 0.2750 | 0.2755 |
| 22 | 1 / 10 | 0.1482 | 0.1559 |
| 25 | 2 / 8 | 0.2191 | 0.2198 |
| 27 | 3 / 7 | 0.2187 | 0.2148 |
| Mean | | 0.2153 | 0.2165 |

The augmented model improved one date. Lower Brier error means more accurate probabilities. This small difference provides no reason to advance the model. A repeated label can be the same animal calling twice. An absent label may reflect audibility or annotation choices. Only raw eligible S01 rows in measurements.csv enter the forecast comparison.

## Getting closer to two-way communication

1. **Predict a natural action.** [Paired inventory](tag_manifest.csv) links 51 audio blocks and five calibrated movement records to five Southern Resident deployments. I verified the [dive table](foraging_data.csv) against the archive checksum. It has 221 Southern Resident rows and 19 movement-derived capture indicators, 14 in one deployment. These deployments span only two calendar weeks in different years. The 27.66 GB of tag files are indexed only. They are separate from Lime Kiln. There is no evidence yet that S01 occurs in these tags.
2. **Test information beyond context.** Align tag clocks and dive indices, audit whose calls are audible, and freeze a pre-dive window before testing. Compare prior movement, recent diving, noise and click history with the same model plus social calls. Hold out entire deployments and report year transfer. Mask clicks and buzzes in the social-call input, compare time-shifted controls, and prevent any post-onset sound from entering predictors. Sparse captures make this a feasibility check for behavioral grounding. Seek more deployments for confirmation.
3. **Identify a recipient.** With array-localized and visually identified animals, test whether a particular recipient changes heading, spacing or call type after a signal compared with matched moments of the same activity. Measure whether a repeated or altered call follows an apparent missed response. A useful signal should generalize to new encounters and beat shared activity, caller identity and geometry.
4. **Test shared understanding.** A stronger future criterion is a voluntary, repeatable exchange in which each party can initiate a signal and the other selects the corresponding action in a new context. That requires specialist partners, blinded scoring and welfare review. This analysis is passive.

## Provenance and reproduction

[NOAA-hosted SMRU annotations](https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2027/dclde_2027_killer_whales/smru/annotations/annot_LimeKiln-Encounters_man_det.csv) and source recordings listed in download.py and source.sha256. Use download.py for acquisition because fetch.py originally assumed an exact minute and some files differ by 1 ms. From this directory with the project work folder present, run download.py, run.py, audit.py, sensitivity.py and page.py with Python 3, requests, pandas, numpy, scipy, soundfile, scikit-learn and Pillow. For a clean rebuild move cached development.pkl and test.pkl aside first. The pipeline uses the previous discovery audio, BP/RB tables and original East Point selections in work/sim. Listening files are normalized. Measurements use source levels. LK IDs correspond to zero-based annotation rows.

Tag data from Tennessen et al. (2024), CC BY 4.0, [movement and foraging](https://zenodo.org/records/13308835), [earlier audio](https://zenodo.org/records/13333019), [later audio](https://zenodo.org/records/13328931). Run tags.py to rebuild the inventory. For interpretation see [Miller et al. on identified exchanges](https://www.sciencedirect.com/science/article/pii/S0003347204000636), [Filatova on biphonic calls](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0236749) and [directional effects](https://pmc.ncbi.nlm.nih.gov/articles/PMC11966152/).

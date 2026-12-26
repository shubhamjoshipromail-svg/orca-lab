# Does call shape add information beyond duration?

**Development study.** We found evidence for additional acoustic information in Southern Resident S01 and S04 calls. Our small supervised encoder improved average prediction error over a frozen Perch 2 probe, but failed the planned all-sites criterion. Duration remained recoverable. We would not scale up training or claim superiority on new encounters from this evidence.

[Prior work](prior.md) · [Study design](methods.md) · [Reproduce](reproduce.md) · [All scores](scores.csv) · [Alaska reserve](reserve.csv)

## Why we changed the question

The [earlier 95.9% result](../context/) concerned assigning two calls to two known categories, given that each recording contained one of each. A user deploying a detector rarely knows that. We now classify one call at a time and test whether audio adds information to annotation length. Both tasks still use human boundaries.

## Three held-out sites, 605 calls, 24 dates

We fit models on two sites and predicted the third. The [initial comparison](gate.csv) ran in Colab and locally. Perch with explicit duration improved on duration alone at every site. Across 202 duration-matched pairs on 10 dates, Perch ranked S01 above S04 97.9% of the time, versus 65.7% using duration. A 10% match leaves some length information. The pairs reuse observations.

We then trained nine small convolutional encoders across three sites and three random seeds. The table shows site-balanced Brier loss, where **lower is better**. The CNN row averages seed predictions before scoring. All models except duration use a fitted classifier on acoustic features. The CNN also used call labels to train its features. The noise column adds synthetic pink noise at 0 dB to the same calls and keeps their original annotations.

| Features | Original audio | Added noise |
|---|---:|---:|
| Annotation length | 0.1463 | 0.1463 |
| Pooled spectrogram | 0.1643 | 0.2233 |
| Pooled spectrogram + length | 0.1226 | 0.1414 |
| Perch 2 | 0.1091 | 0.1920 |
| Perch 2 + length | 0.0892 | **0.1347** |
| CNN | 0.0768 | 0.1678 |
| CNN + length | **0.0734** | 0.1587 |

**The aggregate hides a reversal.** On original audio without explicit length, the CNN lost at Boundary Pass (0.1009 vs 0.0702) and won at East Point (0.1044 vs 0.1617) and Roberts Bank (0.0251 vs 0.0955). With explicit length it won only at Roberts Bank. Individual CNN seeds ranged from 0.0699 to 0.1160 overall without explicit length. The [all-sites goal](encoder-plan.md) failed.

**Noise resistance depends on the question.** Without explicit length, the CNN's error increased by 0.0910 versus 0.0829 for Perch. On noisy duration-matched pairs the CNN ranked correctly 70.4% of the time versus 77.7% for Perch. Training on the same noise family did not yield consistent robustness. Original field background was never removed.

**Equal width still carries timing information.** A separate probe recovered within-type log duration from CNN features with mean held-site Spearman correlation 0.442 versus 0.549 for Perch. [Individual correlations](recover.csv) vary widely. Spectral trajectories, interpolation and signal quality may all reveal timing. The evidence does not justify calling this representation duration invariant.

## Limits and decision

These sites informed previous experiments. The comparisons are retrospective and the held-site folds do not certify new encounters. S01 and S04 may be unusually easy. We lack independent annotations and automatic boundaries. A stronger test would vary boundary placement and background independently, compare more categories, and reserve whole new encounters with a data steward. See the [research decision](prior.md).

We acquired 766 marked excerpts from all 142 UAF source recordings in the provider workbook across 95 UTC dates. No encoder has processed this reserve in this study. The source marks times and populations without matching S01/S04 labels. This supports a future perturbation benchmark and cannot validate Southern Resident call-type recognition.

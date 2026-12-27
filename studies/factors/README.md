# Does separating call shape, timing and recording context improve transfer?

**Our model won the call-type comparison at a fourth site and lost the external population comparison. The planned success criterion failed.** A probe recovered more timing information from the shape embedding for S04 than from Perch. These results support neither general superiority nor full separation.

[Plan](plan.md) · [Model](model.py) · [Weights](factor.pt) · [All scores](scores.csv) · [Probes](probes.csv) · [Lime Kiln predictions](lime_pred.csv) · [Alaska predictions](ak_pred.csv)

## What is new here?

The broad idea has precedents. [SpeechSplit](https://arxiv.org/abs/2004.11284) separates rhythm, pitch, timbre and linguistic content. [Omran and colleagues](https://arxiv.org/abs/2203.15578) separate speech and environment codes. [Shi and colleagues](https://arxiv.org/abs/2412.20146) use separate encoders for shared and discriminative bird song features. [Stowell and colleagues](https://pmc.ncbi.nlm.nih.gov/articles/PMC6505557/) explicitly test background confounds in birds. Our targeted search found no exact match for this orca evaluation. That does not establish priority. The empirical question is whether retaining less recording information helps on one task while discarding useful cues for another.

## What we built

One supervised run used 605 previously analyzed S01 and S04 calls from Boundary Pass, East Point and Roberts Bank. We fixed the seed at 71 and trained for 12 epochs. The branches have separate inputs and objectives.

* **Shape** encodes a median-subtracted relative-time spectrogram into 64 numbers. We trained for call type, consistency under added pink noise and resistance to a within-type linear duration predictor through gradient reversal.
* **Timing** combines log duration with six learned envelope features trained to reconstruct relative energy over eight intervals.
* **Context** compresses median spectral levels inside the annotation into eight numbers and predicts adjacent spectral levels during training. This is a proxy for recording conditions. Neighboring audio can contain other calls. This branch does not recover a clean noise waveform.

The input pipelines differ. Perch uses the earlier centered 1.28 s excerpts with reflection padding on shorter clips. Our model sees the full annotated interval and received task-specific supervision. All feature sets use class-balanced logistic regression with training-only feature scaling. In the timing combinations, including Perch plus time, the learned envelope comes from our model. The duration-only feature includes a quadratic term.

## Results

Lower is better. Each column is a different problem. We average squared probability errors by date within each class, then average the class means.

| Features | Lime Kiln call type | Alaska population |
|---|---:|---:|
| Duration | 0.2647 | 0.2896 |
| Timing | 0.2353 | 0.1738 |
| Context | 0.2482 | 0.2763 |
| Shape | 0.0417 | 0.1738 |
| Shape + timing | 0.0500 | 0.1605 |
| All branches | 0.0596 | 0.1608 |
| Perch | 0.0829 | 0.1107 |
| Perch + duration | 0.1473 | 0.1422 |
| Perch + timing | 0.1237 | 0.1191 |

**Lime Kiln** contributed 59 S01 and 68 S04 annotations across 44 files on 7 dates. The prespecified shape plus timing comparison beat Perch plus duration. Shape alone did better still. Two dates had only one call type. The project previously examined annotations and a subset of audio in [earlier experiments](../../outputs/OrcaLab/exchange/Report.md). The site was excluded from fitting this encoder. It cannot serve as a genuinely blind encounter test.

**Alaska** contributed 151 previously unprocessed excerpts from 31 files across 23 UTC dates. We held the recorder and site constant. For each date we fit population classifiers on other dates excluding the week on either side. Embeddings were averaged per file. The encoders remained fixed. Perch beat shape on this prespecified comparison. Population labels AT1 and GAT belong to files, and no caller identity is implied. Date separation does not establish independent encounters. Metadata was visible in advance. These 31 files are now used evaluation data. The other 111 files remain unused by the model.

**Probes** classified the three training sites from shape at 52.6% balanced accuracy versus 73.6% from Perch, leaving a date out for the probe. The encoder itself saw the development dates. Chance is 33.3%. Site can reflect call composition as well as environment. Within-type duration recovery at Lime Kiln was weaker for shape on S01 (Spearman 0.206 vs 0.378) and stronger on S04 (0.688 vs 0.406). Different task rankings cannot identify which factor caused the reversal. No confidence claim follows from a single seed and seven call-type dates.

## Reproduction and provenance

[Study plan](https://github.com/shubhamjoshipromail-svg/orca-lab/commit/4a7d1e0) preceded [the trained weights and frozen evaluator](https://github.com/shubhamjoshipromail-svg/orca-lab/commit/2087027). We then [archived the features](https://github.com/shubhamjoshipromail-svg/orca-lab/commit/4ccda2d) before scoring. Colab and local execution reproduced the reported values from those features. This is an internal audit trail. No independent steward sealed these data.

From this directory run `python score.py` using NumPy, pandas, SciPy, scikit-learn and threadpoolctl. Run `python verify.py` for a lightweight check of the predictions and input manifests. The CSV row order matches the corresponding NPZ arrays. Lime prediction row indices include the preceding 605 training rows. Alaska predictions are ordered by sorted source filename.

To rebuild from audio, follow the [previous setup](../robust/reproduce.md) for the Pacific and research bundles and Perch ONNX file. From this directory run the following with requests and openpyxl installed.

```sh
(cd ../robust && python reserve.py ../../work/uaf-reserve)
python collect.py ../../work/locked-lk
python encode.py
python score.py
python verify.py
```

For retraining run `python model.py` before encoding in a separate checkout. This replaces the checkpoint and may vary by platform. Credit SMRU and University of Alaska Fairbanks via the [NOAA DCLDE collection](https://www.dclde.org/challenges-and-data-sets), [Palmer et al.](https://doi.org/10.1038/s41597-025-05281-5) and [project credits](../../NOTICE.md). A confirmatory study still requires new independently grouped and labeled encounters, automatic boundary controls, and a locked external scoring process.

# A repeatable change near the end of Southern Resident S01 calls

**Main finding.** In 240 of 253 S01 annotations reserved for validation, the strongest spectral ridge in the 1.8–4.1 kHz band became less prominent relative to the 0.4–1.1 kHz band from the middle to the end of the call. This comparison kept all qualifying labels regardless of model scores. It describes the common shape of a known call. The data do not establish a previously unknown category, a phoneme or meaning.

[Listen and compare](index.html) · [Date-level evidence](all_dates.csv) · [Acoustic measurements](diagnostics.csv) · [Model predictions](observations.csv) · [External annotations](external.csv)

## Site transfer

| Source | Role | S01 calls with positive shift | Median low-minus-high change | Median change in upper prominence | Dates passing all tests |
|---|---|---:|---:|---:|---:|
| VFPA Boundary Pass | Development | 192/213 | +7.44 dB | −6.51 dB | 6/6 |
| VFPA Roberts Bank | Held out | 78/81 | +9.23 dB | −8.76 dB | 5/5 |
| SIMRES East Point | External follow-up | 162/172 | +8.05 dB | −7.04 dB | 7/8 |

The strict all-dates criterion failed at East Point. Its only reversal was September 3, 2022, with one eligible S01 and −1.30 dB. All five East Point dates with ten or more calls passed. Across both validation collections, all eight dates with ten or more passed. A date passed when its median shift was positive, median upper prominence fell, and the shift remained positive when time windows moved 80 ms in either direction. Results are per-call medians unless stated otherwise. A difference between medians need not equal the median of paired differences.

**Why the distinction matters.** The change comes mostly from a weakening upper ridge. The lower ridge can also fade. The upper ridge weakened in 77 of 81 Roberts Bank and 159 of 172 East Point examples. This is a within-call temporal difference. A two-Gaussian model of the shift on the development site had worse BIC than a one-Gaussian model (1,419 vs 1,405, lower preferred). There is no justification here for naming short and long variants or vowel classes. Earlier [Orcasound catalogs](https://www.orcasound.net/learn/learn-the-favorite-calls-of-the-southern-resident-killer-whales-j-k-and-l-pods/) already show the S01 shape. Novelty of this particular quantitative test has not been established.

## What the tests actually measured

We selected high-confidence human labels from provider-specific files accompanying [Palmer et al., Scientific Data, 2025](https://www.nature.com/articles/s41597-025-05281-5). The combined detection index alone does not supply these labels. Boundary Pass was inspected while choosing the measure. The [first plan](protocol.md) was hashed before computing Roberts Bank outcomes. The [external plan](external-plan.md) was hashed before processing the East Point waveforms. Date and label counts were visible when selecting sites. No model was fitted to either test site's labels. These are local records of the choices, not a third-party preregistration.

For each 20 kHz mono recording we used a 40 ms Hann window with a 10 ms step. After light smoothing of log magnitude, prominence is the strongest frequency bin minus the band median in dB. We took the median prominence at 25–55% and 75–95% of annotated duration. Subtract the change in upper prominence from that in lower prominence. This quantity is a spectral contrast, not sound pressure level or a formant estimate. The bands were chosen using only development audio. Processing uses the recorded call boundaries and 150 ms of adjacent context. Two windows at file limits had incomplete context. We corrected their alignment with zero padding outside the recording and reran their measurements and embeddings. The correction changed one S01 sign, leaving the date-level conclusion intact.

### Controls and limitations

- At East Point the 108 comparison S04 annotations in the same source files had a median change of −0.54 dB. S01 exceeded S04 on each of the five shared dates. The comparison is descriptive. Two dates supplied only one or four S04 examples.
- Using a different measure based on mean power across each entire band produced positive median changes on all five Roberts Bank dates and six of eight East Point dates. Keeping only the first S01 per 30-second file block also retained positive medians on five and six dates respectively. This sensitivity to sampling is why a count of calls is not an independent sample size.
- All 727 extracted clips have distinct SHA-256 digests. Roberts Bank and East Point source dates were absent from our earlier training and catalog benchmark windows with known dates. The SFU reference recordings lack a complete encounter manifest. No claim is made about pretraining exposure. The two held-out collections are independent of model selection in this run. They do not establish independent animals, pods or social groups. East Point is in the Boundary Pass region. All VFPA S01 calls carried J-pod labels. A broader spatial and social test is still needed.
- A selection effect remains possible. Annotators may use the ending to recognize S01. The decisive follow-up is independent classification with the last portion hidden, followed by measurement of the hidden ending. Frequency-dependent propagation, changing orientation, overlapping whales and differences in end marking can also alter prominence.

## Encoder comparisons

| Encoder | Correct, 447 calls | Macro recall | Roberts Bank S01 AUC | East Point S01 AUC |
|---|---:|---:|---:|---:|
| Perch 2 | 165 (36.9%) | 44.6% | 0.949 | 0.865 |
| ESP-AVES2 Bio B0 | 57 (12.8%) | 15.3% | 0.920 | 0.848 |
| ORCA-FEATURE (local) | 11 (2.5%) | 2.6% | 0.598 | 0.641 |

AUC is a ranking measure. A value of 0.5 is chance. These tests have different control classes. They do not measure open-ocean detection against arbitrary background sounds. Differences between encoders are descriptive, with no claim of statistical superiority.


The [multi-class benchmark](benchmark.csv) uses a gallery of 122 [SFU catalog](https://orca.research.sfu.ca/call-library/home.html) examples with nearest cosine retrieval. There were 447 high-confidence queries across 11 selected types. All S01 were included. Other types were capped at four per type and date within each provider table using a fixed seed. S01 makes up 294/447. A classifier always guessing S01 scores 65.8% overall but only 9.1% macro recall. Compare macro recall rather than interpreting the raw accuracy as population prevalence.

The [transfer test](transfer.csv) is more directly relevant to finding additional S01. A separate class-balanced logistic model was trained for each encoder using Boundary Pass alone. It ranks S01 against other labels at Roberts Bank and against S04 at East Point. The design was fixed after initial Roberts Bank work but before East Point audio analysis. The 0.5 cutoff is a diagnostic threshold, not calibrated probability. Examine the model-selected median against the full human-labeled median before using these models for discovery. A high ranking score can coexist with strong selection bias.

- [Perch 2](https://huggingface.co/sammlapp/Perch_v2_headless) used the embedding-only ONNX conversion, with the existing Perch model in ../pipeline.
- [ESP-AVES2 Bio EfficientNet-B0](https://huggingface.co/EarthSpeciesProject/esp-aves2-effnetb0-bio) used the published weights verified against SHA-256 e34db5a8951f28f4d90cb06b396f4a4e716dd79e48a54e672017d832804868d7. This implementation loads all model parameters strictly, reproduces the AVEX 128-bin min–max normalized log-mel front end and pools final feature maps. This is one member of AVES2. Its original training configuration used longer windows.
- [ORCA-FEATURE](https://github.com/ChristianBergler/ORCA-SLANG/tree/cdef653de0f9d0b044ec36bf04841abc677f6f16) is a local fit of the authors’ GPLv3 ResNet18 autoencoder modules. No original trained checkpoint was located. It uses 512 latent channels, 128×256 linear-frequency spectra and reconstruction loss for five epochs on the earlier 1,712 Orcasound windows. It uses 16 kHz preprocessing with no ORCA-CLEAN stage. The initial larger batch was stopped under memory pressure and training restarted from the same seed with batch size eight. This result does not measure the authors’ original trained system.

All three used the same 1.28 s center excerpt at 16 kHz, reflection-padded for short calls. Perch resampled the common input to 32 kHz and padded to five seconds. There was no per-model input-length search. The benchmark estimates performance in this pipeline, not each model's best attainable score.

## AWS data and source credit

We obtained six new minute-long 250 kHz WAVs from two separate [AWS Orcasound](https://registry.opendata.aws/orcasound/) Lime Kiln sessions. The September 2017 and June 2020 files are listed in [aws_sources.txt](aws_sources.txt) with S3 object keys and ETags. These dates were absent from the earlier training data. A ranking of [354 short windows](aws_review.csv) locates potential review material. These are not independently S-numbered calls. They are excluded from all tests. A top-ranked example can still be ambient sound.

New labeled recordings came from [NOAA DCLDE](https://www.dclde.org/challenges-and-data-sets), VFPA/JASCO and SIMRES via Palmer et al. (2025), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [source manifest](manifest.csv) and [external manifest](external.csv) include source URLs and times. Audio was excerpted and resampled. Playback copies were peak-normalized. Site codes BP, RB and EP indicate Boundary Pass, Roberts Bank and East Point. Public annotation tables are [Boundary Pass](https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2027/dclde_2027_killer_whales/vfpa/annotations/annot_BP_man_det.csv) and [Roberts Bank](https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2027/dclde_2027_killer_whales/vfpa/annotations/annot_RB_man_det.csv). East Point uses SIMRES Raven selections.

## Comparison with sperm whale research

The [April 2026 paper](https://pubmed.ncbi.nlm.nih.gov/41980735/) related two spectral categories to timing-defined coda types, duration, variation by whale and neighboring codas. That is a substantially stronger set of tests than showing a common ending. The [December 13 dwarf sperm whale paper](https://www.nature.com/articles/s41598-026-84413-2), accepted December 11, concerns a different species and temporal coordination. It did not demonstrate stable matched coda-like categories. No result here supports a translation or a grammatical claim.

## Reproduction

Use a copy of the OrcaLab directory, including its pipeline folder. In discovery, install the packages in code/requirements.txt into a separate Python environment. The run used Python 3.13 on Apple Silicon. The environment used here also has local packages in ../../../work/deps. From discovery, run `bash code/reproduce.sh` to recompute the acoustic tests from the supplied WAVs, score saved embeddings, fit the binary models and regenerate the explorer data. The included checksums document the analysis plans, source tables and individual clips. The shell script reads existing inputs and overwrites derived tables in that copy.

Use `bash code/reproduce.sh --encode` to also re-encode the 447 benchmark queries and 122 references from input.npz. The script fetches and checks the AVES2 weights if absent. The field batch in additional.npy contains the 280 external clips followed by 354 AWS windows. code/extra.py can regenerate its corresponding extra_MODEL.npy if that array is absent. The separate prefix analysis caches prefix.npy. To refit the ORCA-FEATURE model on a Mac with Metal, run `PYTORCH_ENABLE_MPS_FALLBACK=1 python3 code/orcafeat.py` in a fresh copy containing ../audio. GPU training may vary. Its source modules are in code/models along with the upstream license. The final trained weights are in orca.pt.

Source restoration is optional. The public provider URLs and offsets are preserved in manifest.csv and external.csv. The VFPA range reader is code/acquire.py. code/boundaries.py records the two edge corrections from the original acquisition. Apply the correction before preparing inputs from fresh downloads. The supplied corrected files already have this fix. The SIMRES raw FLAC cache and Raven annotation files remain in the workspace under work/flac and work/sim. The research explorer uses local derived WAVs. The original six AWS files are in aws. They can be downloaded with code/aws.py. The presence of S01 in them has not been confirmed.

## Can the classifier hear the ending?

As a post hoc check, we fitted the same Perch classifier using only audio from the first quarter of the annotated interval, ending 25 ms before the first measurement window. No model input included the ending. The prefix ranked S01 above other labels with AUC 0.906 at Roberts Bank and 0.830 at East Point. Including all errors, the median shift among calls it selected was +8.72 dB and +14.36 dB respectively. At East Point it retrieved 60 of 172 labeled S01s and no S04s. The 112 missed S01 calls had a smaller but still positive median of +5.45 dB. At Roberts Bank the prefix classifier retrieved 63 of 81 S01s with 16 false alarms among 100 other examples. The missed S01s had a median of +6.71 dB.

This reduces one concern, namely a model selecting calls by hearing the exact ending we measure. Human annotations were made with the full sound, duration affected cropping, and signal quality might influence both the prefix and ending. The test does not independently validate what an animal recognizes. See [prefix-only plan](prefix-plan.md), [predictions](prefix_calls.csv) and [summary](prefix.csv).

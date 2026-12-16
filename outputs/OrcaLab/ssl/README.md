# Orca Lab · Self-supervised encoder run 01

**Keep Perch as the reference model.** Our compact encoder learned to retrieve altered versions of a recording, but transferred poorly to other examples of the same call. A simple spectral control recovered more original recordings than either neural model. This run therefore does not justify a claim of superior noise invariance.

## Inputs and split

- Training used 1,712 centered windows from the existing NOAA/Orcasound collection plus 844 disjoint windows from the [21 September 2019 AWS Orcasound Lab recording](https://acoustic-sandbox.s3.amazonaws.com/2019-Orcasound-examples/20190921_185526-191326_OrcasoundLab-KL-Nbound.flac). The latter contains just over 18 minutes of continuous audio, including background. No S-number was used for optimization. Existing human annotations guided selection of the NOAA windows and 191 background samples.
- Testing used [12 September 2021 AWS audio](https://acoustic-sandbox.s3.amazonaws.com/2021_9_12_OS_YearsBestVocalPassby/hallo-annotation-test-SRKW/OS_9_12_2021_10_08_00_SV.wav) and [the associated marks](https://acoustic-sandbox.s3.amazonaws.com/2021_9_12_OS_YearsBestVocalPassby/hallo-annotation-test-SRKW/OS_9_12_2021_10_08_00_SV.txt). Both AWS files come from [Orcasound](https://registry.opendata.aws/orcasound/). Reference gallery is 122 [SFU catalog](https://orca.research.sfu.ca/call-library/home.html) examples. The NOAA sources and attribution are in ../Methods.md.
- The 28 supported queries cover seven types in one encounter. Uncertain, overlapping and sequence labels were excluded by a fixed text rule. We retained faint calls and clips with incidental sounds. The field annotations have not been independently verified. The screen for exact duplicates between gallery and queries passed. Maximum correlation of normalized coarse query spectra with the training pool was 0.603. These checks cannot exclude all common-source or pretraining overlap.
- The training process ran under macOS sandbox-exec with network access denied and workspace files denied except the training tensor, two model scripts and output area. Access probes checked restricted files. The scoring script, main code, protocol, AWS inputs and Perch model were hashed before fitting. The checkpoint was hashed before scoring. The evaluation script refuses to overwrite its output folder. The model was selected by a fixed 20-epoch schedule, with no validation selection. Predictions were rechecked using SciPy cosine distances.
- This is process isolation. The operator could read the public labels and modify local files. The training tensor, SFU inputs and runtime were not independently sealed. The same assistant wrote both scripts. Use a new encounter, withheld labels and an external reviewer for confirmation. Do not optimize against these 28 clips and reuse them as fresh evidence.

## Training and inference

A 121,616-parameter convolutional network trained locally on Apple Metal. Each positive pair uses two altered views of a 1.28 s spectrum, with independent unmarked power spectra, smooth equalization, time masks and frequency masks. Contrastive loss distinguishes the two views of a sample from other batch members. This can push two genuine repetitions apart. The training log records epoch, contrastive loss, within-batch view retrieval and elapsed seconds. The last two fields do not measure call-type recognition.

Both models see a mono centered 1.28 s input at 16 kHz. Short inputs are reflected and Perch then resamples and pads to five seconds. This restricts usable bandwidth to 8 kHz. Score the closest cosine gallery vector. Never include the test set in the gallery for call-type scoring. The separate identity test searches the 28 original queries themselves. Added noise is matched in RMS amplitude, nominally 0 dB. The gap condition samples unmarked sections from the same 2021 file. It is not pure noise.

| Condition | Local correct | Perch correct | Local macro recall | Perch macro recall |
|---|---:|---:|---:|---:|
| Recorded | 8/28 | 22/28 | 15.9% | 53.7% |
| Unmarked audio added | 4/28 | 11/28 | 8.2% | 30.0% |
| Pink noise added | 5/28 | 14/28 | 14.7% | 41.4% |

The most frequent type S01 accounts for 10 of 28. Perch missed every S02i, S10 and S16 query. The number of independent encounters is one. Treat scores as descriptive. Under added unmarked audio the local encoder matched 26 originals and Perch matched 19. Post hoc controls in evaluation/controls.csv include five untrained networks (16–20 originals) and log-spectrogram cosine (28 originals, 10/28 correct types with or without added unmarked sound). These controls were added after seeing the main result.

## Segments and validation

A 32 ms spectral analysis steps by 10 ms. Three strided convolution blocks produce a 128-value vector every 80 ms. Neighboring frames share context, with roughly 452 ms local receptive field plus clip normalization. Proposed boundaries are local peaks of cosine difference between frames, separated by at least 240 ms, with prominence at least 0.04 and above median plus 1.5 median absolute deviations. These heuristic cuts have no measured linguistic validity. Summaries of centered 320, 640 and 1280 ms inputs always have 128 coordinates. Only 11 of 1,712 windows retained the same top other-date match across all scales. This is a strict rank test and the training windows are reused for exploration. #174 and #654 are reciprocal at all three scales.

For later validation, group recordings by encounter and reserve entire groups. Learn boundaries, scaling and clusters inside each training fold. Align arbitrary cluster IDs by shared examples or use adjusted Rand index. Compare biological predictions against continuous acoustic models, same-duration random cuts, matched background, time shuffles and clock/site-only models. Validate next-unit predictability across new encounters with an explicit caller-attribution policy. Establish associations with independently observed behavior before proposing meaning.

## Files and replay

From this directory, use the original Python 3.13 environment with PyTorch, SciPy, NumPy, soundfile and ONNX Runtime. From this workspace set PYTHONPATH to the absolute path of ../../../work/deps for local dependencies. Run the following read-only checks first. verify.py rewrites the two summary tables and benchmark.js from the saved predictions.

```sh
shasum -a 256 -c freeze.sha256
shasum -a 256 -c checkpoint.sha256
bash code/seal.sh
python3 code/verify.py
python3 code/compare.py
```

For a fresh run use a separate copy of this workspace with an empty weights directory and no evaluation directory. Keep ../../../work/catalog at its original relative location. Run code/prepare.py first with base and then aws as its argument, run bash code/seal.sh train, hash the checkpoint, then python3 code/eval.py and python3 code/verify.py. Run code/explore.py to rebuild field vectors. Metal runs need not be bit-identical. The optional control.py needs the original catalog. field.npz contains IDs, three pooled arrays z320, z640, z1280, and native frames grouped by owners. The scores.npz file preserves predictions' source vectors and query waveforms for inspection.

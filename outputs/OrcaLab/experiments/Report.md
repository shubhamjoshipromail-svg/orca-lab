# Orca Lab | First sub-call experiment

**Result.** Signal order carries information over 320 ms. The simplest noise filter leaves substantial recording-date information. The event detector is useful for browsing and too unreliable to supply biological call duration. No result identifies the caller, linguistic category or meaning.

## Listening guide

Open index.html and choose **Explore recurring sounds**. The first example pairs Bush Point #1484 and Port Townsend #1113. Focus on the stacked rising bands. Use Next pair to browse 140 reciprocal nearest-neighbor pairs. They are sorted by the smaller of the two patches’ first-to-last spectral changes times cubed cosine similarity, so the first examples emphasize movement. For a counterexample, search ID 11. Its match with 445 has a higher cosine and a nearly horizontal line. Equipment, nearby animals and ambient tones remain plausible sources.

The blue trace shows narrowband excess above background. Green bars are independent detections. Event playback stops at the annotated window edges, while file times describe the full detection. A gold line marks the selected patch. The two patch previews span 320 ms and 0.3–8.3 kHz. Source positions are rounded to a 10 ms grid and clipped at edges for playback. These are candidates from different windows, possibly the same call type or repeated animals.

## Experiments

| Test | Original | Reduced |
|---|---:|---:|
| SFU catalog nearest correct, 121 eligible | 92 | 92 |
| SFU correct within five | 113 | 112 |
| Nearest other file shares date, 1,712 field windows | 86.2% | 87.4% |
| Nearest unmarked gap shares date, 191 files | 91.1% | 90.6% |

The [SFU catalog](https://orca.research.sfu.ca/call-library/home.html) provides the only call-type reference in this comparison. Each version searches a gallery processed the same way. Filtering lost three correct top matches and gained three. The removed component alone got 51 first matches and 82 within five. Label permutations averaged about four first matches. An equal score does not establish equivalence. A spectral mask can discard call energy and retain background.

The noise model uses a 40 ms STFT, 10 ms hop, per-bin 30th percentile power, 2.5 times that floor subtracted from power, a minimum gain of sqrt(0.015) and Gaussian smoothing. The analysis keeps levels as reconstructed. Playback normalizes each version independently. This is a basic filter, not source separation.

The background control uses the first two-second gap per file at least 300 ms from marked intervals. No expert has confirmed absence of whales. The uniform other-file baseline for these gaps was 22.9%. Dates confound recording hardware, site, sample rate, conditions and animal group. This shows recording information is accessible, not the fraction of a call prediction caused by noise.

## Temporal analysis

The embedding-only [Perch 2 ONNX model](https://huggingface.co/sammlapp/Perch_v2_headless) exposes 16 time bins by 4 frequency bins by 1,536 channels per five seconds. We checked the spatial mean against the pooled output during inference. Average across frequency, drop centers outside unpadded audio and store 10,929 filtered frames in frames.npz with window ID and nominal relative time. Adjacent frames share a receptive field. The highlighted frame differences are one minus cosine. A frame's playback isolates its approximate time span, while its embedding includes wider context.

The **independent detector** uses full files downmixed at 20 kHz, a 40 ms Hann analysis window and 10 ms steps. Remove each frequency's median log level and each frame's broadband median after smoothing. Threshold the smoothed peak at 10 dB, join gaps shorter than 100 ms and require 120 ms of activity. Greedily match each prediction and reference at most once, best intersection over union first, with a threshold of 0.5. Of 3,172 events, 240 matched the 1,712 weak labels. About 74% of detected time was marked and 36% of marked time was detected. Overlapping annotations, clipped windows and short fragments limit interpretation.

In the first available two-second unmarked gap per file, insert a 600 ms upward frequency sweep at the gap's RMS amplitude. With the same overlap criterion, 181 of 191 had an event match after insertion and 8 before. Synthetic sweeps are easier than real calls. The two-second test also estimates its background locally.

**Recurring patterns.** Pick one strongest uninterrupted 320 ms span per eligible marked window. Represent four ordered 80 ms slices with normalized 80-band spectral excess vectors. This spectral search is separate from the neural frames. There were 1,134 eligible windows and 578 without a qualifying patch. Search across dates only.

For 386 queries on the last two annotated dates, search the 748 patches from the first three. Median best cosine was 0.738. Under 199 random reorderings of query slices, the median was 0.698 and the central 95% of shuffled medians ran from 0.691 to 0.705. Reversing all queries gave 0.691. This is a descriptive control. Shuffling also breaks ordinary signal smoothness. These observations do not establish discrete units, syntax, or significance across independent encounters.

## Research integrity

[MLE-bench](https://github.com/openai/mle-bench) documents how public source material can reveal held-out labels. [PaperBench](https://github.com/openai/frontier-evals/tree/main/project/paperbench) separates execution and grading. [ScienceAgentBench](https://github.com/OSU-NLP-Group/ScienceAgentBench) provides executable evaluations for data-driven tasks. We adapted the following practices.

- Preserve the [comparison plan](protocol.md), original data checksums, per-query scores, feature arrays, control outputs and code. The plan was written during this run before scoring. It is not an external preregistration.
- Keep embeddings independent of call labels. Exclude same-file field retrieval and same-date patch matches. Report denominators, excluded windows and weak results. Recompute scores from arrays using a separate script.
- The same assistant wrote and could edit both analysis and checks. No externally sealed test or independent expert review occurred. All five dates were seen before. Catalog provenance may overlap, and pretrained model exposure is unknown.
- For confirmation, use new [AWS Orcasound](https://registry.opendata.aws/orcasound/) encounters. Check audio fingerprints against NOAA copies and group by encounter. Have a reviewer blind to predictions label call edges, vessel-like sounds and repeated contours. Keep labels and a frozen scoring program outside the agent's writable workspace, disable network access during evaluation, and run a single scored submission. Publish failed runs and compare to unmarked gaps, stationary tones, and matched duration controls.

## Reproduction

From the OrcaLab directory with the dependencies in pipeline/requirements.txt installed, run `python3 pipeline/check.py` to check saved scores. Run `bash pipeline/experiment.sh` to rebuild field results using saved catalog embeddings. The field encoder resumes from experiments/cache. Use an empty cache in a copy for a clean run. To re-encode the original SFU exemplars on this machine pass `../../work/catalog` as the first argument. The original field data are [Orcasound via NOAA DCLDE](https://www.dclde.org/challenges-and-data-sets), [Palmer et al.](https://www.nature.com/articles/s41597-025-05281-5), CC BY 4.0. No AWS recordings were added in this experiment.

# Orca Lab field notes

Open index.html in a desktop browser. Keep the folder intact. Everything needed for listening and analysis is local. Browser review storage may be temporary for file URLs, so export your reviews.

## What was sampled

The [Palmer et al. dataset](https://www.nature.com/articles/s41597-025-05281-5) includes expert-reviewed candidate periods and community annotation. We selected Provider OrcaSound, Ecotype SRKW and AnnotationLevel Call from [the published annotation table](https://github.com/JPalmerK/DCLDE_Dataset). The 1,730 rows all have KW_certain equal to 1. This is confidence in killer whale presence. There is no S-number, individual, behavioral context or independent boundary audit. We grouped 18 repeated file/start/end rows with their first occurrence, preserving the original mapping in annotations.csv. IDs refer to this filtered list.

Source WAVs from [NOAA via DCLDE](https://www.dclde.org/challenges-and-data-sets) are unchanged. See sources.csv for direct links, sizes and MD5 checksums. Credit Orcasound and Palmer et al. (2025), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Derived clips were cropped, downmixed, resampled and volume-normalized for playback. Dates come from the annotation UTC field. Filenames and UTC dates sometimes disagree, especially at Bush Point. Verify clocks and overlapping files before reconstructing sequences. Do not treat dates as independent animals.

## Measurements

- Round both time bounds to the nearest native sample. Average channels. Stop at the last available sample if the annotation extends beyond the recording. Keep the actual length. The measured length is the annotation window, not a biological call duration.
- Flag intersecting annotations within a file, possible clipping after downmix, silence, truncation, or lower mean square energy inside than in the immediately adjacent audio (up to one second on each side). Other calls can contaminate that comparison. These heuristics have no measured precision or recall. No flag automatically removes a window.
- Spectrogram model uses 20 kHz mono, a 40 ms Hann window, 5 ms hop, 300 to 8,275 Hz bin centers and 80 bands. Divide each band's power by its 20th percentile plus a numerical floor, take log1p, subtract two and floor at zero. Average in 24 successive time bins. This can suppress sustained signals. The display uses full spectral power over a 60 dB range. The optional detail view subtracts a frequency-specific median from smoothed log power. It can introduce visual artifacts.
- [Perch 2](https://research.google/pubs/perch-20-the-bittern-lesson-for-bioacoustics/) uses [Sam Lapp's embedding-only ONNX conversion](https://huggingface.co/sammlapp/Perch_v2_headless). Resample to 32 kHz, symmetrically zero-pad to a multiple of five seconds, average embeddings for windows longer than five seconds. Input level is preserved. Upsampling cannot recover missing frequencies. Padding can encode duration. There is no fine-tuning.
- Cosine search excludes identical preview hashes. Two independent t-SNE projections use normalized vectors reduced to 60 PCA dimensions, perplexity 30, seed 7. Rankings use original vectors. Positions cannot be compared across maps. Use the date and recording filters to investigate recording bias. Pairs.csv includes shared top-12 matches across dates with neither review flags nor common 1.50 or 2.45 second windows. Each direction is a separate query.
- The catalog comparison uses 122 [SFU exemplars](https://orca.research.sfu.ca/call-library/home.html), each queried against all others. One singleton is excluded from scoring. The sample may share conditions, recordings or animals. Catalog performance does not measure field accuracy.

## Reproduce the field analysis

Use Python 3.13 in a separate environment. From this folder run the following commands. They rebuild derived files in place. Remove the pipeline/arrays cache before rerunning with changed settings. The bundled model has SHA-256 26ec3494adc6aa693824f5cd08535f038d2cd390921da2515988d9794517ed4d.

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r pipeline/requirements.txt
bash pipeline/run.sh
```

features.npz contains ids, perch and acoustic arrays. Join on id, never by annotation row position. The review interface stores user decisions separately and does not retrain either model.

## Review and comparison

Next audit clip walks through a shuffled sample of 100 windows, ten flagged and ten unflagged from each DCLDE date. The reviewer can use audit_sample.csv to record onset and offset in file seconds. Review without seeing flags for an independent test. Use the stratum sizes in measurements.csv to weight results before estimating overall error. The audit has not yet been labeled.

For 554 of 1,712 queries, the two models share at least one of their 12 nearest different-date neighbors. Mean shared neighbors per query is 0.481. As a descriptive control, reassign Perch result lists among queries of the same date, duration rounded to tenths of a second and flag status. Across 200 shuffles the mean was 0.202. Similar recordings, repeated animals and background noise can all drive agreement. This is not a test of phonology.

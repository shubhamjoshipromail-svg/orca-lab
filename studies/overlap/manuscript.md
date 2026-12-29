# Waveform reuse changes model rankings in acoustic retrieval

*Model rankings across overlapping and disjoint excerpts of killer whale recordings*

## Abstract

Recognizing an excerpt through interference and linking two portions of one vocal event are different retrieval problems. We asked how much the choice between them affects model comparisons. A pilot on 11 Alaskan recording dates motivated a prospective analysis of 164 marked intervals from 45 additional recordings across 37 dates and four sites. We held the candidate events, added backgrounds and scoring rule fixed while changing the source samples shared by query and candidate. A contrastive encoder trained with paired ocean backgrounds outperformed a mean log spectrum on identical excerpts (89.1% versus 80.1%). The ordering reversed for non-overlapping parts of a mark (29.8% versus 43.5%, chance 31.4%). The difference between the models' declines in chance-adjusted accuracy averaged 0.330 (95% date bootstrap interval 0.206 to 0.450). A single site contributed heavily. In a separate background manipulation, the spectrum baseline often followed an exact background match to the wrong event. We recommend reporting repeated-excerpt retrieval, disjoint retrieval and background conflicts separately when evaluating short-window bioacoustic encoders.

## 1   Why the choice of positive pair matters

A monitoring system might need to locate a noisy copy of a known recording. A researcher studying vocal organization might instead ask whether the beginning of a sound resembles its end more than the ends of nearby sounds. The first problem rewards precise local detail. The second can penalize that same sensitivity if the sound changes over time.

Audio fingerprinting explicitly trains encoders to identify a particular segment after degradation [1]. Contrastive audio learning also uses different segments from one recording as positive pairs [2]. Bioacoustic studies have tested sensitivity to recording backgrounds [3] and retrieval under distribution shifts [4]. Our experiment brings these questions together in a within-recording comparison. We ask whether the difference between two fixed representations depends on how the positive pair is defined.

The endpoint is correspondence to an annotation. A marked interval may contain more than one source. The experiment cannot identify a caller, establish a call category or decode communicative intent.

---
## 2   Recordings and study design

### 2.1   Hypothesis formation and new recordings

We used public recordings and selection tables distributed for the DCLDE killer whale challenge [5,6]. In a pilot with 56 marks from 16 UAF Field files on 11 dates, a paired convolutional neural network (CNN) retrieved 92.3% of noisy copies and 41.9% of disjoint parts. A simple spectrum retrieved 74.5% and 52.2%, respectively. This observation motivated the primary comparison. We kept those pilot data separate throughout.

We committed a protocol before extracting new evaluation features [10]. File metadata, dates, population codes, durations and eligibility counts were visible. Our archive had retained up to six marks per source file in table order, each 0.4 to 4 seconds long and separated from the previous retained mark by more than one second. Excluding Field and the previously evaluated recorder 671879205 left 318 marks in 60 files. Requiring 1.2 seconds left 170 marks in 51 files. Six files with one qualifying mark could provide no distractor.

|Site code|Files|Marks|Dates|Population codes|
|---|---|---|---|---|
|HE|14|53|11|GAT|
|KB|21|75|18|GAT, OKW|
|MS|7|26|5|GAT, OKW|
|RB|3|10|3|AT1|
|Total|45|164|37|Three codes|

*Table 1. Eligible UAF and NGOS recordings, June 2019 to April 2023. The median retained duration was 1.53 seconds. Twelve files contributed two alternatives and six files contributed six. Each date belonged to one site.*

The archive labels 149 marks GAT, ten AT1 and five OKW. We used no population labels for retrieval. Two dates coincided with an earlier population analysis on a different recorder. We report an exclusion analysis. UTC dates are sampling units of convenience. Animals may recur across them.

### 2.2   Query and candidate construction

For each mark we cut the first and last 600 ms independently from 24 kHz mono PCM before resampling to 16 kHz. This prevents resampling filters from carrying waveform samples across the cut. We subtracted each crop's mean and divided by its root mean square (RMS). Each query competed only with candidates in the same file. One candidate came from each retained mark, including the query's own mark. All candidates changed together between conditions.

---
## 3   Interventions, representations and analysis

### 3.1   What stayed fixed

We added one Boundary Pass clip to every first-crop query in a file and one Lime Kiln clip to every candidate. We cycled through seven and eleven previously used pre-call clips, respectively, in sorted file order. Each 600 ms donor was outside known call annotations. Quiet calls can remain. Both components had equal RMS before waveform addition. We normalized the mixture to RMS 0.03. The nominal 0 dB ratio compares field excerpt to added sound. It does not measure the whale's level relative to all noise.

The identical condition reused the first crop. The disjoint condition used the last crop. Secondary candidates began 150, 300, 450 and 600 ms after the start. These offsets change both elapsed time and sample overlap. We also repeated the identical condition using the last crop for both sides.

### 3.2   Frozen representations

Both CNNs used the same 16,467 detection-centered DFO windows from 948 files across 189 dates in 2011–2014. Human detections guided selection. Training used no call-type labels. The input had 48 frames by 48 frequency bands from 250 to 6250 Hz, with 512-sample Hann windows and a 192-sample step. We clipped log power to 80 dB below each example's peak and quantized to three steps per dB. The spectrum baseline averaged this nonnegative array over time. The CNNs subtracted each band's temporal mean, then used three convolutional stages and pooled to 288 features. This preprocessing can remove persistent cues.

Training used two transformed views per draw, a 96-dimensional projection head, temperature 0.15, 256 draws per batch and 975 AdamW steps with cosine decay from 0.001. The prior CNN mixed other detections at 3–25 dB. The paired CNN mixed two different background spectra drawn from 3,014 windows in 192 other DFO files at 0–20 dB. Both used shifts, spectral coloration and time masks. These are fixed single-seed models. Several augmentation details changed together.

Perch 2 [7–9] received the same mixtures, resampled to 32 kHz and centered in five seconds of zeros. We used 1,536 frozen features. Short padded queries may disadvantage a general model. No classifier was fitted.

### 3.3   Scoring

We averaged top-one cosine matches in both directions, sharing ties fractionally. With n choices and accuracy h, adjusted accuracy was (nh − 1)/(n − 1). We averaged files within date and then dates equally. Pilot observations, repeated perturbations and individual clips never increased the primary sample size.

---
## 4   Results

We calculated each model's adjusted accuracy on identical excerpts minus its adjusted accuracy on disjoint excerpts. The planned interaction subtracts the spectrum decline from the paired CNN decline, within date. A positive value indicates greater sensitivity to switching the retrieval task. The primary two-sided exact sign test asks whether positive and negative dates were equally likely among non-ties. A separate percentile interval describes the mean across 10,000 resamples of whole dates (seed 421). Both summaries condition on the models and donor assignments.

|Representation|Same|Disjoint|Adjusted, same|Adjusted, disjoint|
|---|---|---|---|---|
|Paired CNN|89.1%|29.8%|0.840|−0.023|
|Mean spectrum|80.1%|43.5%|0.715|0.183|
|Perch 2|91.6%|34.1%|0.877|0.026|
|Prior CNN|82.5%|35.7%|0.742|0.085|

*Table 2. The first two columns give date-weighted accuracy. Chance averaged 31.4%. Adjusting for chance before aggregation accounts for varying candidate counts.*

The interaction averaged 0.330 (95% bootstrap interval 0.206 to 0.450). It was positive on 28 dates, negative on five and tied on four (exact p = 0.0000662). This tests a difference in declines. It does not establish separate significant advantages at each endpoint. The paired CNN scored below Perch on both tasks. Its pilot lead over Perch for identical excerpts failed to replicate.

![Overlap curve and date contrasts](overlap.png)

*Figure 1. A. Each step to 600 ms removes 25% of the shared samples. Last denotes the actual end of the annotation, with a variable time gap. The dotted line is mean chance. B. Circles represent dates, sorted within site for visibility. Diamonds show site means. The horizontal coordinate is the paired interaction, with zero marked by the dotted line.*

---
## 5   Sensitivity and competing cues

### 5.1   How much did site matter?

Mean interactions were 0.154 at HE, 0.505 at KB, 0.150 at MS and 0.222 at RB. Leaving out one site at a time yielded means between 0.164 and 0.404. Removing KB left 19 dates with a bootstrap interval spanning zero (−0.007 to 0.338). Grouping by 20 year-month blocks and giving each block equal weight gave 0.283 (0.117 to 0.438). Excluding both dates used previously with a different recorder gave 0.337 on 35 dates.

In an exploratory breakdown, the adjusted CNN advantage over the spectrum was 0.124 on first-crop copies (95% date bootstrap interval 0.047 to 0.204) and −0.205 on disjoint parts (−0.306 to −0.105). On last-crop copies it was −0.019 (−0.142 to 0.102). The lead on identical excerpts therefore depended on which end was repeated. These intervals are unadjusted for multiple comparisons.

Replacing the first-copy score by the average of first-copy and last-copy scores reduced the interaction to 0.258. In 16 further donor allocations, including eight with the donor sites exchanged, the interaction ranged from 0.184 to 0.353. These repetitions reuse the same field excerpts and the same small collection of donors.

### 5.2   Can a shared background select the wrong event?

We assigned distinct Boundary Pass donors within each file. We then added those same donors to the last crops either in matching order or rotated by one position. Rotation gives each query a wrong candidate with exactly its background. A separate condition used distinct Lime Kiln donors. Unlike the main comparison, we scored only the forward direction to track which candidate inherited the query background.

|Representation|Independent|Aligned|Rotated|Followed decoy|
|---|---|---|---|---|
|Paired CNN|34.5%|35.3%|30.8%|32.5%|
|Mean spectrum|39.1%|70.0%|37.1%|50.0%|
|Perch 2|31.5%|46.4%|31.3%|39.7%|
|Prior CNN|40.4%|40.1%|36.7%|28.0%|

*Table 3. First three columns give correct matches. The final column counts selection of the wrong candidate carrying the query's donor under rotation. Its chance rate is 31.4%. The independent condition also changes donor site.*

Holding the donor set fixed, rotation reduced spectrum accuracy by 32.9 percentage points. A wrong candidate inherited an exact waveform, a stronger cue than sharing a recording site. When the correct candidate also contained the identical first crop, the paired CNN retrieved it 90.4% of the time against this competing cue. The spectrum reached 70.1%, Perch 88.4% and the prior CNN 88.9%. These controlled conflicts are deliberately artificial.

---
## 6   Interpretation and limits

### 6.1   Exploratory controls after scoring

With no added audio, disjoint accuracy was 51.8% for the spectrum, 36.7% for Perch, 34.4% for the prior CNN and 33.1% for the paired CNN. The spectrum's disjoint advantage therefore persisted without the added backgrounds. The original ocean sound and recording channel remain in every crop.

A second control held the magnitude of each first crop's whole-window Fourier transform fixed while randomizing phases independently at positive frequencies except Nyquist [11]. The original first crop served as query. We added the usual backgrounds after synthesizing the candidate. Across eight phase draws, paired CNN accuracy averaged 36.8% (range 33.3–39.0%), compared with 89.1% on unmodified copies. Spectrum accuracy averaged 81.6% (80.7–83.2%), compared with 80.1%. This intervention disrupts the time course of everything in the crop, including transient noise. It also changes short-time spectra. It cannot isolate sensitivity to whale timing.

### 6.2   What a retrieval score supports

First-crop retrieval and disjoint retrieval ranked the paired CNN and spectrum in opposite orders in both cohorts. Matching a degraded copy rewards detailed information that can disappear between the beginning and end of an event. Conversely, the simple spectrum can exploit persistent frequency content, including the very background information one might hope to suppress. The conflict experiment shows that the latter route can be substantial.

The practical implication is to state what makes a positive pair correct. For recording search, an exact match can be desirable. For within-event correspondence, report the sample overlap and temporal gap. For call classification, require independently produced calls with verified labels and a split by encounter. None of these scores alone establishes the other two capabilities.

The study examines four frozen representations under one similarity rule. Time centering, padding, frequency resolution, model training and normalization all differ. We cannot attribute the interaction to a particular architecture. Longer marks were selected, some files offered only two choices, and repeated whales, sites and background donors limit population inference. We cannot rule out exposure during third-party pretraining. The largest site contributed nearly half of all dates. Independent replication should vary the recorder, donor library and crop duration while keeping the planned contrast fixed.

### 6.3   Conclusion

On this archive, choosing a representation by its ability to retrieve noisy copies would favor a different model than choosing by correspondence between non-overlapping parts. A three-part report covering repeated excerpts, disjoint parts and competing backgrounds makes that trade-off visible.

---
## Research record

The [protocol](https://github.com/shubhamjoshipromail-svg/orca-lab/blob/110867b/studies/overlap/protocol.md) and [analysis code](https://github.com/shubhamjoshipromail-svg/orca-lab/blob/9e6f6f0/studies/overlap/analyze.py) precede the new scores in the repository. This was an internal prospective test without independent blinding or an external registration. The pilot informed the model pair and direction. The [analysis archive](https://github.com/shubhamjoshipromail-svg/orca-lab/tree/2a9f59d/studies/overlap) contains file and date results, model inputs, feature hashes, controls and an independent calculation of the primary score using Euclidean distance on normalized vectors. The original source audio and Perch weights remain with their providers.

We credit UAF and North Gulf Oceanic Society, Fisheries and Oceans Canada, VFPA and collaborators, SMRU, the DCLDE organizers and NOAA. We analyzed archived data with no new animal interaction. OpenAI Codex assisted with study design, programming, analysis and manuscript preparation. Claude assisted with earlier pilot design. This working draft awaits human verification, author contributions, funding and competing-interest declarations before submission.

## References

[1] Chang S et al. (2021). [Neural audio fingerprint for high-specific audio retrieval based on contrastive learning](https://arxiv.org/abs/2010.11910). ICASSP.

[2] Saeed A, Grangier D, Zeghidour N (2021). [Contrastive learning of general-purpose audio representations](https://arxiv.org/abs/2010.10915). ICASSP.

[3] Stowell D et al. (2019). [Automatic acoustic identification of individuals in multiple species](https://doi.org/10.1098/rsif.2018.0940). Journal of the Royal Society Interface 16, 20180940.

[4] Hamer J et al. [BIRB, a generalization benchmark for information retrieval in bioacoustics](https://arxiv.org/abs/2312.07439). arXiv 2312.07439.

[5] DCLDE. [Killer whale challenge and training data](https://www.dclde.org/challenges-and-data-sets). NOAA passive bioacoustic archive, 2027 workshop collection. UAF selection tables and DFO_CRP detections.

[6] Palmer KJ et al. (2025). [A public dataset of annotated Orcinus orca acoustic signals for detection and ecotype classification](https://doi.org/10.1038/s41597-025-05281-5). Scientific Data.

[7] van Merriënboer B et al. (2025). [Perch 2.0, the Bittern lesson for bioacoustics](https://arxiv.org/abs/2508.04665). arXiv 2508.04665.

[8] Burns A et al. (2025). [Perch 2.0 transfers 'whale' to underwater tasks](https://arxiv.org/abs/2512.03219). arXiv 2512.03219.

[9] Lapp S, Chuby J, Weldy M. [Perch v2 headless ONNX model](https://huggingface.co/sammlapp/Perch_v2_headless). Hugging Face model card.

[10] Orca Lab. [Paired overlap analysis plan](https://github.com/shubhamjoshipromail-svg/orca-lab/commit/110867b). Version 110867b.

[11] Theiler J et al. (1992). [Testing for nonlinearity in time series, the method of surrogate data](https://www.sciencedirect.com/science/article/pii/016727899290102S). Physica D 58, 77–94.

# Is this a new problem?

## Verdict

The broad shortcut claim is well established. Duration can carry real biological information and is sometimes used by human annotators. Recording conditions can carry nuisance information. A model can exploit either. Our previous 95.9% duration result measured constrained pairing of two categories with human boundaries. It gives no estimate of how often a general-purpose encoder cheats. We have no basis to claim existing papers report inflated results.

| Prior work | What it already addresses | Implication for this project |
|---|---|---|
| [Type C killer whale call catalogue](https://repository.library.noaa.gov/view/noaa/55028/noaa_55028_DS3.pdf) | Duration is among features used to describe and distinguish calls in that population. | Treat length as a potentially useful predictor. This does not establish how Southern Resident annotators made each decision. |
| [Killer whale classification with dynamic time warping, 2006](https://pubmed.ncbi.nlm.nih.gov/16583929/) | Compares calls after allowing temporal alignment. | A time-normalized representation alone has little novelty. Include a contour alignment baseline before submission. |
| [Stowell and colleagues, 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6505557/) | Background-only tests, added backgrounds from different individuals and balanced augmentation in birds. | Controlled swaps and background controls are established. Independent noise addition leaves the original background in place. |
| [ORCA-SLANG, 2021](https://www.isca-archive.org/interspeech_2021/bergler21_interspeech.pdf) | Signal enhancement and representation learning in a killer whale analysis pipeline. | Denoising plus an encoder is insufficient as a novelty claim. |
| [BIRB](https://arxiv.org/abs/2312.07439) and [Perch 2](https://arxiv.org/abs/2508.04665) | Retrieval under distribution shift and transfer to diverse acoustic tasks. | Compare matched classifiers as well as raw embedding geometry. |
| [Shi and colleagues, 2024](https://arxiv.org/abs/2412.20146) | Disentangled embeddings for bird songs. | Test what can be recovered from the representation. |
| [IJCAI 2026 killer whale classification](https://ijcai.org/proceedings/2026/0982.pdf) | Separates recording tapes across splits and examines time resolution for similar call types. | A file split is familiar practice. One encounter can span multiple tapes. |
| [Palmer and colleagues, model repository](https://github.com/JPalmerK/KillerWhaleAcousticClassification) | Call-type balancing for population classification. | An ecotype label cannot substitute for a call type. |

This is a targeted literature check. It cannot establish priority for a benchmark or algorithm.

## What could still make a useful paper?

A test of when an encoder adds predictive value beyond the timing available to a real detector. Compare identical calls under independently drawn recordings of vessel and ocean backgrounds, with matched and mismatched recording context, and both human and automatic boundaries. Include multiple call pairs with overlapping durations. If gains vanish under automatic boundaries, the result matters to deployment. A systematic cross-population benchmark with unbiased encounter-level sampling would be stronger than a claim about one network architecture.

Before opening a confirmatory set, a separate steward should group synchronized hydrophones, adjacent recordings and repeat exports by documented encounter. Reserve whole groups prospectively. Adjudicate disagreements between annotators without model scores. Freeze preprocessing, seed aggregation and one primary endpoint. Estimate the required number of independent encounters from the variance of paired encounter losses in development. Report the coverage of all matching filters. Do not select the test split by model performance or train on unlabeled holdout audio. Pretraining exposure remains a separate uncertainty.

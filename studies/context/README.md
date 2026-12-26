# When a shorter call wins

### Recording context and duration in cross-site retrieval of Southern Resident killer whale calls

**Research note · retrospective analysis · unreviewed**

A good call representation should help a listener find the same call type in a different recording. We tested a harder choice. What happens when the wrong call comes from the very same recording as the query? For two familiar call types, Perch 2 chose the correct cross-site match only **37.0%** of the time. With both alternatives from the other recording, it chose correctly **66.7%** of the time. A baseline using only the length of the human annotation scored **77.2%** and **80.2%** respectively. This makes duration a necessary comparison for this dataset before attributing retrieval success to finer acoustic structure.

![Cross-site retrieval and assignment scores by task and representation](figure.svg)

## Study design

We used existing high-confidence labels from the [Southern Resident data collection](https://www.nature.com/articles/s41597-025-05281-5) and the project’s [earlier benchmark](../../outputs/OrcaLab/discovery/Report.md). [BIRB](https://arxiv.org/abs/2312.07439) studies retrieval under recording distribution shifts. [Perch 2](https://arxiv.org/abs/2508.04665) reports transfer across taxa and tasks. Here we fix the target call and change where the competing call comes from. The task is within a species and uses human-defined call categories.

S01 and S04 were shared with the earlier East Point follow-up. We retained the most widely separated nonoverlapping example of each type together in each eligible recording. The [20 recordings](pairs.csv) span Boundary Pass (5), East Point (13) and Roberts Bank (2) across 12 dates. The median selected S01 lasted 1.225 s versus 0.722 s for S04. We used 101 cross-site file pairs and separately scored 65 same-site, different-date pairs. File pairs repeatedly use the same 40 calls.

Imagine an S01 query from recording A and a correct S01 candidate from recording B.

* **Conflicting context** gives the query an S04 distractor from A.
* **Common gallery** moves that distractor to B. Both tasks rotate through all four queries.
* **Joint assignment** matches both calls in A to both in B, maximizing summed similarity. This supplies the extra information that each recording contains one of each type. For unit embeddings the correct assignment wins when the two S01-minus-S04 vectors have a positive dot product. Shared additive offsets in normalized vector space cancel.

We used cosine similarity on the earlier 1.28 s centered or reflection-padded inputs encoded with Perch 2, ESP-AVES2 Bio B0 and a local ORCA-FEATURE autoencoder fit. The baseline uses negative absolute log-duration difference. Ties earn half credit. We averaged first within date pairs, then within site pairs, then equally across site pairs. The [plan](protocol.md) was committed before scoring. Data and prior results were familiar. Neither the code nor an independent test set was sealed.

## What survived the controls?

Cross-site Perch assignment scored **73.2%**, ranging from 66.7% to 79.7% when omitting one date at a time. Site pairs varied from 61.9% for East Point with Roberts Bank to 90.0% for Boundary Pass with Roberts Bank. Within sites on different dates, conflicting-context success rose to 58.7%. Recording environment, population composition, signal quality and call variability can all contribute. The experiment does not isolate background noise.

For the planned Perch assignment test we reversed the two labels across all files for each date as a block. Eight of 4,096 orientations equaled or exceeded the observed score (one-sided p = 0.00195, [full distribution](null.csv)). Global reversal duplicates each score. This tests consistency under independent random date orientations. Nearby dates can share animals and recording conditions. The test cannot rule out duration, establish independence of encounters or support a claim that Perch beats duration.

Duration scored **95.9%** on joint assignment. Among the 101 cross-site matches it won 90, tied 11 and lost zero. The planned duration-error subset was therefore empty. Joint assignment can often be solved simply by matching shorter to shorter. Annotation boundaries also encode human judgment that an automatic detector may lack.

## Exploratory extension

We specified [two further checks](extension.md) after the first analysis. Keeping exactly the central 400 ms with identical zero padding for Perch yielded **65.6%** assignment across sites and **43.0%** within sites. This removes variable input length and reflection cues but also discards potentially diagnostic contours. Natural timing cues can remain.

In the [transition archive](../../outputs/OrcaLab/cadence/timing.csv), 134 selected calls from 41 files on 20 dates contributed 144 cross-site comparisons across 26 other type pairs, including Lime Kiln. We averaged type pairs equally after the same site and date weighting. Some recordings overlap the original study. The archive requires a following annotation, which can favor active bouts.

| Input | All comparisons | When duration lost |
|---|---:|---:|
| Perch on central 400 ms | 65.7% | 46.7% |
| Perch on preceding 400 ms | 52.5% | 58.3% |
| Annotated duration | 53.8% | 0% by selection |

The last column contains 25 comparisons across 15 type pairs. Conditioning on a duration error selects unusual calls. Preceding audio can contain previous calls or onset errors. Six type pairs had only one comparison each. Removing one site at a time changed the available type pairs and moved central assignment from 59.2% to 93.8%. These small, overlapping samples cannot establish a general advantage over duration or context. See [all type pairs](by_type.csv) and [site omissions](expanded.csv).

## What would change the conclusion?

Reserve new encounters before any model inspection. Have independent annotators mark onsets and offsets with disagreements retained. Collect multiple types per encounter with overlapping durations and evaluate both human and automatic boundaries. Lock a duration-only predictor and a duration-plus-audio predictor on development encounters. Compare their paired losses on the same untouched encounters, with uncertainty over encounters. Test context directly by mixing identical call signals into independently sampled backgrounds at controlled levels. Caller identification and response prediction require separate caller evidence.

## Reproduce

From the repository root, run the lightweight replay with NumPy and pandas. It checks the selected IDs, scoring logic, date randomization and summaries from the committed trial tables.

```sh
(cd studies/context && python check.py)
```

For a fresh computation use Python 3.11 with the [discovery requirements](../../outputs/OrcaLab/discovery/code/requirements.txt). The first score only needs the research bundle and NumPy and pandas. The extension also needs Pacific audio and the [Perch conversion](https://huggingface.co/sammlapp/Perch_v2_headless). The optional alignment audit additionally needs model weights.

```sh
python tools/fetch_assets.py research pacific models
curl -fL https://huggingface.co/sammlapp/Perch_v2_headless/resolve/3308e8ec42665b725fa4d72de92d64954fa6c0cf/perch_v2_embedding_only.onnx -o outputs/OrcaLab/pipeline/perch.onnx
echo '26ec3494adc6aa693824f5cd08535f038d2cd390921da2515988d9794517ed4d  outputs/OrcaLab/pipeline/perch.onnx' | shasum -a 256 -c -
(cd outputs/OrcaLab/discovery && python code/fetch_aves.py)
cd studies/context
python score.py
python extend.py
python alignment.py
python check.py
python figure.py
```

We regenerated all 40 selected clips through each of the three original pipelines from named WAV files. Each of the 120 outputs matched its expected cached vector most closely with cosine similarity above 0.9999. This checks ordering, not label correctness. [Primary scores](summary.csv) · [Original trials](trials.csv) · [Fixed excerpts](fixed.csv) · [Additional trials](expanded_trials.csv)

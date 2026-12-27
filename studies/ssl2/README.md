# Does hiding the recording site make an orca encoder more robust?

Perch revealed more about recording location than our self-supervised encoder did. Yet it kept the correct call label more often when we changed the added background. **Selecting the model with the weaker site probe would have picked the less robust model in this comparison.** The [literature review](prior.md) documents precedents for this distinction. Our contribution is a matched comparison on orca recordings. Priority remains uncertain.

![Comparison across six encoders](matched.svg)

## Seven-way call retrieval

For each of 240 field clips from 17 dates we supplied one labeled example per type from the opposite site. We reused 100 reference panels across models and conditions. Random choice gives 14.3%. We averaged within dates, then across dates within each site and type, giving all 14 site and type combinations equal weight.

| Model | Original correct | Changed label between mixtures ↓ | Correct in both mixtures | Original site decoded | Added site decoded |
|---|---:|---:|---:|---:|---:|
| Perch | 35.0% | 36.9% | 18.6% | 85.3% | 52.1% |
| AVES2 | 30.3% | 51.8% | 12.2% | 72.6% | 60.3% |
| SSL, 948 files | 27.7% | 48.9% | 11.7% | 53.3% | 53.8% |
| SSL, 191 files | 27.7% | 48.5% | 11.3% | 52.6% | 51.7% |
| Supervised shape | 21.7% | 48.9% | 8.7% | 66.6% | 37.7% |
| [Dynamic time warping](../swaps/summary.csv) | 18.8% | 71.3% | 6.3% | — | — |
| Random initialization | 14.4% | 68.7% | 4.5% | 47.4% | 45.1% |

We kept each original field recording intact and added equal-RMS audio from either BP or LK. A flip means the two mixtures produced different labels. Stable errors count against joint correctness. On the 15.4% of weighted trials where both Perch and the larger SSL model were initially right, Perch kept the right answer in both mixtures 42.2% of the time and SSL did so 31.7% of the time. This subset favors easier trials.

The last two columns use separate 16-component linear probes with 50% chance. Original location (EP or RB) may encode animals, equipment or behavior. The added location is a different target. Its probe excluded query and paired donor dates, but only 18 background clips were reused. The donor results depend on probe width. We cannot conclude that Perch ignores noise.

## What scaling changed

We trained locally on 16,467 distinct 600 ms windows (2 h 45 min) from 189 dates at two DFO stations. Human detections guided sampling. Call types were never training targets. The 191-file control contained 3,089 windows. With one initialization and 975 updates each, the larger run gained 13.3 percentage points over initialization and lost 0.02 points relative to the smaller run. More unique audio at fixed compute gave no clear gain here. Training longer or varying the seed could change that conclusion.

On the 115 queries from types with at least two dates at each site, SSL scored 27.7% and Perch 27.3%, still choosing among seven labels. Perch still changed labels less often (36.3% vs 47.3%). Sparse dates matter. These previously analyzed clips cannot establish performance on blind encounters. We excluded the seven days on either side of every evaluation and donor date from SSL training and checked exact duplicates. Individual identity and external model pretraining overlap remain unknown.

## Audit and replay

[Protocol](plan.md) · [Reproduction instructions](reproduce.md) · [Full results](results.csv) · [Transfer directions](direction.csv) · [Per-query scores](observations.csv) · [Shared initial successes](retention.csv) · [Date sensitivity](date_sensitivity.csv)

Colab regenerated the SSL embeddings from saved weights and reproduced all six main rows to four decimal places using frozen comparison embeddings. This checks computation on the same data. An independent test requires new encounters. A next experiment could train on paired real backgrounds while holding foreground, training budget and evaluation rules fixed.

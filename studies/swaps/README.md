# How often does the predicted call change when the background changes?

**Perch gave the most stable predictions and the most correct matches across two backgrounds.** The shape branch of our factorized encoder changed predictions more frequently than Perch on all seven call types when comparing identical tonal reconstructions. Our earlier result that site was harder to predict from the shape branch did not translate into better stability here. The tasks and call categories differ.

[Listening sheet](listen.html) (download and open locally) · [Scoring plan](plan.md) · [Methods and replay](methods.md) · [Scores](summary.csv) · [Each query](per_query.csv) · [Each type](by_type.csv) · [Each site](by_site.csv)

## Seven choices, one reference each

Each query was matched to one of seven labeled reference calls from the other site. We drew 100 reference sets per direction and reused them across models and conditions. All audio systems saw the same central 600 ms. This tests retrieval with new reference calls, not accuracy of a classifier trained on these seven categories. A random guess scores 14.3%.

| Method | Original accuracy | Original plus interference | Tonal proxy alone | Proxy predictions changed | Proxy correct under both backgrounds |
|---|---:|---:|---:|---:|---:|
| Perch 2 | 35.0% | 27.1% | 29.0% | 30.1% | 23.5% |
| Shape branch | 21.7% | 16.8% | 16.5% | 48.3% | 9.4% |
| Spectrogram DTW | 18.8% | 17.8% | 22.0% | 57.2% | 11.5% |

Lower change rates and higher correctness are preferable. The paired results favor Perch in both directions. On original field excerpts with the two added backgrounds, the predictions differed 36.9% for Perch, 48.9% for shape and 71.3% for DTW. The duration-only comparison using complete human annotations scored 18.9%. Background alone scored 14.7%, 14.1% and 13.9% for Perch, shape and DTW. Near-chance background-only accuracy can coexist with substantial sensitivity to added sound.

## Breakdown by label

Each pair of columns reports original accuracy and the fraction of predictions that changed across the two backgrounds on the tonal proxy. Directions carry equal weight. These rankings by label are descriptive.

| Type | Calls | Perch accuracy | Shape accuracy | DTW accuracy | Perch changed | Shape changed | DTW changed |
|---|---:|---:|---:|---:|---:|---:|---:|
| S02iii | 19 | 38.8% | 13.2% | 23.6% | 34.5% | 53.3% | 46.9% |
| S10 | 22 | 29.5% | 25.5% | 15.3% | 39.9% | 69.8% | 66.9% |
| S16 | 67 | 34.9% | 18.6% | 15.3% | 36.2% | 49.2% | 64.4% |
| S17 | 26 | 17.5% | 20.7% | 13.2% | 29.9% | 44.9% | 62.2% |
| S19 | 62 | 43.1% | 20.7% | 33.1% | 21.7% | 38.0% | 47.1% |
| S36 | 37 | 53.2% | 23.1% | 19.4% | 25.9% | 53.0% | 55.2% |
| S42 | 7 | 28.1% | 30.1% | 11.8% | 22.7% | 29.6% | 57.8% |

## Limits

The 240 queries came from 45 files and 17 dates. Some types were observed on only one date at a site. Eighteen donor excerpts were reused. The reference draws capture variation in reference choice, not additional independent encounters. The four field sites have appeared in earlier work. No Alaska reserve audio entered this experiment.

The controlled swap holds an imperfect tonal reconstruction fixed and changes the added background. Peak selection can keep noise or discard useful information, as the difference between original and reconstructed accuracy shows. The original recording experiment keeps all original sounds. Neither experiment provides a pristine isolated whale signal. This test supports a narrow finding about sensitivity to the chosen recordings at equal RMS. It cannot establish the cause of natural classification errors.

A worthwhile follow-up would compare a broader self-supervised encoder against Perch with held-out encounters, multiple background draws per query, same-site donor controls, and a range of interference levels. Reuse the current examples for development only.

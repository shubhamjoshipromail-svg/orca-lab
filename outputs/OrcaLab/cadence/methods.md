# Call order within repeated sequences

## What we could test

This is a retrospective analysis of Pacific Southern Resident catalog annotations. No whale IDs were available. We cannot assume a series belongs to one speaker or that a gap represents silence. Earlier work used these archives for different questions. Results here are exploratory.

From [NOAA's DCLDE acoustic archive](https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?prefix=dclde%2F2027%2Fdclde_2027_killer_whales%2F&delimiter=%2F), we used SIMRES East Point audio available locally and VFPA Boundary Pass and Roberts Bank. We obtained 134 additional short excerpts to complete the runs. Lime Kiln contributed transitions to the separate pause analysis. We used S-numbered Southern Resident calls with high or medium confidence. File changes, other annotations, overlaps and gaps longer than ten seconds break a run. Calls in the shape analysis last strictly between 0.4 and 2 seconds. These filters can impose artificial run boundaries.

We recovered 307 calls in 79 runs of 3–11 repeated calls across 23 dates. The listening page normalizes levels and high-pass filters at 250 Hz for playback. Each duration is shown, but the images stretch to fit. The listening clips are derivatives of public research audio. The original time within the recording is in runs.js and triples.csv.

## Is it A–A–B or A–B–A?

A and B here describe finer acoustic variation within one catalog type. We resampled each call to 20 kHz, used 25 ms spectral windows with a 5 ms hop, and measured energy from 400 Hz through roughly 7.6 kHz relative to a local frequency average. We smoothed positive contrasts above 4 dB, interpolated to 24 time points and removed each frequency's time mean. The cosine of these flattened motion patterns measures similarity. This is sensitive to timing differences and annotation boundaries.

For each triple, average the first–second and second–third similarities and subtract the first–third similarity. Positive favors nearby matching, negative favors alternation. Average within date, then equally across dates. A two-sided reference test shuffled the complete order inside each run 9,999 times so overlapping triples stayed dependent.

| Test | Dates | Triples | Mean contrast | Permutation p |
|---|---:|---:|---:|---:|
| Spectral motion | 23 | 149 | −0.0033 | .8841 |
| Static spectrum | 23 | 149 | .00335 | .3784 |
| Negative absolute log-duration difference | 23 | 149 | −.02637 | .2316 |
| S01 motion | 11 | 52 | .00032 | .9874 |
| High-confidence runs | 19 | 96 | .01019 | .6377 |
| Disjoint triples | 23 | 90 | .00669 | .7632 |

An order effect could occur in a particular context or at a different time scale. These measurements do not show a general one. The null assumes within-run exchangeability and does not represent every possible process.

## Can shape mark a boundary?

As a positive control, a nearest-centroid classifier using the same motion features separated S01 and S04. Training on the other two sites produced balanced accuracy of 80.7% at Boundary Pass, 90.4% at East Point and 72.9% at Roberts Bank. The ability to distinguish whole call types does not guarantee sensitivity to smaller differences.

A paired logistic classifier predicted which of a run's endpoints came first. It used normalized motion differences, both pair orders during training and no intercept, with one entire site held out each time. It correctly ordered 16/33, 13/22 and 11/24 pairs respectively. Accuracy was 51.1% weighting dates equally. Swapping the endpoints together within dates and refitting on 1,999 draws gave one-sided p=.471. A duration and level comparison got 29/79 correct. Three sites are too few to establish generality. An exact Gram factor sped up fitting and reproduced the original predictions to within 1e-5.

## Is a switch preceded by a longer pause?

This separate association analysis used all 897 eligible transitions with an annotated gap of 0–10 seconds in the earlier switch catalog. It uses the next onset, which is unavailable when the first call ends. Of these, 135 switches and 405 repeats occurred in 67 groups with both outcomes in the same recording file after the same current label. Compare all switch and repeat gap combinations inside a group, with half credit for ties, and give groups equal weight within dates and dates equal weight overall. The mean probability of a longer gap before a switch was 60.4% across 20 dates. A two-sided date sign-flip test with 50,000 draws gave p=.130. The estimates were 53.7% at Boundary Pass, 76.7% at East Point, 44.5% at Roberts Bank and 100% on one Lime Kiln day. The corresponding probabilities were 60.1% using high confidence only and 56.2% with a five-second limit. No consistent cross-site timing rule was established.

## Reproduction

Unpack code.zip in work/tracks in this project. It relies on the earlier discovery audio and observations, work/flac, work/lime and work/switches/calls.json. Run triplefetch.py, triplemeasure.py, ends.py, spacing.py and cadence.py in order. The local plans and checksums document analysis choices. The second endpoint-script checksum follows an optimization tolerance correction. No externally registered or untouched confirmatory cohort was available.

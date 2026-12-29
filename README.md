# Orca Lab

**Working paper** · [Waveform reuse changes model rankings in acoustic retrieval](studies/overlap/manuscript.pdf) · [Study, data and code](studies/overlap/)

[Counterfactual training and Alaska evaluation](studies/counter/) compares matching identical excerpts with matching distinct parts of a sound through changing backgrounds.

[Self-supervised orca benchmark](studies/ssl2/) compares 948 training files with a smaller control, Perch, AVES2 and dynamic time warping.

Can the sound of a killer whale call help predict what happens next? This open research project connects field audio, call annotations, animal-borne tags and synchronized hydrophones. It includes listening tools, model comparisons, failed tests and the code behind the figures.

[![Research checks](https://github.com/shubhamjoshipromail-svg/orca-lab/actions/workflows/checks.yml/badge.svg)](https://github.com/shubhamjoshipromail-svg/orca-lab/actions/workflows/checks.yml)

**Current result.** We can follow recurring sound sources in northern Norway. We have not identified individual orcas or established that one whale replied to another.

**[Controlled background changes across seven more call types](studies/swaps/)** Perch outperformed the shape encoder and spectrogram DTW. Compare original and reconstructed audio in the listening sheet.

**[Factorized encoder and external transfer](studies/factors/)** Our shape encoder improved Lime Kiln call-type predictions. Perch won on Alaska population transfer. The planned test failed overall.

**[How much does call shape add beyond duration?](studies/robust/)** We tested 605 annotated calls across three sites. Our encoder won on average and failed the all-sites test. The study includes all nine checkpoints, noise controls and a literature review.

**[Research note on recording context and call duration](studies/context/)** · Across three sites, annotation length alone matched S01 and S04 pairs better than three audio encoders. The study includes a fixed-length follow-up and 26 additional call-type comparisons.

## Listen to the evidence

Use Python 3.11 or newer. The static explorer needs no model server or API key.

```sh
git clone https://github.com/shubhamjoshipromail-svg/orca-lab.git
cd orca-lab
python3 tools/fetch_assets.py norway
python3 -m http.server 8000 --bind 127.0.0.1 --directory outputs/OrcaLab
```

Open [the Norway explorer](http://127.0.0.1:8000/social/). Start with January 8 at 09:50:55 UTC. Compare the original buoy, aligned estimate and residual. Then listen to December 24 at 09:59:24, 09:59:27 and 09:59:31 UTC. Those three detections formed the only repeated source below the humpback cutoff. Its species is unknown.

For the [full listening explorer](http://127.0.0.1:8000/), fetch `pacific` and `tags` in addition to `norway`. Large files live in the [v1.0.0 release](https://github.com/shubhamjoshipromail-svg/orca-lab/releases/tag/v1.0.0). See [data and reproduction](REPRODUCE.md) for individual bundles, original data and model dependencies.

![Spectrogram of the aligned January 8 estimate](docs/january-8.jpg)

*January 8, 2024 at 09:50:57 UTC. An aligned estimate from four buoys. The surrounding scene triggered a humpback flag. Derived from Rychen et al., WhaleSonic, CC BY 4.0.*

## Research map

| Question | Evidence |
| --- | --- |
| What is in the original collection? | [1,730 Orcasound annotations and 1,712 unique windows](outputs/OrcaLab/Methods.md) |
| Can encoders separate calls from noise? | [Boundary and motif tests](outputs/OrcaLab/experiments/Report.md) and [self-supervised training](outputs/OrcaLab/ssl/README.md) |
| What repeats across sites? | [S01 spectral change and Perch, AVES2 and ORCA comparisons](outputs/OrcaLab/discovery/Report.md) |
| Does a call forecast movement? | [Tag-based descent test](outputs/OrcaLab/forecast/Report.md) and [exchange controls](outputs/OrcaLab/exchange/Report.md) |
| What does sequence order add? | [Call history](outputs/OrcaLab/chorus/Report.md), [cadence](outputs/OrcaLab/cadence/methods.md) and [shared units](outputs/OrcaLab/units/methods.md) |
| Can we distinguish sources? | [Four buoys](outputs/OrcaLab/fjord/methods.md), [seven hydrophones](outputs/OrcaLab/winter/methods.md) and [36 daily samples](outputs/OrcaLab/bearings/details36.md) |
| Who called next? | [Species screening and source tracking](outputs/OrcaLab/social/report.md), [notebook](work/social/WhaleSonic125.ipynb) and [all detections](work/social/events.csv) |

## What the latest run found

Five 25-minute excerpts from WhaleSonic 2023–24 yielded 598 localized seconds out of 7,500. Shifting the buoys in time produced zero. The detector flagged possible humpback sound in 521 of those 598 seconds. Three switches between established source tracks passed the initial spatial test. All three involved a humpback flag. The separate timing comparison found three close pairs against a shuffled mean of 2.8.

The Pacific shape classifier also responded to scrambled calls. Seven clips passed its review threshold without a humpback warning. They are listening suggestions only. In a simulation with two crossing paths and 20 m position noise, 88 of 189 established tracks mixed identities. The evidence cannot support whale-level response predictions.

In an earlier Pacific study, 240 of 253 S01 validation calls showed a relative weakening of the upper ridge near the end. The strict all-dates check failed on one date. The result concerns acoustics. Grammar and meaning remain open questions.

## Research integrity

The current archive is development data. The proposed [blind evaluation](outputs/OrcaLab/winter/blind.md) needs independently held encounters and verified caller labels. The newer 2025–26 season is excluded. Report results by encounter, preserve controls and record unsuccessful runs. Code and analysis were developed with AI assistance, including Codex and Claude. Independent review is welcome.

[Software license](LICENSE) · [Data credits and reuse](NOTICE.md)

# Waveform reuse changes model rankings in acoustic retrieval

[Seven-page paper (PDF)](manuscript.pdf) · [Editable manuscript](manuscript.md) · [Protocol](protocol.md) · [Supplementary plan](supplement.md) · [Reproduction](reproduce.md)

A paired CNN led the mean spectrum for noisy copies of the first crop and trailed it for disjoint parts of the same marked sound. Repeating the last crop instead removed the CNN's copy advantage. The spectrum often followed an exact background to a wrong candidate. These observations constrain what a retrieval score can tell us about vocal structure.

![Model accuracy by offset and date-level differences](overlap.png)

The pilot used 11 Field dates. The planned replication used a separate 37 dates, 45 recordings and 164 marks. These are recording dates, not verified encounters. Both sets are now development data. The analysis concerns fixed model checkpoints and added backgrounds. The draft has not been peer reviewed.

## Evidence

- [Cohort](marks.csv) and [source manifests](../robust/reserve.csv)
- [Model comparisons](summary.csv), [individual files](files.csv) and [adjusted daily scores](dates.csv)
- [Primary contrast by date](contrast.csv), [site sensitivity](audit.csv) and [donor repetitions](donor_draws.csv)
- Exploratory [no additional noise](natural.csv), [random phase](phase.csv) and [endpoint intervals](endpoints.csv)
- [Independent verification](verify.py) and [archive hashes](hashes.txt)

Before submission, a human author should review the source annotations and analysis, confirm the data acknowledgments, and complete authorship and disclosure statements. The study is an evaluation of retrieval methods. It makes no claim about individual whale identities or meanings.

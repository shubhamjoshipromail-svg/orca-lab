# Orca Lab · evaluation audit

**Bottom line.** No project result currently establishes who spoke, what was said or whether another whale deliberately replied. Some splits protect a specific model from seeing rows during fitting. The same rows can still influence a researcher's choice of question. We therefore treat all historical studies as exploratory. The present Norway test is a local, pre-specified check on new dates with imperfect proxies. It is not externally blinded.

## Evidence reviewed

I compared the project reports and saved tables. Claude Opus 5.5 reviewed report excerpts separately, without tools. It raised risks rather than certifying the work. The script audit.py generated [checks.txt](checks.txt). The script checked recorded hashes and metadata and did not re-decode every old waveform or inspect all previous agent sessions.

| Work | Evidence and limits |
|---|---|
| Orcasound, Perch, acoustic preprocessing | Presence annotations don't identify a speaker or a complete call. Same-day nearest neighbors and gap matches make site, duration and noise credible shortcuts. Retrieval is exploratory. |
| Custom SSL, AVES and other encoder comparisons | The small SSL evaluation shares an encounter. Even the spectral control recovered all 28 clip identities. Identity recovery cannot establish semantic or caller recognition. Pretraining overlap remains unknown. |
| S01 discovery and exchange | Candidate selection used familiar sites and available counts. Threshold revisions and stricter checks belong in the research history. A frequency component may reflect recording geometry. |
| Tag forecast | The 844 saved rows separate deployment, file and exact hash across roles. Last recorded sample times precede forecast origins. Only two test deployments. The time-shift control outperformed or tied the observed gain in 960 of 999 trials. |
| Chorus and sequence learning | No shared day, file or exact hash across roles in 3,143 rows. The separate next-call forecast has 70 S04 targets among 72. Always choosing S04 gives 97.2% accuracy, so accuracy alone is misleading. |
| Switches, cadence and shared patterns | All 378 held-out motif forecast origins match earlier switch outputs and the cadence table by file and end time. The motif fit still has zero shared days and files with its test. These are repeat analyses of the same cohort. Conditioning on a labeled successor cannot predict silence. |
| Norwegian sectors, overlapping calls, 16 sensors | The stated mixed-species exclusion missed field notes for IDs 31 and 65. Reports now carry corrections. Replicate sensors share sound and animals. Synthetic separation challenges have known sources, unlike real field clips. Neither geometry nor one detector can certify species or individual identity. |
| Current tracking | The catalog guided selection. No new outcome guided the locked model. Local files are accessible to the researcher and a local hash can be replaced. Time-shifted receivers probe accidental localization. They cannot detect a coherent engine or distinguish an echo. |

## Safeguards and remaining vulnerabilities

Following the [Kapoor and Narayanan leakage taxonomy](https://pmc.ncbi.nlm.nih.gov/articles/PMC10499856/), the split unit is a recording date, including all channels, crops and overlapping windows. Files on a familiar date stay separate from evaluation. A new date can still contain the same animals. Multiple linked deployments can remain dependent.

Following the submission and grading pattern in [MLE-bench](https://github.com/openai/mle-bench), the predictor receives development examples and three binary inputs per query. It has no filename, row time, location, future label or waveform. The judge saves probabilities and a checksum before computing the corresponding test targets. Checks cover development feature invariance to extra labels, history truncation, horizon boundaries, duplicate channel hashes and probability sums. A truncated event calculation checks association logic using already extracted positions and scores. It cannot validate the whole recording chain. A two-millisecond end guard excludes the resampler's right edge. The trailing detector context ends around 88 ms before each decision.

As [METR's incident analysis](https://metr.org/notes/2026-12-01-takeaways-from-practicing-incident-investigation/) illustrates, an agent with access to both code and answers can defeat local controls. Python isolated mode is not a permissions sandbox. For a confirmatory study, have a separate custodian hold raw test data and independently annotated answers. Run a reviewed immutable predictor without network, grader access or writable shared storage. Stream causal inputs once, validate the entire submission and expose only aggregate results after locking outputs. Preserve failed attempts, require separate verification of identity and species, and retire each scored cohort. Do not use the next winter's [seven-channel archive](https://www.research-collection.ethz.ch/entities/researchdata/739eef7d-d786-4ec5-a8d8-ff3fe2927121) for tuning if it is reserved for replication. It offers a possible independent season, not verified caller labels.

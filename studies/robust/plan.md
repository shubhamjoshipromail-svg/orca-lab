# Development decision before training a new encoder

Use all S01 and S04 entries in the earlier discovery manifests. Leave one entire site out, with dates disjoint. Fit class-balanced logistic regression (C=1) on each of three fixed representations. Use standardized log annotation length and its square, unit-normalized Perch 2 with training mean removed and scaled to unit RMS distance, or concatenate these features. Evaluate mean within-class Brier loss with dates equally weighted within class and sites equally weighted overall. Lower is better. Report every site. The combined model should improve over duration on every site to justify exploring added acoustic information in these data.

For every date retain all opposite-label pairs whose longer annotation is at most 1.10 times the shorter. Measure S01 ranking with ties split equally, averaging pairs within date, dates within site and sites equally. Report coverage. No independent inference from overlapping pairs. Limited support precludes confirmation. These are known data and a diagnostic for selecting a future study.

Acquire University of Alaska Fairbanks recordings separately. Archive at most six marked sounds per file, separated by over one second, 0.4–4 s long. Do not run models on them. They lack matching S-type labels. UTC dates cannot be assumed to identify independent encounters.

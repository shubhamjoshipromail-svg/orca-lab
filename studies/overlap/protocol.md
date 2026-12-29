# Protocol for a new recording cohort

Written after the 11-date Field analysis, before embedding the additional Alaska recordings. Internal prospective analysis plan, not an external preregistration. Metadata, durations and counts were visible. The claim concerns measurement, not semantics.

## Primary hypothesis and population

Use all UAF reserve files outside Field and recorder 671879205, all marked intervals at least 1.2 s with at least two eligible marks per file (164 marks, 45 files, 37 dates). Report overlaps with earlier analysis dates. No outcome exclusions. Use first and last 600 ms, resampled independently. Per file, add the same BP clip to all first queries and the same LK clip to every candidate (cycle in published order over sorted filenames). Equal waveform RMS, including original field noise. Search within file with cosine similarity in both directions. Compare identical first crop under two added sounds versus first and last, with both halves of each comparison normalized separately. Exact ties share credit. Chance-correct (accuracy−1/n)/(1−1/n) within file, average files per UTC date, then equally over dates.

The primary contrast is the identical-minus-disjoint change in adjusted accuracy for the frozen counterfactual CNN minus the same change for the frozen mean log spectrum. Test the sign of paired date contrasts using a two-sided exact sign test (absolute values under 1e−9 ties), alpha .05. Report mean, ties and date bootstrap percentile interval (10000 resamples seed 421). Only describe a rank reversal if rankings actually cross. Sign test targets direction among non-ties, not the mean. Show site breakdowns, leave-one-site-out means and month-block sensitivity. Dates may not be independent. This tests generalization of a pilot contrast conditional on these donors and models.

## Secondary analyses

Include Perch 2 and original full SSL2. Repeat with candidate crops starting 150, 300, 450 and 600 ms after the query start (75, 50, 25, 0 percent overlap). Last 600 ms remains primary. This varies time and overlap together. Add an identical last-crop control to balance start versus end. Include the earlier Field cohort separately, never pool. No selection by results.

In a second test, mix each first crop with a distinct BP clip, cyclically assigned in file, and each last crop with a distinct LK clip as baseline. Then replace the LK sounds with the same BP sounds in correct or cyclically wrong order. Use forward matching. Measure accuracy and the proportion choosing the wrong background match. Also test identical first crops with shifted BP donors (competing exact foreground and background at equal RMS). Stable file order and time-sorted marks. Match versus mismatch uses the same set of donors. This is an artificial stress test. No additional significance claims.

All training remains fixed. Earlier seven-type development results provide annotation context only. Freeze extraction and analysis before scoring. Publish failures and all endpoints.

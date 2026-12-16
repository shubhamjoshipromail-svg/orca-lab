from pathlib import Path
import csv
p=Path('../../outputs/OrcaLab/fjord')
s=(p/'index.html').read_text().replace('<p id="result"></p>','''<p id="result"><strong>No confirmed replies.</strong> Neither primary excerpt yielded usable locations. On the mixed dates, 14 of 16 forecasts had no qualifying next bout. The two later sounds came 5 and 8 seconds later from unresolved sources. Only 3 of 16 horizons were free of detector alerts. Every training sound was in the low band, so score differences can arise from smoothing alone.</p>''').replace('<a href="scores.csv">Scores','<a href="coverage.csv">Coverage</a><a href="chance.csv">Shuffles</a><a href="scores.csv">Scores').replace('pick.value=[...tests].sort((a,b)=>b.pred.length-a.pred.length)[0].i;', 'pick.value=17;')
(p/'index.html').write_text(s)
root=p.parent/'index.html';s=root.read_text()
if 'fjord/index.html' not in s:root.write_text(s.replace('<a href="units/index.html">','<a href="fjord/index.html">Norway tracks ↗</a> &nbsp; <a href="units/index.html">',1))
m=p/'methods.md';s=m.read_text()
summary="""
## Results and interpretation

Across 17 excerpts on 14 dates there were 453 location fits, zero fits under the single clock-offset control, 140 retained one-second observations and 23 repeated track numbers. The detector flagged 1,133 of 3,009 complete contexts. These are counts of signals and tracker assignments. They cannot give a whale count.

Neither primary excerpt produced a position fit. The five mixed-risk days yielded 16 forecast origins on four dates. There were 14 without a qualifying later detection and two followed by unresolved low-band detections. ID 17 second 42 was followed at second 47. ID 58 second 38 was followed at second 46. No forecast was followed by a known other track. Only three horizons were free of detector alerts across all ten later seconds. The only repeated track in this group, ID 17 at seconds 47 and 64, was 17 seconds apart and outside the horizon. Shuffles yielded at least as many repeat links about 51% of the time there.

The largest excess in the exploratory spatial shuffle occurred on ID 11, a previously used date. Fifteen repeat observations versus 9.15 on average in the shuffled sequence gave an unadjusted tail fraction of 0.014. This was selected across 17 excerpts and does not survive a Bonferroni correction. An engine near a fishing boat could also persist. All 32 peaks there were at or below 1,250 Hz, immediately above the lower analysis boundary of 1,172 Hz.

**The sound model cannot establish a frequency effect.** All 51 training observations were in the lower band. Forty-eight were at or below 1,250 Hz. Four of the 16 mixed-date origins fell in the high band. Those queries fall back to history. Low-band queries update that baseline with the same training observations, changing smoothing without learning a between-band contrast. A constant prediction of no detection would match 14 of 16 source outcomes. The small loss differences cannot support communication claims. Future training needs independently identified callers and call labels and an explicit training-variation check before scoring.

The retained test set has been inspected and is now development material. The first 60 seconds of recording 57 were also reprocessed from truncated raw audio. All guarded waveforms matched and all four channel veto decisions matched across 57 contexts each. That interval had no location fits. A separate 90-second audio truncation reproduced the three position estimates in its interval.
"""
if '## Results and interpretation' not in s:m.write_text(s.replace('## Sampling and species',summary+'\n## Sampling and species'))

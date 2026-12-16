from pathlib import Path
import csv,json,hashlib
from PIL import Image
import wave
p=Path('index.html');s=p.read_text()
if 'transfer.js' not in s:
 s=s.replace('<footer>',Path('review.html').read_text()+'<footer>').replace('href="dates.csv"','href="all_dates.csv"').replace('<script src="view.js"></script>','<script src="view.js"></script><script src="transfer.js"></script><script src="review.js"></script>')
 s=s.replace('The strongest ridge','Across 253 held-out S01 calls, 240 shifted toward the lower band. The strongest ridge')
 s=s.replace('Samples of other call types','Samples of other call types')
 p.write_text(s)
p=Path('../index.html');s=p.read_text()
if 'discovery/index.html' not in s:p.write_text(s.replace('<a href="#structure">','<a href="discovery/index.html">S01 validation ↗</a> &nbsp; <a href="#structure">'))
a=json.loads(Path('result.js').read_text().split('=',1)[1].split(';')[0])
assert len(a)==727 and len({r[0] for r in a})==727
assert sum(r[3]=='S01' for r in a)==466
assert sum(r[3]=='S01' and r[1]!='BP' and r[4]>0 for r in a)==240
for r in a:
 with wave.open('listen/'+r[0]+'.wav') as f:assert abs(f.getnframes()/f.getframerate()-r[7])<.002
 Image.open('listen/'+r[0]+'.jpg').verify()
print('Verified all annotated recordings, individual images and test counts')

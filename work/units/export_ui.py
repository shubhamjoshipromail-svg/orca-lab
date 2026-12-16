import json,pathlib,csv,numpy as np,wave
p=pathlib.Path('../../outputs/OrcaLab/units')
s=(p/'data.js').read_text();clips=json.loads(s.split(',clips=')[1])
blank=(np.load('motion.npz')['f']==0).all(1)
for c,r in zip(clips,csv.DictReader(open(p/'sensitivity.csv')),strict=True):
 assert int(r['idx'])==c['id']
 c.update(dense=r['dense_hit']=='True',blank=bool(blank[c['id']]))
 for suffix in ['.wav','-unit.wav']:
  with wave.open(str(p/f"audio/{c['id']}{suffix}")) as w:assert w.getnframes()==(3840 if suffix.startswith('-') else round(c['duration']*16000))
 assert (p/f"audio/{c['id']}.png").stat().st_size>50
assert len(clips)==378 and sum(c['blank'] for c in clips)==79
(p/'data.js').write_text(s.split(',clips=')[0]+',clips='+json.dumps(clips))

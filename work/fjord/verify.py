from pathlib import Path
import csv,json,hashlib,subprocess,sys,wave
root=Path('../../outputs/OrcaLab/fjord')
def rows(f):return list(csv.DictReader(open(root/f)))
sessions=rows('sessions.csv');e=rows('events.csv')
assert len(sessions)==17 and len(rows('screen.csv'))==17*180
for s in sessions:
 with wave.open(str(root/(s['i']+'.wav'))) as w:assert w.getnframes()==3600000
 assert int(s['hits'])==sum(a['i']==s['i'] for a in e)
assert all(float(a['hb'])<.1 for a in e)
test={s['i'] for s in sessions if s['group'] in ['primary','mixed']}
starts=[a for a in e if a['i'] in test and a['onset']=='True']
origins=[a for a in starts if int(a['t'])<=169]
saved=(root/'probabilities.json').read_bytes()
assert saved==subprocess.check_output([sys.executable,'-I','forecast.py'],input=(root/'inputs.json').read_bytes())
assert hashlib.sha256(saved).hexdigest()==(root/'prediction.sha256').read_text().split()[0]
for r,p,a in zip(rows('scores.csv'),json.loads(saved),origins,strict=True):
 assert (a['i'],a['t'])==(r['i'],r['t'])
 options={int(b['t'])-int(a['t']):b for b in starts if b['i']==a['i']}
 delay=next((d for d in range(2,11) if d in options),0)
 assert r['when']==('none' if not delay else '5-10' if delay>=5 else '2-4')
 if delay:
  f=options[delay]
  assert r['what']==('low' if float(f['hz'])<3000 else 'high')
  key=int(f['key']);other=json.loads(a['others'])
  expected='unresolved'
  if f['key']==a['key']:expected='same'
  elif key in other:expected='known' if other.index(key)>0 else 'recent'
  assert r['who']==expected
 else:assert r['who']==r['what']=='none'
 for k in p:
  for name,v in p[k].items():
   loss=1-2*v[r[k]]+sum(x*x for x in v.values())
   assert abs(loss-float(r[k+'_'+name]))<1e-10
print('Verified 17 audio files and all',len(origins),'forecast origins, horizons, targets, probabilities and Brier losses.')

import json,pandas as pd,zipfile,shutil
from pathlib import Path
out=Path('../../outputs/OrcaLab/bearings')
d=pd.read_csv('local36.csv');w=pd.read_csv('wide36.csv');h=pd.read_csv('hb36.csv')
assert len(w)==360 and len(d)==8640
a=d[d['count']==1].merge(h,on=['file','group','t'],how='left',validate='many_to_one')
assert a[a['shift']==0].score.notna().all()
hits=w.dropna().copy();hits["peak"]=[h[(h.file==r.file)&(h.t//6==r.t//6)].score.max() for r in hits.itertuples()]
assert len(hits)==7 and (hits.peak>=.1).all();hits.to_csv("hits36.csv",index=False)
result=dict(hits=json.loads(hits.to_json(orient="records")),interpret=Path("interpret36.txt").read_text(),summary=Path('summary36.txt').read_text(),points=json.loads(a.to_json(orient='records')),grid=w.groupby('file').fit.apply(list).to_dict(),files=sorted(w.file.unique()),start=['2023-12-17--06-20-00','A'])
(out/'results.js').write_text('const result='+json.dumps(result)+';')
shutil.copy('array.html',out/'index.html');shutil.copy('details36.md',out)
with zipfile.ZipFile(out/'audit.zip','w',zipfile.ZIP_DEFLATED) as z:
 for pat in ['*36.py','*36.csv','*36.md','trace.*','triCheck.*','channels.yaml','emit.list','geometry.py','calibration.py','em.py','lib.py','remote.py','hash36.txt','localreview.txt',"interpret36.txt","summary36.txt","array.html"]:
  for p in Path('.').glob(pat):z.write(p)
for p in [out.parent/'index.html',out.parent/'winter/index.html']:
 s=p.read_text()
 if 'bearings/index.html' not in s:
  k=s.index('</h1>')+5
  p.write_text(s[:k]+'<a href="'+('../' if p.parent.name=='winter' else '')+'bearings/index.html">36 days in Norway ↗</a> &nbsp; '+s[k:])

from pathlib import Path
from PIL import Image
import zipfile,shutil,json,io
import numpy as np,pandas as pd,scipy.signal as sg,soundfile as sf
out=Path('../../outputs/OrcaLab/social');clips=out/'clips';clips.mkdir(parents=True,exist_ok=True)
z=zipfile.ZipFile('FjordSignals.zip')
def extracts():
 for p in Path('layers').glob('*.flac'):
  if '-1-' in p.stem:continue
  audio,fs=sf.read(p);audio*=.9/max(abs(audio).max(),1e-8)
  for j,y in enumerate(audio.T):
   key=clips/(p.stem+'-'+str(j))
   sf.write(str(key)+'.wav',y,fs)
   f,t,a=sg.stft(y,fs,nperseg=512,noverlap=472)
   v=np.clip((20*np.log10(abs(a)+1e-10)+88)/65,0,1)[::-1]
   rgb=np.stack([np.interp(v,[0,.38,.7,1],c) for c in [[4,19,83,255],[18,67,210,209],[32,96,186,108]]],axis=-1)
   Image.fromarray(rgb.astype('uint8')).resize((600,215)).save(str(key)+'.jpg',quality=86)
def publish():
 import subprocess,sys
 for name in ["controls.py","distinct.py"]:subprocess.run([sys.executable,name],check=True)
 e=pd.read_csv('events.csv').merge(pd.read_csv('bands.csv'),on='name');d=e[e['shift']==0].sort_values(['id','t']).copy()
 c=pd.read_csv('counts.csv').query('shift==0');tm=pd.read_csv('timing.csv')
 tracks=pd.read_csv('tracks.csv');tr=tracks.set_index(['scope','name'])
 summary=[];events=[];dates={};counts=[];meta={r["id"]:[None,None,r["file"]] for r in json.load(open("recordings.json"))}
 for i,start in [(17,1200),(58,120),(60,120),(65,120),(84,120)]:
  g=d[d.id==i];dates[i]=meta[i][2][:10]
  summary.append([dates[i],len(g),*[int((g.status==v).sum()) for v in ['flagged','uncertain','candidate']],int(((e.id==i)&(e['shift']==1)).sum())])
  pos=np.stack([np.load(io.BytesIO(z.read(str(i)+k+'.npy'))) for k in 'ABCD'],1)
  for r in g.itertuples():
   row={k:getattr(r,k) for k in 'id t name utc x y duration hb shape_score low high temporal uncertainty rms status'.split()}
   row['buoys']=pos[r.t,:,:2].round(2).tolist()
   row['label']={'flagged':'Humpback flag','uncertain':'Uncertain','candidate':'Review'}[r.status]
   row['tracktext']={}
   for scope in ['all','unflagged','candidate']:
    if (scope,r.name) not in tr.index:continue
    v=tr.loc[scope,r.name]
    row['tracktext'][scope]='Ambiguous position' if v.conflict else f'Source {int(v.track)} · visit {int(v.visits)}'+(' · provisional' if v.visits<3 else '')
   events.append(row)
 for scope,title in [('all','All sounds'),('unflagged','No HB flag'),('candidate','Review')]:
  u=c[c.scope==scope];t=tm[tm.scope==scope]
  counts.append([title,int(u.established.sum()),int(u.switches.sum()),int(t.close_ordered_pairs.sum()),round(t.null_mean.sum(),1)])
 switches=pd.read_csv('switches.csv').query("scope=='all' and shift==0")
 dist=pd.read_csv('distinct.csv')
 links=switches.merge(dist,on=['id','first','second','gap'],how='left',validate='1:1')
 assert links.lower_m.notna().all()
 strict=pd.read_csv('strict.csv')
 summary_text=f"With no position slack, {int(strict[strict.scope=='all'].strict_tracks.sum())} tracks and {int(strict[strict.scope=='all'].strict_switches.sum())} switches remain across all sounds. "
 data=dict(pairs=links.to_dict('records'),summary=summary,dates=dates,events=events,counts=counts,start=str(d.groupby('id').apply(lambda g:(g.status=='candidate').sum(),include_groups=False).idxmax()),lead=f'In 125 minutes, {len(d)} seconds passed the location checks versus {len(e)-len(d)} after shifting the buoy recordings. Of those, {(d.status=="candidate").sum()} also met the Pacific shape threshold without a humpback flag. Those are listening suggestions, not identified orcas.',answer=summary_text+f'{counts[2][1]} review tracks reached three visits. We have no independently identified orcas and insufficient evidence for a reply prediction test. Source numbers restart with each date and screening rule.')
 print(summary,counts)
 (out/'data.js').write_text('const D='+json.dumps(data,allow_nan=False)+';')
 for p in ['index.html','report.md','events.csv']:shutil.copy(p,out)
 with zipfile.ZipFile(out/'audit.zip','w',zipfile.ZIP_DEFLATED) as a:
  for pat in ['*.py','*.md','*.csv','review.txt','*.ipynb','temporal.npy','check.js','species.log','contrast.log','collect.log','*.json']:
   for p in Path('.').glob(pat):
    if not p.name.startswith(('test','quick','stressgen','draftstats','trial','improve')):a.write(p)
  for name in z.namelist():
   if name.endswith(('.csv','.npy')):a.writestr(name,z.read(name))
 parent=out.parent/'index.html';s=parent.read_text()
 if 'social/index.html' not in s:parent.write_text(s.replace('</h1>','</h1><a href="social/index.html">Who called next? ↗</a> &nbsp; ',1))
if __name__=='__main__':
 import sys
 if 'audio' in sys.argv:extracts()
 if 'page' in sys.argv:publish()

from pathlib import Path
import pandas as pd, numpy as np, hashlib, json,os
from sklearn.manifold import TSNE
from sklearn.decomposition import PCA
from sklearn.preprocessing import normalize
from scipy.spatial.distance import cdist
out=Path('../outputs/OrcaLab')
(out/'recordings').mkdir(exist_ok=True)
df=pd.read_csv(out/'annotations.csv').query("id==canonical").copy()
df=df[df.id.map(lambda i:Path(f'arrays/{i}.npz').exists())].reset_index(drop=True)
for f in df.Soundfile.unique():
 p=out/'recordings'/f
 if not p.exists():os.link(Path('wav',f),p)
arrays=[np.load(f'arrays/{i}.npz') for i in df.id]
df[['rate','seconds','contrast','overlap','truncated','clip_fraction','peak_hz','rms']]=np.stack([a['stats'] for a in arrays])
df['day']=df.UTC.str[:10]
df['hash']=[hashlib.sha256((out/f'audio/{i}.wav').read_bytes()).hexdigest() for i in df.id]
df['fixed']=df.seconds.round(3).isin([1.5,2.45])
df['review']=(df.overlap>0)|(df.contrast<0)|(df.truncated>0)|(df.clip_fraction>0)|(df.rms==0)
print('unique stats',len(df),df.hash.nunique(),df.review.sum(),(df.overlap>0).sum(),df.truncated.sum(),(df.clip_fraction>0).sum(),(df.rms==0).sum())
print(df.groupby('day').agg({'id':'size','fixed':'sum','seconds':'median','peak_hz':'median','contrast':'median','rate':'median'}))
vectors={k:np.stack([a[k] for a in arrays]) for k in ['perch','acoustic']}
np.savez_compressed(out/'features.npz',ids=df.id.to_numpy(),**vectors)
near={}; maps={}; same=df.Soundfile.to_numpy()[:,None]==df.Soundfile.to_numpy()
day=df.day.to_numpy()[:,None]==df.day.to_numpy()
ident=df.hash.to_numpy()[:,None]==df.hash.to_numpy()
print('base',np.mean(((day&~same).sum(1))/(~same).sum(1)))
for k,x in vectors.items():
 assert np.isfinite(x).all()
 x=normalize(x)
 d=(1-x@x.T).clip(0,2)
 d[ident]=3
 order=d.argsort(axis=1)
 print(k,'same file',same[np.arange(len(x)),order[:,0]].mean())
 near[k]={}
 for label,mask in [('all',ident),('file',same|ident),('day',day|ident)]:
  dist=np.where(mask,3,d)
  order=dist.argsort(axis=1)[:,:12]
  near[k][label]=[[[int(j),round(float(1-d[i,j]),4)] for j in row if dist[i,j]<3] for i,row in enumerate(order)]
  if label=='file':
   print('same day',day[np.arange(len(x)),order[:,0]].mean())
   df[k+'_nearest_other_file']=df.id.to_numpy()[order[:,0]]
 coords=TSNE(perplexity=30,random_state=7,init='pca',max_iter=850).fit_transform(PCA(60,random_state=7).fit_transform(x))
 maps[k]=np.round((coords-coords.min(0))/np.ptp(coords,0),5).tolist()
df.to_csv(out/'measurements.csv',index=False)
for mode in ['file','day']:
 pairs=[]
 for i in range(len(df)):
  a,b=[[v[0] for v in near[k][mode][i]] for k in vectors]
  for j in set(a)&set(b):
   if df.review.iloc[i] or df.review.iloc[j]:continue
   pairs.append((a.index(j)+b.index(j),int(df.id.iloc[i]),int(df.id.iloc[j])))
 print(mode,'shared 12',len(set(i for _,i,j in pairs)),sorted(pairs)[:8])
cols=['id','Soundfile','Dataset','FileBeginSec','FileEndSec','day','rate','seconds','contrast','overlap','truncated','clip_fraction','peak_hz','fixed','review']
data=dict(rows=json.loads(df[cols].to_json(orient='records',double_precision=5)),maps=maps,near=near)
(out/'data.js').write_text('const lab='+json.dumps(data,separators=(',',':')))

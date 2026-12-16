import numpy as np,pandas as pd,onnxruntime as ort,soundfile as sf,json
from scipy import signal
from scipy.spatial.distance import cdist
from pathlib import Path
o=ort.SessionOptions();o.intra_op_num_threads=2
model=ort.InferenceSession('perch.onnx',o,providers=['CPUExecutionProvider'])
out=Path('../outputs/OrcaLab')
rows=[];vec=[]
for j,r in enumerate(json.load(open('catalog/index.json'))['calls']):
 p=Path(f'catalog/{j}.wav')
 if not p.exists():continue
 x,s=sf.read(p,dtype='float32',always_2d=True)
 w=signal.resample_poly(x.mean(1),32000,s)
 pad=160000-len(w)
 v=model.run(None,{'inputs':np.pad(w,(pad//2,pad-pad//2))[None,:]})[0][0]
 rows.append((r['filename'],r['call_type']));vec.append(v)
df=pd.DataFrame(rows,columns=['clip','label'])
d=cdist(vec,vec,'cosine');np.fill_diagonal(d,np.inf)
ranks=d.argsort(axis=1)
y=df.label.to_numpy();sel=df.label.duplicated(keep=False)
df['nearest']=df['clip'].to_numpy()[ranks[:,0]]
df['hit']=y[ranks[:,0]]==y
df['top5']=(y[ranks[:,:5]]==y[:,None]).any(1)
print(len(df),sel.sum(),df[sel].hit.sum(),df[sel].top5.sum())
df.to_csv(out/'catalog_perch.csv',index=False)

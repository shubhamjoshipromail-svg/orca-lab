import numpy as np,pandas as pd,soundfile as sf
from pathlib import Path
import shutil
from contrast import measure
from orcafeat import crop
D=pd.read_csv('manifest.csv');b=pd.read_csv('RB_effects.csv')
X=np.load('input.npz');x=X['x'].copy()
for id in ['RB1350','RB1526']:
 index=D.index[D.id==id][0];r=D.loc[index]
 path=Path('audio/'+id+'.wav')
 y,s=sf.read(path,dtype='float32')
 n=round((r.end-r.start+.3)*s)-len(y)
 if n<=0:continue
 print(id,'padding fixed',n/s)
 y=np.pad(y,(n,0) if id=='RB1526' else (0,n))
 sf.write(path,y,s,subtype='FLOAT')
 x[index+122]=crop(y[3000:3000+round((r.end-r.start)*s)],s)
 print('before',b.loc[b.id==id,'change'].item())
 z=y.astype(float)
 b.loc[b.id==id,['change','early_low','late_low','early_high','late_high','minus80','plus80']]=measure(z,s)+[measure(z,s,k)[0] for k in [-.08,.08]]
 print('after',b.loc[b.id==id,'change'].item())
 for ext in ['wav','jpg']:Path('listen/'+id+'.'+ext).unlink(missing_ok=True)
b.to_csv('RB_effects.csv',index=False)
np.savez('input.npz',x=x,labels=X['labels'],ids=X['ids'])

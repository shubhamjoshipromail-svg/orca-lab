import encode
from encode import *
import pandas as pd
encode.model=session()
df=pd.read_csv('measurements.csv')
v=[];info=[]
for file,g in df.groupby('Soundfile'):
 y,s=sf.read('recordings/'+file,dtype='float32',always_2d=True);y=y.mean(1)
 ok=np.ones(len(y)//(s//100),dtype=bool)
 for r in g.itertuples():ok[max(round((r.FileBeginSec-.3)*100),0):round((r.FileEndSec+.3)*100)]=False
 spots=np.flatnonzero(np.convolve(ok.astype(int),np.ones(200,int),'valid')==200)
 if len(spots):
  off=int(spots[0]);x=y[off*(s//100):off*(s//100)+s*2]
  v.append([run(z,s)[0] for z in [x,reduce(x,s)]])
  info.append([file,g.day.iloc[0],off/100])
np.savez(out/'background.npz',vectors=v,info=info)

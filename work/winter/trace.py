from geometry import *
import pandas as pd
rows=[]
for path in sorted(Path('.').glob('2023-*.npz')):
 y=np.load(path)['x']
 for t in range(0,25,3):
  a=y[t*20000:(t+6)*20000];e=edges(a,train)
  d=distances(tg,e)
  l=sum(bool(len(e[k])) for k in [(0,1),(4,5)])
  m=sum(bool(len(e[k])) for k in e if 3 in k)
  n=sum(bool(len(v)) for v in e.values())
  rows.append([path.stem,path.stem in names,t,l,m,n-l-m,n,*[(d<=u).sum(0).max() for u in (.012,.025,.05)]])
d=pd.DataFrame(rows,columns='file calibration t near mid far available fit12 fit25 fit50'.split())
d.to_csv('trace.csv',index=False)
print(d.groupby('calibration').sum(numeric_only=True))
print(d.groupby(['calibration','available','fit12']).size())
print(d.groupby('file')[['near','mid','far','fit12','fit25','fit50']].max())

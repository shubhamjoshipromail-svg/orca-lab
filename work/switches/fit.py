import numpy as np,pandas as pd,itertools
from scipy.optimize import least_squares
p=np.load('WhaleSonic.npz')['xyz_m']
d=pd.read_csv('delays.csv')
for _,row in d[d.worst_triangle_ms<2].iterrows():
 t=int(row.second);P=p[t].copy();P[:,:2]-=p[0,:,:2].mean(0)
 def fun(x):
  dist=np.linalg.norm(P-[*x,-15],axis=1)
  return np.array([dist[i]-dist[j] for i,j in itertools.combinations(range(4),2)])/1.47-row.values[1:7]
 r=min([least_squares(fun,x,bounds=(-2000,2000)) for x in [[0,0],*P[:,:2]]],key=lambda a:a.cost)
 print(t,r.x.round(1),np.round(np.sqrt(np.mean(r.fun**2)),2))

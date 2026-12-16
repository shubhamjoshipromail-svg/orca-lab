from replicate import *
from itertools import product
def test():
 a=pd.read_csv('sources65.csv').set_index('second')
 # Each buoy contributes 3 previously unused channels, 9 cross-products per baseline
 arrays=[signal.resample_poly(getarray(c),1,5,axis=0) for c in chs[1:]]
 u,v=np.array(list(product(range(3),repeat=2))).T
 details=[]
 for t in range(90,136):
  y=np.stack([phase(x[(t-88)*fs:(t-87)*fs]) for x in arrays],axis=1)
  for k,(i,j) in enumerate(zip(I,J)):
   z=y[:,u,i]*y[:,v,j].conj()
   bands=[(800,8500),(800,3000),(3000,8500)]
   for lo,hi in bands:
    band=z.copy();band[:lo*2]=0;band[hi*2+1:]=0
    r=abs(fft.irfft(band,axis=0));r/=np.sqrt(np.mean(r*r,axis=0))+1e-12
    for at in [113,118]:
     center=round(20*a.loc[at,['ab','ac','ad','bc','bd','cd'][k]])
     vals=r[(center+np.arange(-16,17))%(2*fs)].max(axis=0)
     details.append([t,at,lo,hi,'ABCD'[i]+'ABCD'[j],np.median(vals),sum(vals>=4.2)])
 d=pd.DataFrame(details,columns='second template low high baseline strength votes'.split())
 d.to_csv(out/'baselines.csv',index=False)
 rows=[]
 for key,g in d.groupby(['low','high','template']):
  q=g.groupby('second').strength.median();r=g.groupby('second').votes.sum()
  count=(g.votes>=5).groupby(g.second).sum()
  j=key[2];rows.append([*key,q[j],q[231-j],r[j],count[j],int(q.rank(ascending=False)[j])])
 v=pd.DataFrame(rows,columns='low high template score swapped supported_pairs baselines rank'.split())
 v.to_csv(out/'locked_bands.csv',index=False)
 print(v.to_string(index=False))
if __name__=='__main__':test()

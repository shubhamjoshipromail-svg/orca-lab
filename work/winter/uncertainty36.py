from scan36 import *
# Profile local alternatives and recheck withheld sensors at each alternative fit.
with open('uncertainty36.csv','w') as out,zipfile.ZipFile(archive) as z:
 w=csv.writer(out);w.writerow('file t speed depth fit x y A3 B3 shift_m near_ties radius_m'.split())
 for row in csv.DictReader(open('wide36.csv')):
  if not row['x']:continue
  f=row['file'];t=int(row['t']);q=np.array([float(row[k]) for k in ['x','y']])
  y=sf.read(io.BytesIO(z.read(f+'.flac')),dtype='float32')[0][t*20000:(t+6)*20000]
  e=edges(y,train);v=edges(y,valid)
  X=grid[(abs(grid-q)<=250).all(1)]
  for depth in [-5,-15,-50,-100]:
   for speed in [1450,1470,1490]:
    time=np.linalg.norm(np.c_[X,np.full(len(X),depth)][:,None,:]-P[None,:,:],axis=2)/speed
    d=distances(time,e);n=(d<=.012).sum(0)
    idx=np.argmin((np.minimum(d,.012)**2).sum(0)+(10-n))
    h=(distances(time,v).reshape(2,5,-1)<=.012).sum(1)
    ix=(n>=max(7,n.max()-1))&(h.min(0)>=2)
    w.writerow([f,t,speed,depth,n[idx],*X[idx],*h[:,idx],np.linalg.norm(X[idx]-q),ix.sum(),np.linalg.norm(X[ix]-q,axis=1).max(initial=0)])

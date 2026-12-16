from geometry import *
import soundfile as sf,datetime as dt,zipfile
from itertools import product
archive=Path.home()/'Downloads/WhaleSonic36.zip'
stamp=lambda s:dt.datetime.strptime(s[:20],'%Y-%m-%d--%H-%M-%S')
events=list(map(stamp,open('emit.list')))
def clips():
 with zipfile.ZipFile(archive) as z:
  for f in sorted(z.namelist()):
   if any(-60<=(v-stamp(f)).total_seconds()<=120 for v in events):print('Excluded',f);continue
   x,r=sf.read(io.BytesIO(z.read(f)),dtype='float32')
   assert r==20000 and x.shape==(1200000,7) and np.isfinite(x).all() and min(x.std(0))>0
   yield f[:20],x
def triad(x,k):
 a,b,c=k,k+1,k+2
 e=edges(x,[(a,b),(a,c),(b,c)])
 D=P[[b,c],:2]-P[a,:2]
 ans=[]
 for u,v,w in product(*e.values()):
  if abs(u+w-v)>.001:continue
  q=np.linalg.solve(D,-1470*np.array([u,v]))
  if .65<=np.linalg.norm(q)<=1.15:ans.append([np.degrees(np.arctan2(*q))%360,u,v,w])
 return [len(ans),*(ans[0] if len(ans)==1 else ['']*4)]
def local(w,f,x):
 for k in (0,4):
  for shift in (0,13):
   y=x[:,k:k+3].copy()
   y[:,2]=np.roll(y[:,2],shift*20000)
   for t,a in enumerate(y.reshape(-1,20000,3)):
    b=np.zeros((20000,7),dtype='f');b[:,k:k+3]=a
    w.writerow([f,'AB'[k//4],shift,t,*triad(b,k)])
def wide(w,f,x):
 for t,a in enumerate(x.reshape(-1,120000,7)):
  d=distances(tg,edges(a,train));n=(d<=.012).sum(0);m=n.max()
  row=[f,6*t,m]
  if m>=7:
   q=grid[np.argmin((np.minimum(d,.012)**2).sum(0)+(10-n))]
   b=a.copy();b[:,hold]=x.reshape(-1,120000,7)[(t+3)%10][:,hold]
   row.extend([*q,*support(a,q),*support(b,q)])
  w.writerow(row)
if __name__=='__main__':
 mode=sys.argv[1]
 with open(mode+'36.csv','w') as out:
  w=csv.writer(out);w.writerow(('file group shift t count angle u v w' if mode=='local' else 'file t fit x y A3 B3 offsetA offsetB').split())
  for f,x in clips():
   globals()[mode](w,f,x);print(f,flush=True);out.flush()

"""Previously inspected WhaleSonic recordings only. Development diagnostics."""
import numpy as np, itertools, csv
from scipy import signal,fft
from pathlib import Path
src=Path('../fjord');fs=20000
pairs=list(itertools.combinations(range(4),2))
def peaks(y,p):
 a=fft.rfft(y*signal.windows.tukey(len(y),.08)[:,None],fs*2,axis=0)
 a/=np.maximum(abs(a),1e-12);a[:1600]=0;a[17001:]=0
 out={}
 for i,j in pairs:
  c=abs(fft.irfft(a[:,j]*a[:,i].conj()))
  n=min(fs-1,int((np.linalg.norm(p[i]-p[j])+6)/1430*fs))
  z=np.r_[c[-n:],c[:n+1]]
  h=signal.find_peaks(z,distance=16,height=4.2*np.std(np.r_[c[:1800],c[-1800:]]))[0]
  h=h[np.argsort(-z[h])[:4]]
  out[i,j]=((h-n)/20,z[h])
  out[j,i]=(-(h-n)/20,z[h])
 return out
def infer(P,adj):
 # Three fitting receivers. Analytically profile range, reject multiple roots.
 a,b,c=adj
 if not all(len(x[0]) for x in adj):return
 scores=(a[1][:,None,None]*b[1][None,:,None]*c[1][None,None,:])
 scores[abs(b[0][None,:,None]-a[0][:,None,None]-c[0][None,None,:])>.8]=0
 if not scores.max():return
 i,j,_=np.unravel_index(scores.argmax(),scores.shape)
 d=np.array([a[0][i],b[0][j]])*1.47
 P=P.copy();origin=P[:,:2].mean(0);P[:,:2]-=origin;P[:,2]+=15
 M=P[1:,:2]-P[0,:2]
 if np.linalg.cond(M)>80:return
 x=np.linalg.solve(M,((P[1:]**2).sum(1)-(P[0]**2).sum()-d*d)/2)
 v=np.linalg.solve(M,-d);w=x-P[0,:2];solutions=[]
 for r in np.roots([v@v-1,2*w@v,w@w+P[0,2]**2]):
  if not np.isreal(r) or r.real<=0 or min(r.real+d)<=0:continue
  q=x+v*r.real
  if 75<=np.linalg.norm(q)<=3000:solutions.append(np.r_[q+origin,-15])
 if len(solutions)==1:return solutions[0]
def evaluate(id):
 q=[np.load(src/f'{id}{k}.npz') for k in 'ABCD']
 p=np.stack([a['pos'] for a in q],1)
 x=np.stack([a['x'] for a in q],1).reshape(180,fs,4)
 h=np.stack([np.load(src/f'{id}{k}.npz.npy')[:177] for k in 'ABCD'],1)
 x[:,-40:]=0
 peaks_all=[peaks(y,pos) for y,pos in zip(x,p)]
 for t in range(3,180):
  for k in range(4):
   idx=[j for j in range(4) if j!=k];m=peaks_all[t]
   if h[t-3,idx].max()>=.1:continue
   pos=infer(p[t,idx], [m[i,j] for i,j in itertools.combinations(idx,2)])
   if pos is None: continue
   tt=np.linalg.norm(p[t]-pos,axis=1)/1.47
   def check(u):
    return sum(int(np.any(abs(peaks_all[u][i,k][0]-(tt[k]-tt[i]))<=2)) for i in idx)
   yield [id,t,k,*pos[:2],check(t),check(3+(t-3+31)%177)]
if __name__=='__main__':
 with open('field.csv','w') as f:
  writer=csv.writer(f);writer.writerow('session second excluded x y matches offset_matches'.split())
  for i in [3,9,12,23,31,65,85,10,11,30,17,58,60,61,39,44,57]:
   rows=list(evaluate(i));writer.writerows(rows);f.flush();print(i,len(rows),sum(r[-2]>=2 for r in rows),sum(r[-1]>=2 for r in rows))

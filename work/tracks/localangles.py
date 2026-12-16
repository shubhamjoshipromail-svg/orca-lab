from replicate import *
import time
sr=100000
vertices=np.array([[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]])*.5/np.sqrt(8)
D=vertices[I]-vertices[J]
def unit(x):return x/(np.linalg.norm(x)+1e-20)
def angle(a,b):return np.degrees(np.arccos(np.clip(unit(a)@unit(b),-1,1)))
def local(x):
 # Framewise arrival vector, independent of the reference array localizations.
 z=fft.rfft(x*signal.windows.tukey(len(x),.15)[:,None],2*len(x),axis=0)
 z[:160]=0;z[1701:]=0
 z/=np.maximum(abs(z),1e-14)**.6
 c=fft.irfft(z[:,I]*z[:,J].conj(),axis=0)
 lags=np.r_[c[-35:],c[:36]].argmax(0)-35
 v=np.linalg.lstsq(D,lags,rcond=None)[0];err=np.sqrt(np.mean((D@v-lags)**2))
 norm=np.linalg.norm(v)*1470/sr
 return unit(v),norm,err
def calc(k):
 x=np.stack([np.load(f'fjord_{k}_{c}.npy',mmap_mode='r') for c in chs],axis=1)
 rows=[]
 for t in range(90,136):
  vv=[]
  for j in range(19):
   a=(t-88)*sr+j*5000
   v,n,e=local(x[a:a+10000])
   if .75<=n<=1.25 and e<=2:vv.append(v)
  mu=np.mean(vv,0) if vv else np.zeros(3)
  rows.append([k,t,len(vv),np.linalg.norm(mu),*unit(mu)])
 return pd.DataFrame(rows,columns='buoy second frames resultant u v w'.split())
def check(d):
 f=pd.read_csv('sources65.csv').set_index('second');_,p=load(65);rows=[]
 for k,g in d.groupby('buoy'):
  g=g.set_index('second')
  for a,b in [(113,118),(113,115),(118,122),(133,134)]:
   def predicted(t):return np.r_[f.loc[t,['x','y']].values,-15]-p[t,'ABCD'.index(k)]
   expected=angle(predicted(a),predicted(b));aa=g.loc[a];bb=g.loc[b]
   measured=angle(aa[['u','v','w']].to_numpy(),bb[['u','v','w']].to_numpy())
   ok=min(aa.frames,bb.frames)>=4 and min(aa.resultant,bb.resultant)>=.75
   rows.append([k,a,b,aa.frames,bb.frames,aa.resultant,bb.resultant,expected,measured,abs(expected-measured),ok,ok and abs(expected-measured)<=20])
 tab=pd.DataFrame(rows,columns='buoy start end n1 n2 consistency1 consistency2 expected observed difference usable supports'.split())
 print(tab.round(2).to_string(index=False));tab.to_csv(out/'angle_check.csv',index=False)
if __name__=='__main__':
 for k in 'ABCD':
  while not all(Path(f'fjord_{k}_{c}.npy').exists() for c in chs):time.sleep(3)
  calc(k).to_csv(f'local{k}.csv',index=False)
 d=pd.concat([pd.read_csv(f'local{k}.csv') for k in 'ABCD'])
 d.to_csv(out/'directions.csv',index=False);check(d)

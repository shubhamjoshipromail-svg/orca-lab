from acoustic import *
from pathlib import Path
import struct,subprocess,hashlib,sys,pandas as pd
from scipy.io import loadmat
root=Path(sys.argv[1]);weights=np.loadtxt('weights.txt')
def stream(file):
 out=Path(file.name+'.raw')
 stat=subprocess.check_output(['./decode',str(file),str(out)],stderr=subprocess.STDOUT).decode().strip().split()
 frames,ok,err,ns=map(int,stat[-4:])
 assert ok/frames>.975 and err/frames<.001,(file,stat)
 mt=[];at=[];m=[];a=[]
 with out.open('rb') as f:
  while (h:=f.read(8)):
   t,k=struct.unpack('<ii',h)
   if k==1:
    at.append(t);a.append(f.read(1800))
   else:
    mt.append(t);m.append(f.read(240))
 out.unlink()
 at=np.array(at)/1000
 x=np.frombuffer(b''.join(a),'<i2').reshape(-1,900);del a
 mt=(np.array(mt)[:,None]/1000+np.arange(-5,5)*.02).ravel()
 u=np.frombuffer(b''.join(m),'>i2').reshape(-1,12).astype(float)
 assert np.min(np.diff(at))>0 and np.min(np.diff(mt))>0
 return at,x,mt,u,[frames,ok,err]
def extract(file):
 name=file.name[:9]
 d=loadmat(root/(name+'prh50.mat'),squeeze_me=True,variable_names=['fs','T','p'])
 assert d['fs']==50
 p=d['p'];t0,t1=d['T'][0,0],d['T'][-1,1]
 at,x,mt,u,info=stream(file)
 valid=(mt>t0)&(mt<t1)&(mt<len(p)/50-.1)
 sel=np.where(valid)[0][::25]
 alignment=pd.DataFrame(dict(dep=name,sec=mt[sel],raw=u[sel,6],depth=p[np.rint(mt[sel]*50).astype(int)]))
 alignment.to_csv(file.stem+'.clock',index=False)
 rows=[]
 for t in range(45,int(t1)-40,60):
  if t-19<t0 or t-19<mt[0] or t>mt[-1]+.04:continue
  # Undo packet centering conservatively by dropping the last quarter second.
  i,j=np.searchsorted(mt,[t-18.25,t-.25])
  if abs(j-i-900)>2 or np.diff(mt[i:j]).max()>.025:continue
  l,h=np.searchsorted(at,[t-14.99,t-.02])
  if h-l<3180 or np.max(np.diff(at[l:h]))>.0055:continue
  audio=x[l:l+29*96000//900+1].ravel()[:29*96000].reshape(29,96000)
  end=at[l+len(audio.ravel())//900]+.006
  assert end<t and mt[j-1]<t and at[l]>=t-15
  digest=hashlib.sha256(audio.tobytes()).hexdigest()
  z=audio.astype(float)/32768
  score=prob(acoustic(z,192000),weights)
  # Broadband, low-frequency flow, high-frequency impulsivity proxies
  rms=lambda y:np.sqrt(np.mean(y*y,axis=1)+1e-15)
  db=lambda y:20*np.log10(rms(y))
  low=db(z.reshape(len(z),-1,480).mean(2))
  high=signal.sosfilt(signal.butter(4,25000,fs=192000,btype='highpass',output='sos'),z,axis=1)
  crest=(np.max(abs(high),axis=1)/rms(high))
  a=u[i:j,:3]/32768;pr=u[i:j,6]
  span=lambda y:np.percentile(y,95)-np.percentile(y,5)
  features=dict(rel=pr[-50:].mean()-np.percentile(pr,5),spread=span(pr),slope=pr[-50:].mean()-pr[-250:-200].mean(),trend=pr[-50:].mean()-pr[:50].mean(),activity=np.linalg.norm(a.std(0)),jerk=np.mean(np.linalg.norm(np.diff(a,axis=0),axis=1)),turn=np.linalg.norm(a[-150:].mean(0)-a[:150].mean(0)),recent=np.linalg.norm(a[-150:].std(0)),level=np.median(db(z)),flow=np.median(low),fluct=span(low),hf=np.median(db(high)),click=np.median(crest),peak=np.max(crest),callAvg=score.mean(),callMax=score.max(),callFrac=np.mean(score>.8))
  y=p[(t+5)*50:(t+40)*50].reshape(35,50)
  if not np.isfinite(y).all():continue
  gain=np.median(y[5:],axis=1).max()-np.median(y[0])
  rows.append(dict(dep=name,file=file.name,t=t,last=max(end,mt[j-1]),sha=digest,gain=gain,target=int(gain>=5),**features))
 pd.DataFrame(rows).to_csv(file.stem+'.csv',index=False)
 Path(file.stem+'.ok').write_text(str(info))
 print(file,len(rows),info,flush=True)
if __name__=='__main__':
 for file in sorted(root.glob('*.dtg')):
  if not Path(file.stem+'.ok').exists():extract(file)

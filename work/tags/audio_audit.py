from acoustic import *
import pandas as pd,zipfile,io,soundfile as sf,hashlib
from PIL import Image
from pathlib import Path
D=Path('../../outputs/OrcaLab/forecast')
out=D/'audio';out.mkdir(exist_ok=True)
img=D/'spectrograms';img.mkdir(exist_ok=True)
d=pd.read_csv('results/predictions.csv')
w=np.loadtxt('weights.txt')
pal=np.array([[5,17,33],[13,39,61],[26,82,104],[50,165,169],[163,237,200],[255,223,130],[255,249,219]])
archive=Path.home()/'Downloads/OrcaLab_listening.zip'
print(hashlib.sha256(archive.read_bytes()).hexdigest(),flush=True)
values=[]
with zipfile.ZipFile(archive) as pack:
 assert len(pack.namelist())==len(d)
 for r in d.itertuples():
  k=f'{r.dep}_{r.t}'
  b=pack.read(k+'.flac');x,s=sf.read(io.BytesIO(b));assert len(x)==232000 and s==16000
  if r.role=='unseen':(out/(k+'.flac')).write_bytes(b)
  scores=prob(acoustic(x.reshape(29,-1),s),w)
  values.append((k,np.argmax(scores)*.5,scores.max(),r.callMax))
  if r.role!='unseen':continue
  f,t,y=signal.stft(x,s,nperseg=640,noverlap=320,boundary=None)
  p=20*np.log10(abs(y[f<=6500][::-1])+1e-8)
  p=p-ndimage.median_filter(np.median(p,axis=1),size=13)[:,None]
  q=np.clip((p+6)/40,0,1)
  pic=Image.fromarray(np.uint8(np.stack([np.interp(q,np.linspace(0,1,len(pal)),c) for c in pal.T],axis=2)))
  pic.save(img/(k+'.jpg'),quality=86)
v=pd.DataFrame(values,columns=['id','peak_sec','reconstructed','original']);v.to_csv(D/'listening.csv',index=False)
(D/'peaks.js').write_text('const peaks='+v.set_index('id').peak_sec.to_json())
print(abs(v.reconstructed-v.original).describe())
for dep,g in d[d.role=='unseen'].groupby('dep'):
 im=Image.new('RGB',(920,6*160))
 for i,r in enumerate(g.nlargest(12,'callAvg').itertuples()):
  k=f'{r.dep}_{r.t}';im.paste(Image.open(img/(k+'.jpg')).resize((460,160)),((i%2)*460,(i//2)*160))
 im.save(dep+'.jpg')

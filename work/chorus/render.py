from study import *
from PIL import Image
import zipfile
d=pd.read_csv('classified.csv',keep_default_na=False,dtype={'day':str})
m=Net();m.load_state_dict(torch.load('encoder.pt',map_location='cpu',weights_only=True));m.eval()
pal=np.array([[4,12,31],[24,51,83],[33,132,149],[113,228,195],[255,223,145]])
def save(p,x,s):sf.write(p,x*.84/max(1e-8,max(abs(x))),s)
def preview(key,x,s):
 y=signal.resample_poly(x,24000,s);save('audio/'+key+'.wav',y,24000)
 f,t,z=signal.stft(y,24000,nperseg=720,noverlap=648)
 a=20*np.log10(abs(z[::-1])+1e-10);a-=np.median(a)
 pic=Image.fromarray(np.uint8(np.stack([np.interp(a,[-15,0,12,25,40],v) for v in pal.T],axis=2)))
 pic.resize((320,200)).save('plots/'+key+'.jpg',quality=84)
def separate(key,x,s):
 y=signal.resample_poly(x,96000,s)
 f,t,z=signal.stft(y,96000,nperseg=1536,noverlap=1152)
 a=np.abs(z);bed=np.minimum(a,np.quantile(a,.25,axis=1,keepdims=True))
 tone=ndimage.median_filter(a,(1,11));pulse=ndimage.median_filter(a,(23,1))
 w=(tone**2)/(tone**2+pulse**2+1e-16);b=bed/(a+1e-16)
 for name,q in [('sustained',w*(1-b)),('transients',(1-w)*(1-b)),('bed',b)]:
  v=signal.istft(z*q,96000,nperseg=1536,noverlap=1152)[1]
  sf.write('review/'+key+'_'+name+'.flac',v,96000,subtype='PCM_24')
v=d[d.role!='fit'].copy();anchors=v.groupby(['role','truth']).head(3).id.tolist()
focus=set(v[v.role=='test'].query("truth=='call'").groupby('day').file.agg(lambda a:a.value_counts().index[0]))
scan=[]
for file,g in v.groupby('file'):
 y,s=load(file)
 for r in g.itertuples():
  x=cut(y,s,(r.start+r.end)/2);preview(r.id,x,s)
  if r.id in anchors:separate(r.id,x,s)
 if file in focus:
  ts=np.arange(.4,len(y)/s-.33,.32)
  for j in range(0,len(ts),64):
   tt=ts[j:j+64]
   X=torch.tensor(np.stack([features(cut(y,s,t),s) for t in tt]))
   with torch.no_grad():p=m(X).softmax(1).numpy()
   for t,a in zip(tt,p):
    marks=sorted(set(k for l,h,_,k in meta[file]['events'] if l<=t<h and k))
    scan.append(dict(file=file,t=t,marked='+'.join(marks),pred=classes[a.argmax()],**dict(zip(classes,a))))
pd.DataFrame(scan).to_csv('scan.csv',index=False)
print('SCAN',len(scan),flush=True)
with zipfile.ZipFile('sequence-results.zip','w',zipfile.ZIP_DEFLATED) as out:
 for pat in ['*.pt','*.npz','*.csv','classification.json','hashes.json','audio/*','plots/*','review/*','freeze.sha256']:
  for p in Path().glob(pat):out.write(p)
print('DONE',hashlib.sha256(Path('sequence-results.zip').read_bytes()).hexdigest())

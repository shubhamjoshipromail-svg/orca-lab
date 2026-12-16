from pathlib import Path
import json,sys,hashlib
from contrast import *
from PIL import Image
O=Path('listen');O.mkdir(exist_ok=True)
colors=np.array([[5,20,35],[27,55,82],[25,143,155],[255,194,96],[255,253,236]])
frames=[pd.read_csv('observations.csv')]
if Path('EP_effects.csv').exists():frames.append(pd.read_csv('EP_effects.csv'))
d=pd.concat(frames,ignore_index=True)
data=[]
for r in d.itertuples():
 x,s=sf.read('audio/'+r.id+'.wav')
 x=x[3000:3000+round((r.end-r.start)*s)]
 path=O/(r.id+'.wav')
 if not path.exists():
  sf.write(path,x*.8/max(1e-8,np.max(abs(x))),s)
  f,t,z=signal.stft(x,s,nperseg=800,noverlap=600)
  v=20*np.log10(abs(z[:201])+1e-10)
  v=np.clip((v-v.max()+52)/52,0,1)
  im=Image.fromarray(np.stack([np.interp(v[::-1],np.linspace(0,1,len(colors)),c) for c in colors.T],axis=-1).astype('uint8'))
  im.resize((680,252)).save(O/(r.id+'.jpg'),quality=91)
 data.append([r.id,r.site,str(r.date),r.label,round(r.change,3),round(r.late_high-r.early_high,3),round(r.late_low-r.early_low,3),round(r.end-r.start,3),r.pod,r.url,round(r.start,3),round(r.minus80,3),round(r.plus80,3)])
Path('result.js').write_text('const rows='+json.dumps(data,allow_nan=False)+';\nconst models='+pd.read_csv('benchmark.csv').to_json(orient='records')+';')

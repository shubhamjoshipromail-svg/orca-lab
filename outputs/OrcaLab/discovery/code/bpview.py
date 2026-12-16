import numpy as np,pandas as pd,soundfile as sf
from scipy.signal import stft
from PIL import Image,ImageDraw
from pathlib import Path
d=pd.read_csv('manifest.csv');d=d[(d.site=='BP')&(d.label=='S01')]
d=d[[Path(f'audio/{i}.wav').exists() for i in d.id]]
print(d.groupby('date').size())
im=Image.new('L',(1050,810));draw=ImageDraw.Draw(im)
for j,r in enumerate(d.sample(min(18,len(d)),random_state=5).itertuples()):
 y,s=sf.read(f'audio/{r.id}.wav')
 f,t,z=stft(y,s,nperseg=800,noverlap=700)
 v=20*np.log10(abs(z[:320])+1e-10);v-=np.median(v,axis=1,keepdims=True)
 l=j%3*350;h=j//3*135
 im.paste(Image.fromarray(np.clip(v[::-1]*8,0,255).astype('uint8')).resize((345,116)),(l,h+15))
 draw.text((l,h),r.id+' '+str(r.date),fill=255)
im.save('../../../work/inspect.png')

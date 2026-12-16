"""Post hoc checks. No fitting or reselection of analysis bands."""
import pandas as pd,numpy as np,soundfile as sf
from scipy import signal,ndimage
from pathlib import Path
df=pd.concat([pd.read_csv('BP_effects.csv'),pd.read_csv('RB_effects.csv')]+([pd.read_csv('EP_effects.csv')] if Path('EP_effects.csv').exists() else []))
out=[]
for r in df.itertuples():
 x,s=sf.read('audio/'+r.id+'.wav')
 f,t,z=signal.stft(x,s,nperseg=800,noverlap=600)
 t=(t-.15)/(len(x)/s-.3)
 p=ndimage.gaussian_filter(20*np.log10(abs(z)+1e-10),(.55,1.5))
 bands=[p[(f>=a)&(f<b)] for a,b in [(400,1100),(1800,4100)]]
 def diff(y):return np.median(y[(t>=.75)&(t<.95)])-np.median(y[(t>=.25)&(t<.55)])
 low,high=[diff(b.max(0)) for b in bands]
 broad=[diff(10*np.log10(np.mean(10**(b/10),axis=0))) for b in bands]
 # Relative power change if both bands faded by the same gain would be zero.
 out.append([r.id,r.site,r.date,r.label,r.change,r.late_high-r.early_high,r.late_low-r.early_low,low,high,low-high,broad[0]-broad[1],r.end-r.start])
d=pd.DataFrame(out,columns='id site date label prominence high_prominence low_prominence low_peak high_peak relative_peak relative_band_power duration'.split())
d.to_csv('diagnostics.csv',index=False)
a=d[d.label=='S01']
print(a.groupby('site').median(numeric_only=True).round(2).to_string())
print(a.groupby(['site','date'])[['prominence','relative_peak','relative_band_power']].median().round(2).to_string())
for site,g in a.groupby('site'):
 print(site,'upper falls',sum(g.high_prominence<0),'lower rises',sum(g.low_prominence>0),'N',len(g))

from shapes import *
import matplotlib.pyplot as plt
from scipy.signal import windows
from scipy.stats import spearmanr
out.mkdir(exist_ok=True);(out/'audio').mkdir(exist_ok=True)
meta=json.load(open('chosen.json'));k=meta['k'];pair=meta['pair']
x,prev=getdata()
w=np.load('motion.npz');proto=w['proto'][k].reshape(72,12)
df=pd.read_csv(out/'predictions.csv').set_index('idx')
assert len(df)==378
assets=[]
for i,r in df.iterrows():
 y=x[i];folder=out/'audio'
 S=maps(y)[1];S-=np.percentile(S,99)
 plt.imsave(folder/f'{i}.png',S,cmap='magma',origin='lower',vmin=-45,vmax=3)
 z=signal.sosfilt(signal.butter(4,250,fs=16000,btype='highpass',output='sos'),y)
 sf.write(folder/f'{i}.wav',.92*z/(max(abs(z))+1e-12),16000)
 l=round(r.position*16000);part=z[l:l+3840]
 sf.write(folder/f'{i}-unit.wav',windows.tukey(len(part),.08)*part*.92/(max(abs(part))+1e-12),16000)
 assets.append(dict(id=int(i),site=r.site,day=str(r.date),type=r.current,nxt=r.subsequent,start=float(r.start),pos=r.position,duration=len(y)/16000,score=round(r.forward,4),margin=round(r.delta,4),prior=round(r.prior_score,4),hit=bool(r.hit),pred=round(r.motifs,3),base=round(r.baseline,3)))
mx=abs(proto).max()
plt.imsave(out/'motion.png',proto,cmap='BrBG',origin='lower',vmin=-mx,vmax=mx)
(out/'data.js').write_text('const info='+json.dumps(meta)+',clips='+json.dumps(assets))
def summary(g):
 b=g.groupby('date')
 return dict(calls=len(g),dates=len(b),hits=int(g.hit.sum()),days_hit=g[g.hit].date.nunique(),mean_margin=b.delta.mean().mean(),match_vs_prior=b.forward.mean().mean()-b.prior_score.mean().mean(),first400ms=b.equal_delta.mean().mean(),whole_reverse_rate=((g.reverse>meta['cutoff'])&(g.reverse>g.forward)).mean())
table=pd.DataFrame([dict(site=s,label=k,**summary(g)) for (s,k),g in df.groupby(['site','labels'])])
table.to_csv(out/'transfer.csv',index=False)
print(table.round(4).to_string(index=False))
df['gain']=(df.baseline-df.switch)**2-(df.motifs-df.switch)**2
print('wins',int((df.groupby('date').gain.mean()>0).sum()))
print('prior',df.groupby('site').prior_score.mean())
print('top hits',df[df.hit].groupby(['site','current']).size())

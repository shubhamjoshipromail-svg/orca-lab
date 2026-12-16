from localize import *
# Diagnostic only. Add one known broadband modulated harmonic signal per trial to real array background.
def inject(i):
 rng=np.random.default_rng(701)
 q=[np.load(f'{i}{k}.npz') for k in 'ABCD']
 x=np.stack([v['x'] for v in q],1);p=np.stack([v['pos'] for v in q],1)
 trials=[]
 for t in range(0,180,3):
  P=p[t].copy();P[:,:2]-=P[:,:2].mean(0)
  a=rng.uniform(0,2*np.pi);r=rng.uniform(150,850)
  source=np.array([np.sin(a)*r,np.cos(a)*r,-rng.uniform(4,40)])
  delay=np.linalg.norm(P-source,axis=1)/1470
  u=np.arange(fs)[:,None]/fs-.5-delay+np.median(delay)
  phase0=2*np.pi*(1700*u+1000*u**2+3*np.sin(31*u))
  tone=(np.sin(phase0)+.6*np.sin(2*phase0)+.4*np.sin(3*phase0))*np.exp(-(u/.21)**6)
  seg=x[t*fs:(t+1)*fs]
  rms=np.median(np.std(signal.sosfilt(signal.butter(4,[800,8500],btype='bandpass',fs=fs,output='sos'),seg,axis=0),axis=0))
  snr=[0,10][(t//3)%2]
  mix=seg+tone*rms/np.std(tone)*10**(snr/20)
  res=run(i,mix,p[t:t+1]);err=np.nan
  if len(res):
   z=res.iloc[0]
   if z.tone_frames>=10 and 75<=z.range_m<=3000 and z.sensitivity_deg<=10:
    err=abs((z.azimuth-np.degrees(a)+180)%360-180)
  trials.append([i,t,snr,r,np.degrees(a),err])
 df=pd.DataFrame(trials,columns='id second snr range azimuth error'.split());df.to_csv(f'inject{i}.csv',index=False)
 print(i,df.groupby('snr').error.agg(['count','median']))
if __name__=='__main__':
 for i in sys.argv[1:]:inject(i)

from triplemeasure import *
import matplotlib.pyplot as plt
O=Path('../../outputs/OrcaLab/cadence')
(O/'clips').mkdir(exist_ok=True)
data=[]
for n,(site,day,f,k,a) in enumerate(groups()):
 m=sim([features(site,f,*r)[0] for r in a])
 calls=[]
 for j,r in enumerate(a):
  y=clip(site,f,*r);y=signal.sosfilt(signal.butter(3,250,fs=20000,btype='highpass',output='sos'),y)
  z=20*np.log10(abs(signal.stft(y,20000,nperseg=500,noverlap=400)[2][:190])+1e-13)
  z-=np.percentile(z,99.8)
  tag=f'clips/{n}-{j}'
  plt.imsave(O/(tag+'.png'),z,cmap='magma',origin='lower',vmin=-50,vmax=1)
  sf.write(O/(tag+'.wav'),.91*y/max(abs(y)),20000)
  calls.append([tag,round(r[1],3),round(r[2]-r[1],3),round(r[1]-a[j-1][2],3) if j else None])
 data.append(dict(site=site,day=day,k=k,calls=calls,m=m.round(4).tolist()))
(O/'runs.js').write_text('const runs='+json.dumps(data))

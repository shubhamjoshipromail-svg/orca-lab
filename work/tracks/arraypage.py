from replicate import *
import json
a=pd.read_csv(out/'matches.csv')
b=pd.read_csv(out/'baselines.csv')
c=pd.read_csv(out/'angle_check.csv')
u=pd.read_csv(out/'locked_bands.csv')
payload=dict(matches=json.loads(a[a.second.isin([113,118])].round(3).to_json(orient='records')),bands=json.loads(u.round(2).to_json(orient='records')),angles=json.loads(c[c.start.eq(113)&c.end.eq(118)].round(1).to_json(orient='records')),traces={})
for (lo,hi,t),g in b.groupby(['low','high','template']):
 payload['traces'][f'{lo}-{hi}-{t}']=g.groupby('second').strength.median().round(3).tolist()
for channel in chs:
 y=signal.resample_poly(np.load(f'fjord_C_{channel}.npy'),1,5)
 y=signal.sosfilt(signal.butter(4,300,fs=fs,btype='highpass',output='sos'),y)[2*fs:48*fs]
 sf.write(out/f'{channel}.wav',np.tanh(y/(np.quantile(abs(y),.997)*1.6)),fs)
(out/'array.js').write_text('const results='+json.dumps(payload))
home=out.parent/'index.html'
if 'array/index' not in home.read_text():home.write_text(home.read_text().replace('<a href="overlap/index.html">','<a href="array/index.html">16 sensors ↗</a> &nbsp; <a href="cadence/index.html">Call order ↗</a> &nbsp; <a href="overlap/index.html">'))

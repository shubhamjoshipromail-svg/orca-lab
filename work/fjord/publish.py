from events import *
import soundfile as sf
S=pd.read_csv(out/'sessions.csv').to_dict('records')
E=json.load(open('events.json'))
P=json.load(open(out/'probabilities.json'))
D=pd.read_csv(out/'scores.csv').fillna(-1).to_dict('records') if P else []
assert len(D)==len(P)
for a,b in zip(D,P):a['prob']=b
for s in S:
 i=s['i'];x=np.load(f'{i}C.npz')['x']
 y=signal.sosfilt(signal.butter(4,350,fs=20000,btype='highpass',output='sos'),x)
 sf.write(out/f'{i}.wav',.85*np.tanh(y/(np.percentile(abs(y),99.5)+1e-12)),20000)
 s['events']=[e for e in E if e['i']==i]
 s['veto']=[int(r.second) for r in pd.read_csv(out/'screen.csv').itertuples() if r.id==i and r.status=='veto']
 s['pred']=[d for d in D if d['i']==i]
(out/'bundle.js').write_text('const sessions='+json.dumps(S,allow_nan=False))

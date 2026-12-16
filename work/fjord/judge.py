from events import *
from forecast import features,classes
import subprocess,sys
def outcome(e,ev):
 f=next((a for a in ev if a['i']==e['i'] and 2<=a['t']-e['t']<=10),None)
 if not f:return dict.fromkeys(classes,'none'),None
 k=f['key'];o=e['others'];dt=f['t']-e['t']
 who='same' if k==e['key'] else 'recent' if k in o[:1] else 'known' if k in o else 'unresolved'
 return dict(who=who,when='2-4' if dt<=4 else '5-10',what='high' if f['hz']>=3000 else 'low'),f
def run():
 ev=[e for e in json.load(open('events.json')) if e['onset']]
 dev=[e for e in ev if e['i'] in groups['train']]
 train=[(features(e),outcome(e,dev)[0]) for e in dev if e['t']<=169]
 dates=groups['primary']+groups['mixed']
 q=[e for e in ev if e['i'] in dates and e['t']<=169]
 bundle=dict(train=train,queries=[features(e) for e in q])
 inp=json.dumps(bundle,sort_keys=True).encode()
 (out/'inputs.json').write_bytes(inp)
 raw=subprocess.check_output([sys.executable,'-I','forecast.py'],input=inp)
 pred=json.loads(raw);assert len(pred)==len(q)
 (out/'probabilities.json').write_bytes(raw)
 (out/'prediction.sha256').write_text(hashlib.sha256(raw).hexdigest()+'  probabilities.json\n')
 rows=[]
 for e,z in zip(q,pred):
  y,f=outcome(e,ev)
  row=dict(group='mixed' if e['i'] in groups['mixed'] else 'primary',i=e['i'],t=e['t'],source=e['key'],recent=next(iter(e['others']),None),next_t=f and f['t'],next_key=f and f['key'],**y)
  for target,K in classes.items():
   for v,probs in z[target].items():
    assert set(probs)==set(K) and abs(sum(probs.values())-1)<1e-8
    row[target+'_'+v]=sum((probs[k]-(k==y[target]))**2 for k in K)
  rows.append(row)
 df=pd.DataFrame(rows);df.to_csv(out/'scores.csv',index=False)
 print('training',len(train),'origins',len(q))
 if len(rows):
  print(df.groupby(['group','i','who']).size())
  print(df.groupby(['group','i'])[[k+'_'+v for k in classes for v in ['base','current','previous']]].mean().to_string())
if __name__=='__main__':run()

from bench import *
def inputs():
 arr=[]
 for r in pd.read_csv('external.csv').itertuples():
  x,s=sf.read('audio/'+r.id+'.wav',dtype='float32')
  arr.append(crop(x[3000:3000+round((r.end-r.start)*s)],s))
 index=[]
 for p in sorted(Path('aws').glob('*.wav')):
  x,s=sf.read(p,dtype='float32');y=resample_poly(x,16000,s)
  for l in range(0,len(y)-20480+1,16000):
   arr.append(y[l:l+20480])
   index.append((p.name,l/16000))
 pd.DataFrame(index,columns=['file','start']).to_csv('aws_windows.csv',index=False)
 np.save('additional.npy',np.stack(arr))
def probe(k):
 from sklearn.linear_model import LogisticRegression
 from sklearn.preprocessing import normalize
 from sklearn.metrics import roc_auc_score
 e=pd.read_csv('EP_effects.csv')
 z=normalize(np.load(k+'.npy')[122:]);dev=D.site=='BP';test=~dev
 m=LogisticRegression(class_weight='balanced',C=1,max_iter=1000).fit(z[dev],D.label[dev]=='S01')
 zz=normalize(np.load('extra_'+k+'.npy'))
 scores=m.predict_proba(zz)[:,1]
 results=[]
 for lab,t,y in [('RB',pd.read_csv('RB_effects.csv'),m.predict_proba(z[test])[:,1]),('EP',e,scores[:len(e)])]:
  truth=t.label=='S01';p=y>=.5
  print(k,lab,'auc',roc_auc_score(truth,y),'hits',sum(truth&p),'total',sum(truth),'FP',sum(~truth&p),'neg',sum(~truth),'median all / retrieved',t.change[truth].median(),t.change[truth&p].median())
  results.extend(zip(t.id,t.label,y))
 pd.DataFrame(results,columns=['id','label','ranking_score']).to_csv('probe_'+k+'.csv',index=False)
 aws=pd.read_csv('aws_windows.csv');aws['score']=scores[len(e):];aws.to_csv('aws_'+k+'.csv',index=False)
if sys.argv[1]=='prepare':inputs()
else:
 k=sys.argv[1]
 if not Path('extra_'+k+'.npy').exists():
  with torch.inference_mode():np.save('extra_'+k+'.npy',{'aves':aves,'orca':orca,'perch':perch}[k](np.load('additional.npy')))
 probe(k)

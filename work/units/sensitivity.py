from shapes import *
# Post hoc. Keep original prototypes and selection, change only scoring mask.
def dense(x):
 v=maps(x)
 if v is None or v[0].shape[1]<23:return np.zeros((1,864),'f')
 z=v[0];q=np.stack([z[:,j:j+23:2] for j in range(0,z.shape[1]-22,4)])
 return unit((q-q.mean(2,keepdims=True)).reshape(len(q),-1))
with threadpool_limits(limits=2):
 old=np.load('motion.npz');proto=old['proto'];xs,ps=getdata()
 w=list(map(dense,xs));f,_=scores(w,proto);r,_=scores(list(map(order,w)),proto);p,_=scores(list(map(dense,ps)),proto)
 meta=json.load(open('chosen.json'));k=meta['k']
 cutoff=np.quantile(r[train,k],.95)
 print('recalibrated training cutoff',cutoff)
 d=pd.read_csv(out/'predictions.csv').set_index('idx')
 for name,z in [('original_call',old['f']),('original_prior',old['p']),('dense_call',f),('dense_prior',p)]:
  print(name,'excluded',int((z[~train]==0).all(1).sum()))
 d['dense_hit']=(f[~train,k]>cutoff)&(f[~train,k]>r[~train,k])
 d['dense_margin']=f[~train,k]-r[~train,k];d['dense_prior']=p[~train,k];d['dense_score']=f[~train,k]
 print(d.groupby(['site','labels']).dense_hit.sum())
 print(d.groupby(['site','labels','date'])[['dense_margin','dense_prior','dense_score']].mean().groupby(level=[0,1]).mean())
 h=history();dv=DictVectorizer(sparse=False);dv.fit([h[i] for i in np.where(train)[0]])
 def scale(x):return np.clip((x-x[train].mean(0))/np.maximum(1e-9,x[train].std(0)),-5,5)
 base=np.c_[dv.transform(h),scale(np.log(np.array([np.std(x)+1e-12 for x in xs]))[:,None]),scale(old['stat'])/np.sqrt(18)]
 rng=np.random.default_rng(912)
 for name,z in [('check',old['f']),('dense',f),('backward',r),('before',p)]:
  X=np.c_[base,scale(z)/np.sqrt(48)]
  pred=LogisticRegression(C=.5,max_iter=2000).fit(X[train],a.switch.values[train]).predict_proba(X[~train])[:,1]
  if name=='check':assert np.allclose(pred,d.motifs);continue
  d[name]=pred
  g=((d.baseline-d.switch)**2-(pred-d.switch)**2).groupby(d.date).mean()
  print(name,roc_auc_score(d.switch,pred),g.mean(),np.quantile(rng.choice(g,(10000,len(g))).mean(1),[.025,.975]))
 d.to_csv(out/'sensitivity.csv')

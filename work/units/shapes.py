from obtain import *
from scipy import signal,ndimage
from sklearn.cluster import MiniBatchKMeans
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.feature_extraction import DictVectorizer
from threadpoolctl import threadpool_limits
import json,itertools
train=a.site.isin(['EP','LK']).values
assert not set(a.date[train])&set(a.date[~train])
def unit(v):return v/np.maximum(1e-9,np.linalg.norm(v,axis=-1,keepdims=True))
def history():
 raw=json.load(open('../switches/calls.json'));hist={}
 for site,day,f,events in raw:
  past=[];latest=-1
  for i,(s,e,k,h) in enumerate(events):
   bad=s<latest;latest=max(latest,e)
   if bad or not k or e<=s:past=[];continue
   if past and s-past[-1][1]>10:past=[]
   run=1
   for x in reversed(past):
    if x[2]!=k:break
    run+=1
   prev=past[-4:];labels=[x[2] for x in prev]+[k]
   hist[f,round(s,6),k]=dict(current=k,duration=np.log(e-s),have=int(bool(prev)),gap=np.log1p(s-prev[-1][1]) if prev else 0.,run=np.log(run),prior=prev[-1][2] if prev else '-',changes=sum(u!=v for u,v in zip(labels,labels[1:])),depth=len(prev))
   past.append((s,e,k))
 return [hist[r.file,round(r.start,6),r.current] for r in a.itertuples()]
def getdata():
 xs={};ps={}
 for f,g in a.groupby('file'):
  with np.load(cache/(f+'.npz')) as q:
   for i in g.index:xs[i]=q['x'+str(i)];ps[i]=q['p'+str(i)]
 assert len(set(hashlib.sha256(x.tobytes()).digest() for x in xs.values()))==len(a)
 return [xs[i] for i in a.index],[ps[i] for i in a.index]
def maps(x):
 if len(x)<640:return None
 z=signal.stft(x,16000,nperseg=320,noverlap=160,padded=False,boundary=None)[2][8:152]
 l=20*np.log10(abs(z)+1e-12)
 c=l-ndimage.uniform_filter1d(l,13,axis=0)
 v=ndimage.gaussian_filter(np.maximum(c-5,0),(1.15,.7))
 v=v.reshape(72,2,-1).mean(1)
 return v,l
def chunks(v):
 if v is None or v[0].shape[1]<23:return np.zeros((1,864),'f')
 z=v[0];q=np.stack([z[:,j:j+23:2] for j in range(0,z.shape[1]-22,4)])
 q-=q.mean(2,keepdims=True)
 w=q.reshape(len(q),-1);w[np.linalg.norm(w,axis=1)<12]=0
 return unit(w)
def order(w):return w.reshape(-1,72,12)[:,:,::-1].reshape(-1,864)
def scores(w,proto):
 lengths=list(map(len,w));off=np.cumsum([0]+lengths);mat=np.vstack(w)@proto.T
 u=np.maximum.reduceat(mat,off[:-1],axis=0)
 pos=np.stack([m.argmax(0) for m in np.split(mat,off[1:-1])])
 return u,pos
def main():
 xs,ps=getdata();m=list(map(maps,xs));w=list(map(chunks,m))
 fw=np.vstack([w[i] for i in np.where(train)[0]])
 fw=fw[np.linalg.norm(fw,axis=1)>.5]
 km=MiniBatchKMeans(n_clusters=48,batch_size=512,n_init=3,max_iter=150,random_state=727).fit(fw)
 proto=unit(km.cluster_centers_)
 f,pos=scores(w,proto);r,_=scores([order(v) for v in w],proto);p,_=scores([chunks(maps(y)) for y in ps],proto)
 equal,_=scores([chunks((v[0][:,:39],)) for v in m],proto)
 equalr,_=scores([order(chunks((v[0][:,:39],))) for v in m],proto)
 stat=np.stack([v[1].mean(1).reshape(18,8).mean(1) for v in m]);stat-=stat.mean(1,keepdims=True)
 whole=np.stack([unit((signal.resample(v[0],12,axis=1)-v[0].mean(1,keepdims=True)).ravel()) for v in m])
 whole=PCA(48,random_state=34).fit(whole[train]).transform(whole)
 np.savez('motion.npz',f=f,r=r,p=p,pos=pos,proto=proto,equal=equal,equalr=equalr,whole=whole,stat=stat)
 def bydate(label):
  ix=np.flatnonzero(train&(a.current.values==label))
  return pd.DataFrame(f[ix]-r[ix]).groupby(a.date.values[ix]).mean().mean().values
 choices=[]
 for pair in itertools.combinations(['S01','S04','S10'],2):
  score=np.minimum(*map(bydate,pair));choices.append((float(score.max()),pair,int(score.argmax())))
 score,pair,k=max(choices)
 cutoff=float(np.quantile(r[train,k],.95))
 print('Training choices',choices,'selected',pair,k,'cutoff',cutoff,flush=True)
 json.dump(dict(pair=pair,k=k,cutoff=cutoff),open('chosen.json','w'))
 v=a.copy();v['position']=pos[:,k]*.04;v['forward']=f[:,k];v['reverse']=r[:,k];v['prior_score']=p[:,k];v['delta']=v.forward-v.reverse
 v['hit']=(v.forward>cutoff)&(v.delta>0);v['equal_delta']=equal[:,k]-equalr[:,k]
 v['labels']=np.where(v.current.isin(pair),v.current,'other')
 v.to_csv(out/'matches.csv',index_label='idx')
 def agg(g):
  b=g.groupby('date');return pd.Series(dict(n=len(g),dates=g.date.nunique(),hits=g.hit.sum(),days=g[g.hit].date.nunique(),margin=b.delta.mean().mean(),prior=b.forward.mean().mean()-b.prior_score.mean().mean(),equal=b.equal_delta.mean().mean()))
 print(v.groupby(['site','labels']).apply(agg).round(4))
 rng=np.random.default_rng(731)
 def ci(z):
  z=np.asarray(z);return np.quantile(rng.choice(z,(10000,len(z))).mean(1),[.025,.975])
 u=v[(~train)&v.current.isin(pair)].groupby('date').delta.mean();print('paired delta',u.mean(),ci(u))
 h=history();dv=DictVectorizer(sparse=False);dv.fit([h[i] for i in np.where(train)[0]])
 def scale(x):
  return np.clip((x-x[train].mean(0))/np.maximum(x[train].std(0),1e-6),-5,5)
 lev=np.log(np.array([np.std(x)+1e-12 for x in xs]))[:,None]
 base=np.c_[dv.transform(h),scale(lev),scale(stat)/np.sqrt(18)]
 y=a.switch.values;test=v[~train].copy()
 for name,z in [('baseline',None),('motifs',f),('reverse_control',r),('prior_control',p),('whole_shape',whole)]:
  X=base if z is None else np.c_[base,scale(z)/np.sqrt(z.shape[1])]
  model=LogisticRegression(C=.5,max_iter=2000).fit(X[train],y[train]);pred=model.predict_proba(X[~train])[:,1]
  test[name]=pred
  loss=(pred-test.switch)**2
  gain=(test.baseline-test.switch)**2-loss
  g=gain.groupby(test.date).mean()
  print(name,round(roc_auc_score(test.switch,pred),4),round(loss.mean(),6),g.mean(),ci(g),gain.groupby([test.site,test.date]).mean().groupby(level=0).mean().to_dict())
 test.to_csv(out/'predictions.csv',index_label='idx')
if __name__=='__main__':
 with threadpool_limits(limits=2):main()

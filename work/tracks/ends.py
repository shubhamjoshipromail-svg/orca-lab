from triplemeasure import *
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score
def normalize(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
g=groups();dates=np.array([d for s,d,f,k,a in g]);sites=np.array([s for s,d,f,k,a in g])
X=[];Y=[];S=[];Z=[];controls=[]
for site,d,f,k,a in g:
 z=[]
 for r in a:
  h=features(site,f,*r)[0].ravel();z.append(h)
  if k in ['S01','S04']:X.append(h);Y.append(k=='S01');S.append(site)
 Z.append(normalize(z[0])-normalize(z[-1]))
 controls.append([np.log((a[0][2]-a[0][1])/(a[-1][2]-a[-1][1])),np.log(np.std(clip(site,f,*a[0]))/np.std(clip(site,f,*a[-1])))])
Z=np.stack(Z);X=normalize(np.array(X));Y=np.array(Y);S=np.array(S);C=np.array(controls)
dt,di=np.unique(dates,return_inverse=True);weights=1/np.bincount(di)[di]/len(dt)
for s in sorted(set(S)):
 m=S==s;templates=np.array([normalize(X[(S!=s)&(Y==y)].mean(0)) for y in [False,True]])
 pr=(X[m]@templates.T).argmax(1)
 print('control',s,m.sum(),balanced_accuracy_score(Y[m],pr))
def scores(v,sign):
 # For high-dimensional features project onto exact row span via a Gram factor.
 result=np.zeros(len(g))
 for s in np.unique(sites):
  m=sites!=s;w=v[m]*sign[m,None]
  model=LogisticRegression(fit_intercept=False,C=1,tol=1e-10).fit(np.r_[w,-w],np.r_[np.ones(len(w)),np.zeros(len(w))])
  result[~m]=model.decision_function(v[~m])*sign[~m]
 return result
def acc(v):return np.dot(weights,(v>0)+.5*(v==0))
e,B=np.linalg.eigh(Z@Z.T);V=B*np.sqrt(np.maximum(e,0))
ans=scores(V,np.ones(len(g)));diff=abs(ans-scores(Z,np.ones(len(g))));print("max margin difference",max(diff));assert max(diff)<1e-5
ctrl=scores(C,np.ones(len(g)))
for lab,v in [('motion',ans),('duration and level',ctrl)]:
 print(lab,acc(v),sum(v>0),[(s,sum(v[sites==s]>0),sum(sites==s)) for s in sorted(set(sites))],flush=True)
pd.DataFrame([[s,d,f,k,a[0][1],a[-1][1],len(a),ans[i],ctrl[i],*C[i]] for i,(s,d,f,k,a) in enumerate(g)],columns='site date file type start last length motion_margin control_margin log_duration_ratio log_level_ratio'.split()).to_csv(O/'endpoints.csv',index=False)
rng=np.random.default_rng(7265)
sim=np.array([acc(scores(V,rng.choice([-1,1],len(dt))[di])) for _ in range(1999)])
print('p',((sim>=acc(ans)-1e-10).sum()+1)/2000)

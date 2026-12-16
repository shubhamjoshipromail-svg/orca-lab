import numpy as np,pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import classification_report
from pathlib import Path
O=Path('../../outputs/OrcaLab/chorus')
d=pd.read_csv(O/'audited.csv',keep_default_na=False).set_index('id')
z=np.load('features.npz');a=np.load(O/'events.npz')
x=pd.DataFrame(a['vectors'],index=a['id']).loc[z['ids']].values
m=d.loc[z['ids']].copy();fit=m.role=='fit'
X=np.c_[x,z['features']]
clf=make_pipeline(StandardScaler(),LogisticRegression(C=.02,class_weight='balanced',max_iter=1500)).fit(X[fit],m.truth[fit])
m['fusion']=clf.predict(X);m['fusion_score']=clf.predict_proba(X).max(1)
np.savez(O/'fusion.npz',mu=clf[0].mean_,sd=clf[0].scale_,classes=clf.classes_,weights=clf[1].coef_,bias=clf[1].intercept_)
for role in ['test','external']:
 g=m[m.role==role];print(role,classification_report(g.truth,g.fusion,digits=3));print(pd.crosstab(g.truth,g.fusion))
m[~fit].to_csv(O/'comparison.csv')

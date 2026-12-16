import pandas as pd, joblib
from sklearn.ensemble import ExtraTreesClassifier
d=pd.read_csv('reference.csv')
train=~d['0'].isin(['RB','61'])
m=ExtraTreesClassifier(n_estimators=200,min_samples_leaf=4,class_weight='balanced',random_state=43)
m.fit(d.loc[train].iloc[:,3:].values,d.loc[train,'2'])
joblib.dump(m,'shape.pkl')
import numpy as np
d=pd.read_csv('temporal.csv');X=np.load('temporal.npy')
m=ExtraTreesClassifier(n_estimators=320,min_samples_leaf=4,class_weight='balanced',random_state=42,n_jobs=3)
m.fit(X[d.train],d.condition[d.train]=='added')
joblib.dump(m,'temporal.pkl')

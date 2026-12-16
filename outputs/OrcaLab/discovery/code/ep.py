from contrast import *
d=pd.read_csv('external.csv');vals=[]
for r in d.itertuples():
 x,s=sf.read(f'audio/{r.id}.wav')
 vals.append(measure(x,s)+[measure(x,s,k)[0] for k in [-.08,.08]])
d[['change','early_low','late_low','early_high','late_high','minus80','plus80']]=vals
d['upper']=d.late_high-d.early_high;d['lower']=d.late_low-d.early_low
d.to_csv('EP_effects.csv',index=False)
print(d.groupby('label').change.describe())
g=d.groupby(['label','date']).agg(n=('id','size'),positive=('change',lambda x:(x>0).sum()),delta=('change','median'),upper=('upper','median'),lower=('lower','median'),minus80=('minus80','median'),plus80=('plus80','median'))
print(g.round(2));print('edge',d.edge.sum())
g.to_csv('external_dates.csv')

from evaluate import *
import glob
p=pd.read_csv(out/'seconds.csv');v=pd.read_csv(out/'strict.csv')
p['strict']=v.hit
p['flag']=p.hb>=.5
p['localized']=p.azimuth.notna()
for name,g in [('original',p),('strict',v)]:
 links=g[g.hit].groupby(['id','track']).size()
 print(name,len(links),sum(links>=2),links[links>=2].to_dict())
print(p.groupby('id')[['localized','tone','hit','flag','strict']].sum())
print('totals',p[['localized','tone','hit','flag','strict']].sum())
print(v[v.hit].groupby('id').azimuth.agg(['min','max']))
injections=pd.concat([pd.read_csv(f) for f in glob.glob('inject*.csv')])
injections.to_csv(out/'injections.csv',index=False)

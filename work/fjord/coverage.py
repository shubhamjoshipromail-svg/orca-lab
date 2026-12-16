from events import *
scores=pd.read_csv(out/'scores.csv') if (out/'scores.csv').stat().st_size>2 else pd.DataFrame(columns=['i','t','group','who'])
s=pd.read_csv(out/'screen.csv')
coverage=[]
for i in groups['primary']+groups['mixed']:
 g=scores[scores.i==i];flags=set(s[(s.id==i)&(s.status!='unflagged')].second)
 clean=[t for t in g.t if not flags.intersection(range(t+1,t+11))]
 coverage.append(dict(id=i,group='primary' if i in groups['primary'] else 'mixed',n=len(g),no_veto_10s=len(clean),other_returns=int(g.who.isin(['known','recent']).sum()),no_veto_returns=int(g[g.t.isin(clean)].who.isin(['known','recent']).sum())))
df=pd.DataFrame(coverage);df.to_csv(out/'coverage.csv',index=False);print(df)
for group,d in df.groupby('group'):
 assert len({catalog[i][2][:10] for i in d.id})==len(d)
 n=(d.other_returns>=10).sum()
 print(group,'days with ten other returns',n,'gate',n>=5)
 if n<5:print('INCONCLUSIVE')

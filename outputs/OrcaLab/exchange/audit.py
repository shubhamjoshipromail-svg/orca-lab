import pandas as pd,requests,json,hashlib
from pathlib import Path
from fetch import root
z=pd.read_csv('measurements.csv')
a=pd.read_csv('lk.csv')
w=z[z['mode']=='raw'].copy()
w['note']=w.id.map(lambda x:a.iloc[int(x[2:])].comments)
w['strict']=w.isolated&~w.note.str.contains('overlap|multiple|2 calls|click|whistl',case=False,na=False)
for m in ['mix','gap','bright','dark']:
 w[m]=w.id.map(z[z['mode']==m].set_index('id').onlyL)
w.to_csv('audit.csv',index=False)
s=w[w.label=='S03']
for v in [s,s[s.strict],s[s.onlyL],s[s.onlyL&s.strict]]:
 print(v.groupby('date').agg({'onlyL':['size','sum'],'mix':['count','sum'],'gap':'sum','bright':'sum','dark':'sum'}))
print(w[w.strict & (w.label=='S01')].sort_values('lscore',ascending=False)[['id','lhit','hhit','note']].head())
print(s[s.strict&s.onlyL][['id','mix','note']])
print(w[w.label=='S01'].groupby('strict').positive.agg(['size','sum']))
print(w.groupby('label').file.nunique())
print(s[s.onlyL].file.value_counts())
with open('source.sha256','w') as out:
 for f in sorted(root.glob('*.wav')):print(hashlib.sha256(f.read_bytes()).hexdigest(),f,sep='  ',file=out)

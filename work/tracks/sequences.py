import pandas as pd,numpy as np,json
from pathlib import Path
root=Path('../../outputs/OrcaLab')
d=pd.read_csv(root/'discovery/observations.csv')
ref={(r.url.split('/')[-1],round(r.start,3),r.label):r.id for r in d.itertuples()}
def sequences():
 for site,date,f,a in json.load(open('../switches/calls.json')):
  if site=='EP' and not Path('../flac',f).exists():continue
  if site=='LK' and not Path('../lime',f).exists():continue
  chain=[];last=-1
  for i,(s,e,k,h) in enumerate(a):
   uid=ref.get((f,round(s,3),k)) if site in ('BP','RB') else str(i)
   if s<last or not uid or not k or not .4<e-s<2 or (i+1<len(a) and a[i+1][0]<e):
    chain=[];last=max(last,e);continue
   if chain and (s-last>10 or k!=chain[-1][3]):chain=[]
   chain.append((uid,s,e,k));last=e
   if len(chain)>=3:yield site,date,f,k,list(chain[-3:])
if __name__=='__main__':
 a=pd.DataFrame(sequences(),columns=['site','date','file','type','triple']);print(a.groupby(['site','type']).date.agg(['size','nunique']));print(a.groupby(['site','date']).size())

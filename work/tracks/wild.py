from veto import *
d=pd.read_csv(out.parent/'tracks/seconds.csv')
rows=[]
for i in ids:
 x,p=load(i)
 for r in pd.read_csv(f'pair{i}.csv').itertuples():
  if r.shift:continue
  t=r.t;z=x[t*fs:(t+2)*fs];hits=solutions(z,p[t+1])
  a,b=hits[r.a],hits[r.b]
  sc=echo(z,a,b)
  hb=d[(d.id==i)&(d.second==t+1)].hb.iloc[0]
  rows.append([i,t,a['az'],b['az'],r.separation,a['frames'],b['frames'],r.similarity,sc,hb,sc<6 and r.similarity<.5 and r.separation>=30 and r.minframes>=8 and hb<.5])
  if i==65 and t in [90,133]:
   for j,h in enumerate([a,b]):
    y=h['beam'];sf.write(out/f'{i}-{t}-{j}.wav',.9*y/max(abs(y)),fs)
w=pd.DataFrame(rows,columns='id t bearing1 bearing2 separation moving1 moving2 correlation echo song passed'.split())
print(w.round(2).to_string(index=False));w.to_csv(out/'pairs.csv',index=False)

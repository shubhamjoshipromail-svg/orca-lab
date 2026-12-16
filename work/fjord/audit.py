import csv,collections,json,hashlib
from pathlib import Path
p=Path('../../outputs/OrcaLab')
def read(f):return list(csv.DictReader(open(p/f)))
for f,key in [('chorus/labels.csv','day'),('forecast/predictions.csv','dep')]:
 rows=read(f)
 print(f,len(rows),'role counts',dict(collections.Counter(r['role'] for r in rows)))
 for k in [key,'file','sha']:
  d=collections.defaultdict(set)
  for r in rows:d[r[k]].add(r['role'])
  print(k,'shared across roles',sum(len(v)>1 for v in d.values()),'of',len(d),'distinct')
 if key=='dep':print('last >= origin',sum(float(r['last'])>=float(r['t']) for r in rows))
r={a['id']:a['truth'] for a in read('chorus/forecast.csv')};print('chorus targets by id',collections.Counter(r.values()))
m=read('units/matches.csv')
for key in ['file','date']:
 a,b=[{r[key] for r in m if (r['site'] in ('EP','LK'))==v} for v in [True,False]]
 print('units train/test',key,len(a),len(b),'intersection',len(a&b))
def ids(file):return {(r['file'],round(float(r['end']),3)) for r in read(file)}
a=ids('units/predictions.csv')
for f in ['switches/predictions.csv','exchange/measurements.csv','cadence/timing.csv']:
 print(f,'previously used unit test origins (file + end rounded to ms)',len(a&ids(f)),'/',len(a))
cat=json.load(open('catalog.json'))
for i in [3,9,12,23,31,65,85,10,11,30,17,58,60,61,39,44,57]:
 r=cat[i];print(i,r[2][:10],'humpback mentions in',','.join(str(j) for j,t in enumerate(r) if 'humpback' in t.lower()) or 'no fields')

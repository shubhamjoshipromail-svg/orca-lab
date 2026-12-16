import glob,csv,collections,os,re,json,pathlib
from pathlib import Path
fs={os.path.basename(f) for f in glob.glob('../flac/*')}
known={f.split('_')[1][:8] for f in fs}
a=collections.defaultdict(list)
def record(f,s,t,k,c):
 k=k.strip()
 truth='call' if re.fullmatch('S[0-9]+[iv]*',k) else 'whistle' if k in ('W','whistle') else 'click' if k in ('CK','BZ','EL','buzz') else ''
 if c.lower() not in ('h','high','medium','m'):truth=''
 a[f].append([float(s),float(t),k,truth])
for file in sorted(glob.glob('../sim/*.txt')):
 for r in csv.DictReader(open(file,encoding='latin1'),delimiter='\t'):
  if r.get('Begin File'):record(r['Begin File'],r['Begin Time (s)'],r['End Time (s)'],r.get('Call Type') or '',r.get('Confidence') or '')
for r in csv.DictReader(open('../lk.csv')):
 if Path('../lime',r['filename']).exists():record(r['filename'],r['start'],r['end'],r['call_type'] or r['signal_type'],r['confidence'])
data={}
for f,ann in sorted(a.items()):
 day=f.split('_')[1][:8];role='external' if f.startswith('LK') else 'fit' if day in known else 'test'
 if not any(x[3] for x in ann):continue
 data[f]=dict(day=day,role=role,events=sorted(ann))
print(len(data),known)
for role in ('fit','test','external'):
 g=[r for r in data.values() if r['role']==role];print(role,len(g),len({r['day'] for r in g}),collections.Counter(x[3] for r in g for x in r['events']))
json.dump(data,open('events.json','w'))

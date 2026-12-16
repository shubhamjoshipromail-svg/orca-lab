from judge import *
from forecast import estimate
import ast
# Reject additional imports, dynamic loading and filesystem calls in prediction script
tree=ast.parse(Path('forecast.py').read_text())
for a in ast.walk(tree):
 if isinstance(a,ast.ImportFrom):assert a.module=='collections'
 if isinstance(a,ast.Import):assert {n.name for n in a.names}<= {'json','sys'}
 if isinstance(a,ast.Call) and isinstance(a.func,ast.Name):assert a.func.id not in {'eval','exec','open','compile','__import__'}
def check():
 dev=prepare(groups['train'])[0];origins=[e for e in dev if e['onset'] and e['t']<=169]
 train=[(features(e),outcome(e,[a for a in dev if a['onset']])[0]) for e in origins]
 for e in origins:
  x=features(e)
  assert x==features({**e,'i':-1,'t':999,'key':9,'who':'none','outcome':'foo','bearing':0})
  assert estimate(train,x)==estimate(train[::-1],x)
  for d in estimate(train,x).values():
   for p in d.values():assert abs(sum(p.values())-1)<1e-10
 start=dict(i=7,t=5,key=1,others=[3,2])
 for k,expected in [(1,'same'),(3,'recent'),(2,'known'),(4,'unresolved')]:
  for dt in [1,2,4,5,10,11]:
   y,_=outcome(start,[dict(i=8,t=7,key=1,hz=5000),dict(i=7,t=5+dt,key=k,hz=2000)])
   assert y['who']==(expected if 2<=dt<=10 else 'none')
   assert y['when']==('2-4' if 2<=dt<=4 else '5-10' if 5<=dt<=10 else 'none')
 print('PASS. Development origins',len(train),'outcomes',collections.Counter(y['who'] for x,y in train))
 print('PASS. Label, ID and timestamp injection invariance, order invariance, probability sums, horizon and source mapping.')
check()

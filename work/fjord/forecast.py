from collections import Counter
classes={'who':['same','recent','known','unresolved','none'],'when':['2-4','5-10','none'],'what':['low','high','none']}
def features(e):
 return {'other':bool(e['others']),'current':int(e['hz']>=3000),'previous':int(e['prior']>=3000)}
def estimate(train,x):
 eligible=[(a,b) for a,b in train if a['other']==x['other']]
 result={}
 for target,keys in classes.items():
  counts=Counter(y[target] for a,y in eligible)
  base={k:(counts[k]+1)/(len(eligible)+len(keys)) for k in keys}
  result[target]={'base':base}
  for v in ['current','previous']:
   c=Counter(y[target] for a,y in eligible if a[v]==x[v])
   result[target][v]={k:(c[k]+10*base[k])/(sum(c.values())+10) for k in keys}
 return result
if __name__=='__main__':
 import json,sys
 bundle=json.load(sys.stdin)
 assert all(set(x)=={'other','current','previous'} for x in bundle['queries'])
 json.dump([estimate(bundle['train'],x) for x in bundle['queries']],sys.stdout,sort_keys=True,allow_nan=False)

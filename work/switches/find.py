import requests,json
base='https://www.research-collection.ethz.ch/server/api/core/items/739eef7d-d786-4ec5-a8d8-ff3fe2927121'
j=requests.get(base).json();json.dump(j,open('eth.json','w'))
for k,v in j['metadata'].items():
 if 'https' in str(v) or 'doi' in k or 'access' in k or 'rights' in k: print(k,[r['value'][:250] for r in v])
print(requests.get(base+'/bundles').text[:500])

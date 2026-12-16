import requests,json
from pathlib import Path
base='https://www.research-collection.ethz.ch/server/api/'
def get(u):
 r=requests.get(u,timeout=20);r.raise_for_status();return r.json()
def link(a,k):return a['_links'][k]['href']
ids=get(base+'versioning/versionhistories/350447/versions')['_embedded']['versions']
results=[]
for v in ids:
 a=get(link(v,'item'));d=dict(version=v['version'],id=a['uuid'],status=get(link(a,'accessStatus'))['status'],bundles=get(link(a,'bundles'))['page']['totalElements'])
 print(d);results.append(d)
Path('access.json').write_text(json.dumps(results,indent=2))

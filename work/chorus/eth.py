import json,requests,sys
base='https://www.research-collection.ethz.ch/server/api/core/'
id=sys.argv[1] if len(sys.argv)>1 else json.load(open('eth.json'))['uuid']
b=requests.get(base+'items/'+id+'/bundles').json()['_embedded']['bundles']
for item in b:
 print(item['name'],item['uuid'])
 if item['name']=='ORIGINAL':
  j=requests.get(base+'bundles/'+item['uuid']+'/bitstreams?size=500').json()
  a=j['_embedded']['bitstreams'];print(j['page']);json.dump(a,open('streams.json','w'));print([(x['name'],x['sizeBytes']) for x in a[:8]])

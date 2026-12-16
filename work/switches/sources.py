import requests,json
base='https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o'
pref='dclde/2027/dclde_2027_killer_whales/'
def get(p):
 j=requests.get(base,params={'prefix':pref+p,'delimiter':'/'}).json()
 return [x[len(pref):] for x in j.get('prefixes',[])],[i['name'][len(pref):] for i in j.get('items',[])]
if __name__=='__main__':
 for p in get('')[0]:
  a,b=get(p+'annotations/'); print(p,a[:3],len(b),[x.split('/')[-1] for x in b[:10]])

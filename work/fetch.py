import requests,sys
j=requests.get('https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o',params={'prefix':'dclde/2027/'+sys.argv[1]}).json()
import json;json.dump(j,open('files.json','w'));print(len(j['items']),[i['name'] for i in j['items'][:3]])

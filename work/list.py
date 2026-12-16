import requests,sys
j=requests.get('https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o',params={'prefix':'dclde/2027/'+sys.argv[1],'delimiter':'/'}).json()
print(j.get('prefixes'),[i['name'] for i in j.get('items',[])][:6],j.get('error'))

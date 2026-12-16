import requests,sys,xml.etree.ElementTree as E
for p in sys.argv[1:]:
 t=E.fromstring(requests.get('https://acoustic-sandbox.s3.amazonaws.com/',params={'prefix':p,'delimiter':'/'}).content)
 for a in t.findall('{*}CommonPrefixes')[:25]:print(a[0].text)
 for a in t.findall('{*}Contents')[:10]:print(a[0].text,a.find('{*}Size').text)

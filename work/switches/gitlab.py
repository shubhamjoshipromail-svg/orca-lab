import requests,json
url='https://gitlab.switch.ch/api/v4/'
def gl(p):return requests.get(url+p,timeout=15).json()
j=gl('projects?search=whalesonic')[0];print(j['id'],j['namespace'],j['description'])
for g in ['cetacean-communication','cetacean-communication%2Fexpeditions']:
 a=gl('groups/'+g+'/projects?include_subgroups=true')
 if isinstance(a,list):print([(i['id'],i['path_with_namespace']) for i in a])
 else:print(a)
print([x['path'] for x in gl('projects/'+str(j['id'])+'/repository/tree')])

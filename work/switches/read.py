import requests,concurrent.futures as cf
def read(n):
 u=f'https://gitlab.switch.ch/api/v4/projects/{n}/repository/files/README.md/raw?ref=HEAD'
 r=requests.get(u);open(str(n)+'.md','w').write(r.text);print(n,r.text[:310])
with cf.ThreadPoolExecutor(5) as pool:list(pool.map(read,[12824,12823,11836,2770,12797]))

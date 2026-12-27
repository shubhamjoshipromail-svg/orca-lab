"""Use annotated ranges only, preserving the original Lime Kiln sample boundaries."""
import pandas as pd,requests,struct,sys,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
cache=Path(sys.argv[1])
cache.mkdir(parents=True,exist_ok=True)
lk=pd.read_csv('../../work/lk.csv')
lk=lk[lk.call_type.isin(['S01','S04'])&lk.confidence.str.lower().isin(['high','h'])]
base='https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2027/dclde_2027_killer_whales/smru/audio/lime-kiln/'
def get(item):
    f,g=item
    assert Path(f).name==f
    def read(a,b):
        response=requests.get(base+f,headers={'Range':f'bytes={a}-{b-1}'},timeout=60)
        response.raise_for_status()
        assert response.status_code==206 and response.headers['Content-Range'].startswith(f'bytes {a}-')
        return response.content
    header=read(0,44)
    assert header[36:40]==b'data' and struct.unpack_from('<HHIIHH',header,20)==(1,1,250000,500000,2,16)
    length=struct.unpack_from('<I',header,40)[0]
    out=[]
    for i,r in g.iterrows():
        a,b=[round(float(v)*250000)*2 for v in (r.start,r.end)]
        if a<0 or b>length or b<=a:continue
        path=cache/f'{i}.pcm'
        x=path.read_bytes() if path.exists() else read(44+a,44+b)
        assert len(x)==b-a
        path.write_bytes(x)
        out.append([i,f,r.path[:8],r.call_type,hashlib.sha256(x).hexdigest()])
    return out
with ThreadPoolExecutor(6) as pool:
    result=sum(pool.map(get,lk.groupby('filename')),[])
print(len(result),len(lk),len(set(r[1] for r in result)))
pd.DataFrame(result,columns=['id','file','date','label','sha256']).to_csv('lime.csv',index=False)

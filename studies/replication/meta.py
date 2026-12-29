import pandas as pd,numpy as np,requests,io,soundfile as sf,sys
from pathlib import Path
base='https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2027/dclde_2027_killer_whales/'
paths={'Cpe_Elz':'scripps/audio/ce','Quin_Can':'scripps/audio/qc','BarkleyCanyon':'onc/audio/barkleycanyon','HaroStraitNorth':'vfpa/audio/vfpa-harostrait-nb','HaroStraitSouth':'vfpa/audio/vfpa-harostrait-sb','NorthBc':'dfo_crp/audio/northbc','WVanIsl':'dfo_crp/audio/wvanisl'}
blocked=set(pd.read_csv('../ssl2/training.csv').day)
exclude=set(pd.read_csv('../swaps/queries.csv').file)|set(pd.read_csv('../swaps/donors.csv').file)
def select(p):
 d=pd.read_csv(p,low_memory=False)
 d=d[d.Dataset.isin(paths)]
 rows=[]
 for f,g in d.groupby('Soundfile'):
    site=g.Dataset.iloc[0]
    sp='HW' if site in ['NorthBc','WVanIsl'] else 'KW'
    if f in exclude or not g.FileOk.all() or (sp=='HW' and g.KW.eq(1).any()) or set(g.UTC.str[:10])&blocked:continue
    ranges=[];on=[]
    for r in g.sort_values('FileBeginSec').itertuples():
        a,b=r.FileBeginSec,r.FileEndSec
        ranges.append((a,b))
        if len(on)==4 or r.ClassSpecies!=sp or (sp=='KW' and r.KW_certain!=1) or not 1.2<=b-a<=4 or (on and a<on[-1][1]+1):continue
        on.append((a,b))
    if len(on)==4:
        day=g.UTC.min()[:10]
        rows.append((site,sp,day,f,on,ranges))
 return pd.DataFrame(rows,columns=['site','sp','date','file','on','ranges'])
if __name__=='__main__':
 a=select(sys.argv[1]);print(a.groupby('site').date.nunique(),flush=True)
 for site,g in a.groupby('site'):
    r=g.iloc[0];url=base+paths[site]+'/'+r.file
    u=requests.get(url,headers={'Range':'bytes=0-65535'},timeout=20)
    try:
        s=sf.SoundFile(io.BytesIO(u.content));print(site,r.file,u.status_code,s.samplerate,s.channels,s.subtype,u.headers.get('Content-Range'),r.on[0],r.on[-1],flush=True)
    except:print(u.status_code,url)

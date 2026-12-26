"""Acquire UAF clips without running a model. Each file contributes up to 6 marked sounds."""
import csv, hashlib, io, struct, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import requests,openpyxl
BASE='https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2027/dclde_2027_killer_whales/uaf/'
root=Path(sys.argv[1])
root.mkdir(parents=True,exist_ok=True)
def fetch(key,window=None):
    for i in range(4):
        try:
            h={} if window is None else {'Range':'bytes=%s-%s'%window}
            with requests.get(BASE+key,headers=h,timeout=45,stream=True) as r:
                r.raise_for_status()
                if window and (r.status_code!=206 or not r.headers['Content-Range'].startswith('bytes %s-'%window[0])):
                    raise ValueError(key)
                return r.content
        except Exception:
            if i==3:raise
            time.sleep(i+1)
def extract(row):
    f,eco,pop,site,dt=row
    assert Path(f).name==f
    f=f.replace(".Table.1.selections.txt",".wav")
    audio='audio/'+site.lower()+'/'+f
    tab='annotations/'+dict(OKW='offshore').get(pop,pop.lower())+'_selection_tables/'+f[:-4]+'.Table.1.selections.txt'
    try:
        if f=="20200627_0387.wav": tab=tab.replace("Table.1","Table1")
        data=fetch(tab).decode('utf-8-sig')
        calls=list(csv.DictReader(io.StringIO(data),delimiter='\t'))
        header=fetch(audio,(0,65535))
        fmt,ch,sr,_,step,bits=struct.unpack_from('<HHIIHH',header,header.index(b'fmt ')+8)
        start=header.index(b'data')+8
        assert fmt==1 and ch>=1 and bits in [16,24,32]
        chosen=[]
        for r in calls:
            a,b=float(r['Begin Time (s)']),float(r['End Time (s)'])
            if .4<=b-a<=4 and (not chosen or a>chosen[-1][1]+1):
                chosen.append((a,b))
            if len(chosen)==6: break
        out=[]
        for j,(a,b) in enumerate(chosen):
            path=root/(f+'.'+str(j)+'.pcm')
            lo,hi=round(a*sr),round(b*sr)
            raw=path.read_bytes() if path.exists() else fetch(audio,(start+lo*step,start+hi*step-1))
            assert len(raw)==(hi-lo)*step
            path.write_bytes(raw)
            out.append([f,site,dt.date(),pop,j,a,b,sr,bits,ch,hashlib.sha256(raw).hexdigest()])
        if not out:print('no eligible sounds',f,flush=True)
        return out
    except Exception as e:
        print(f,repr(e),flush=True)
        return []
rows=list(openpyxl.load_workbook(io.BytesIO(fetch('annotations/sar_selection_tables/Myers_DCLDE_2026_files.xlsx'))).active.values)[1:]
with ThreadPoolExecutor(10) as pool:
    clips=sum(pool.map(extract,rows),[])
print(len(clips),len(set(x[0] for x in clips)),len(set(x[2] for x in clips)),len(set(x[-1] for x in clips)))
assert len(set(x[0] for x in clips))==len(rows)
assert len(set(x[-1] for x in clips))==len(clips)
if Path('reserve.csv').exists():
    with open('reserve.csv') as f:
        assert list(csv.reader(f))[1:]==[[str(x) for x in row] for row in clips]
    print('Reserve matches published manifest')
    sys.exit(0)
with open('reserve.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['file','site','utc_date','population','clip','start','end','sr','bits','channels','sha256'])
    w.writerows(clips)

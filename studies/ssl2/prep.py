"""Stream Canadian DFO detections. Keep only fixed size quantized spectra."""
import numpy as np
from scipy.signal import resample_poly

def spectrum(x):
    x=x.astype('f')
    x=x-x.mean()
    x/=max(float(np.sqrt((x*x).mean())),1e-9)
    a=np.lib.stride_tricks.sliding_window_view(x,512)[::192]
    p=np.abs(np.fft.rfft(a*np.hanning(512),axis=1)[:,8:200])**2
    p=p.reshape(48,48,4).mean(2)
    z=10*np.log10(p+1e-9)
    return np.clip(np.rint((z-z.max()+80)*3),0,240).astype('uint8').T

if __name__=='__main__':
    import csv,io,sys,requests,hashlib,base64,datetime,collections,time
    from concurrent.futures import ThreadPoolExecutor
    from pathlib import Path
    import soundfile as sf
    from threadpoolctl import threadpool_limits
    threadpool_limits(1)
    root=Path(sys.argv[1])
    root.mkdir(exist_ok=True,parents=True)
    url='https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2027/dclde_2027_killer_whales/'
    path=root/'index.csv'
    if not path.exists():
        r=requests.get(url+'Annotations.csv',timeout=120)
        r.raise_for_status()
        path.write_bytes(r.content)
    blocked=set()
    for f in ['queries','donors']:
        for r in csv.DictReader(open('../swaps/'+f+'.csv')):
            day=datetime.datetime.strptime(r['date'],'%Y%m%d').date()
            blocked.update(str(day+datetime.timedelta(days=j)) for j in range(-7,8))
    groups=collections.defaultdict(list)
    for r in csv.DictReader(path.open()):
        if r['Provider']=='DFO_CRP' and r['FileOk']=='TRUE' and r['KW_certain']==r['KW']=='1':
            groups[r['Soundfile']].append(r)
    def process(item):
        f,g=item
        if any(r['UTC'][:10] in blocked for r in g):return []
        cache=root/(f+'.npz')
        if cache.exists():
            with np.load(cache) as data:return list(zip(data['meta'].tolist(),data['x']))
        source='dfo_crp/audio/'+g[0]['Dataset'].lower()+'/'+f
        for k in range(3):
            try:
                a=requests.get(url+source,timeout=70)
                a.raise_for_status()
                assert base64.b64encode(hashlib.md5(a.content).digest()).decode() in a.headers['x-goog-hash']
                x,s=sf.read(io.BytesIO(a.content),always_2d=True,dtype='float32')
                break
            except Exception as e:
                if k==2:
                    print('FAIL',f,str(e)[:100],flush=True)
                    return []
                time.sleep(1+k)
        rows=[]
        for r in sorted(g,key=lambda r:float(r['FileBeginSec'])):
            mid=.5*(float(r['FileBeginSec'])+float(r['FileEndSec']))
            if not np.isfinite(mid):continue
            lo=round((mid-.3)*s)
            hi=lo+round(.6*s)
            if lo<0 or hi>len(x) or (rows and lo<int(rows[-1][0][3])):continue
            clip=resample_poly(x[lo:hi,0],16000,s)[:9600]
            if len(clip)!=9600 or np.std(clip)<1e-9:continue
            rows.append(([source,r['UTC'][:10],lo,hi,s,hashlib.sha256(clip.tobytes()).hexdigest()],spectrum(clip)))
        if rows:np.savez(cache,meta=[r for r,_ in rows],x=[v for _,v in rows])
        return rows
    samples={}
    with ThreadPoolExecutor(10) as pool:
        for n,batch in enumerate(pool.map(process,sorted(groups.items()))):
            for r,x in batch:samples.setdefault(r[-1],(r,x))
            if n%50==0:print(n,len(samples),flush=True)
    rows,arr=zip(*samples.values())
    with open('training.csv','w') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['source','day','start_sample','stop_sample','rate','sha256'])
        writer.writerows(rows)
    np.savez_compressed('train.npz',x=arr)
    print(len(rows),len(set(v[0] for v in rows)),len(set(v[1] for v in rows)))

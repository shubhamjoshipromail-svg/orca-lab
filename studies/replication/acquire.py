from meta import *
from concurrent.futures import ThreadPoolExecutor
from scipy.signal import resample_poly
import struct,hashlib,time,json
cache=Path(sys.argv[2]);cache.mkdir(exist_ok=True,parents=True)
source=Path(sys.argv[1])
if not source.exists():
 u=requests.get(base+'Annotations.csv',timeout=120);u.raise_for_status();source.write_bytes(u.content)
if not (cache/'selection.json').exists():
 a=select(source).sample(frac=1,random_state=642).drop_duplicates(['site','date']).groupby('site').head(30).sort_values(['sp','site','date'])
 a.to_json(cache/'selection.json',orient='records',double_precision=15)
a=json.load(open(cache/'selection.json'))
print(len(a),flush=True)
def grab(pair):
 i,r=pair
 path=cache/f'{i}.npz'
 if path.exists():return
 try:
    url=base+paths[r['site']]+'/'+r['file']
    def get(start=None,n=None):
        for j in range(4):
            try:
                h={} if start is None else {'Range':f'bytes={start}-{start+n-1}'}
                u=requests.get(url,headers=h,timeout=50)
                u.raise_for_status()
                if h:assert u.status_code==206 and len(u.content)==n and u.headers['Content-Range'].startswith(f'bytes {start}-')
                return u.content
            except Exception:
                if j==3:raise
                time.sleep(1+j)
    if url.endswith('.wav'):
        h=get(0,1024);fmt,ch,sr,_,step,bits=struct.unpack_from('<HHIIHH',h,h.index(b'fmt ')+8)
        assert fmt==1 and ch==1 and bits in (16,24)
        start=h.index(b'data')+8
        end=struct.unpack_from('<I',h,start-4)[0]/step/sr
        def read(lo,hi):
            raw=get(start+lo*step,(hi-lo)*step)
            if bits==16:return np.frombuffer(raw,'<i2').astype('f')
            b=np.frombuffer(raw,'u1').reshape(-1,3).astype('i')
            return (((b[:,0]+256*b[:,1]+65536*b[:,2])<<8).astype('f'))
    else:
        data,sr=sf.read(io.BytesIO(get()),dtype='float32');end=len(data)/sr
        def read(lo,hi):return data[lo:hi]
    avoid=list(r['ranges'])
    off=[]
    for x,y in r['on']:
        size=y-x
        for j in range(1,int(end)+2):
            for v in (x-j,x+j):
                if v<0 or v+size>end:continue
                if any(v<b+.5 and v+size>a-.5 for a,b in avoid):continue
                off.append((v,v+size));avoid.append(off[-1]);break
            else:continue
            break
    def pair(t):
        x,y=t;lo=round(sr*x);hi=round(sr*y);n=round(.6*sr)
        assert hi-lo>=n*2 and hi<=round(end*sr)
        z=read(lo,hi)
        assert len(z)==hi-lo
        def scale(v):
            out=resample_poly(v,16000,sr)[:9600]
            out-=out.mean()
            assert len(out)==9600 and out.std()>0
            return out/out.std()
        return [scale(z[:n]),scale(z[-n:])]
    clips=np.array([pair(t) for t in r['on']])
    control=np.array([pair(t) for t in off]) if len(off)==4 else np.empty(0)
    np.savez(path,on=clips,off=control,times=off,sr=sr)
    print(i,r['sp'],sr,len(off),flush=True)
 except Exception as e:print('FAIL',i,repr(e),flush=True)
with ThreadPoolExecutor(6) as pool:list(pool.map(grab,enumerate(a)))
rows=[]
for i,r in enumerate(a):
 path=cache/f'{i}.npz'
 if not path.exists():continue
 d=np.load(path)
 for j,(lo,hi) in enumerate(r['on']):
    off=d['times'][j] if len(d['off']) else ['','']
    rows.append([i,r['file'],r['site'],r['sp'],r['date'],int(d['sr']),lo,hi,*off,hashlib.sha256(d['on'][j].tobytes()).hexdigest()])
pd.DataFrame(rows,columns='id file site sp date rate start stop off_start off_stop sha256'.split()).to_csv('cohort.csv',index=False)

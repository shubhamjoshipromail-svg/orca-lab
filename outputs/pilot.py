"""Run with python3 pilot.py on macOS. Requires numpy, scipy and pillow."""
import json, subprocess, hashlib, csv, concurrent.futures, urllib.parse
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy import signal
from scipy.spatial.distance import cdist
root='https://orca.research.sfu.ca/call-library/catalogs/'
cache=Path(__file__).resolve().parents[1]/'work'/'catalog'
cache.mkdir(parents=True,exist_ok=True)
def get(url,path):
    if not path.exists():
        tmp=path.with_suffix('.tmp')
        subprocess.run(['curl','-fsSL','--max-time','40','--retry','2',url,'-o',str(tmp)],check=True)
        tmp.replace(path)
    return path
rows=json.loads(get(root+'Southern%20Resident.json',cache/'index.json').read_text())['calls']
def load(i):
    r=rows[i]
    url=root+urllib.parse.quote(r['audio_file'],safe='/,')
    src=get(url,cache/f'{i}.mp3')
    dst=cache/f'{i}.wav'
    if not dst.exists():
        subprocess.run(['afconvert','-f','WAVE','-d','LEI16',str(src),str(dst)],check=True)
    rate,x=wavfile.read(dst)
    return r,url,rate,x
def safe(i):
    try: return load(i)
    except subprocess.CalledProcessError: print('Skipped',rows[i]['filename'])
with concurrent.futures.ThreadPoolExecutor(4) as pool:
    audio=[a for a in pool.map(safe,range(len(rows))) if a]
print(len(audio),set(a[2] for a in audio),max(len(x)/s for _,_,s,x in audio))
import base64, io
from PIL import Image
data=[]; vectors=[]; seen=set()
for r,url,s,x in audio:
    key=hashlib.sha256(x.tobytes()).hexdigest()
    if key in seen: continue
    seen.add(key)
    y=x.astype(float)
    if y.ndim==2: y=y.mean(axis=1)
    y=signal.resample_poly(y,20000,s)
    f,t,p=signal.spectrogram(y,20000,nperseg=800,noverlap=700,window='hann')
    p=p[12:332]
    db=10*np.log10(p+1e-12)
    z=np.clip((db-db.max()+60)/60,0,1)
    colors=np.array([[6,18,36],[21,73,100],[14,165,161],[250,209,103],[255,253,231]])
    im=Image.fromarray(np.stack([np.interp(z[::-1],np.linspace(0,1,5),c) for c in colors.T],-1).astype('uint8'))
    b=io.BytesIO()
    im.resize((360,160)).save(b,'PNG')
    data.append(dict(name=r['filename'],label=r['call_type'],url=url,seconds=round(len(x)/s,3),rate=s,img=base64.b64encode(b.getvalue()).decode()))
    bands=p.reshape(80,4,-1).mean(1)
    a=np.log1p(bands/(np.percentile(bands,20,axis=1,keepdims=True)+1e-10))
    a=np.maximum(a-2,0)
    vectors.append(np.stack([v.mean(1) for v in np.array_split(a,24,axis=1)]).ravel())
D=cdist(vectors,vectors,'cosine')
assert np.isfinite(D).all()
np.fill_diagonal(D,np.inf)
for r,order in zip(data,D.argsort()):
    r['near']=order[:5].tolist()
n=len(data)
eligible=[i for i,r in enumerate(data) if sum(q['label']==r['label'] for q in data)>1]
def score(k):
    return sum(any(data[j]['label']==data[i]['label'] for j in data[i]['near'][:k]) for i in eligible)
chance=np.mean([(sum(q['label']==data[i]['label'] for q in data)-1)/(n-1) for i in eligible])
print(n,len(eligible),score(1),score(5),chance)
with open('matches.csv','w') as out:
    w=csv.writer(out)
    w.writerow(['clip','type','source','clip_seconds','sample_rate','nearest','same_type'])
    for r in data:
        q=data[r['near'][0]]
        w.writerow([r[k] for k in ('name','label','url','seconds','rate')]+[q['name'],q['label']==r['label']])
from string import Template
Path('listen.html').write_text(Template("""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1"><title>Orca listening lab</title>
<style>body{background:#071727;color:#eaf5fa;font:16px/1.5 system-ui;margin:5% auto;padding:0 5%;max-width:1080px}h1{font-size:clamp(32px,5vw,56px);letter-spacing:-.04em;margin:8px 0}small,a,b{color:#64dfca}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(290px,100%),1fr));gap:16px}article{background:#102b40;padding:16px;border-radius:14px}article:first-child{outline:2px solid #64dfca}img,audio{width:100%;margin-top:10px}select,button{padding:10px;border:0;border-radius:6px;background:#b8f3e6;color:#072033;font-weight:bold;cursor:pointer}p{color:#bbcedb}article button{float:right}small{letter-spacing:.12em}</style>
<small>SOUTHERN RESIDENTS &nbsp; / &nbsp; ACOUSTIC PILOT</small>
<h1>Which calls sound alike?</h1>
<p>Among $m clips with another example of their type, $one had a same-type closest match ($chance expected by chance). $five had a match in the first five. Catalog examples may share recording conditions.</p>
<select id="pick"></select> <button id="next">Next clip →</button> <button id="mode">Show same type</button>
<p id="hint"></p><section></section>
<p>Frequency rises from 0.3 to 8.3 kHz. Each plot spans the full clip, including padding. Brighter colors show stronger energy relative to that clip. Audio streams from the <a href="https://orca.research.sfu.ca/call-library/home.html">SFU catalog</a> and needs internet access.</p>
<p>Ranking uses cosine distance between noise-adjusted spectrograms with 80 frequency bands and 24 time bins. Labels are used only to check results and browse types. One missing S17 file was skipped in the initial run.</p>
<script>
const d=$data,sel=document.querySelector('select'),btn=document.querySelector('#mode')
let same=false
d.forEach((r,i)=>sel.add(new Option(r.name,i)))
function show(i){
sel.value=i
let r=d[i],ids=same?d.map((v,j)=>j).filter(j=>j!==i&&d[j].label===r.label):r.near
btn.textContent=same?'Show nearest':'Show same type'
document.querySelector('#hint').textContent=same?'Other clips with this catalog label: '+ids.length:'Five closest clips in order of acoustic similarity'
document.querySelector('section').innerHTML=[i,...ids].map((j,k)=>{
let q=d[j];return '<article><button onclick="show('+j+')">Select</button><small>'+(k?(same?'SAME TYPE':'RANK '+k):'QUERY')+'</small><br><strong>'+q.name+'</strong> · '+q.seconds+' s<img alt="Spectrogram" src="data:image/png;base64,'+q.img+'"><audio controls preload="none" src="'+q.url+'"></audio></article>'}).join('')
}
sel.onchange=()=>show(+sel.value)
btn.onclick=()=>{same=!same;show(+sel.value)}
document.querySelector('#next').onclick=()=>show((+sel.value+1)%d.length)
document.addEventListener('play',e=>document.querySelectorAll('audio').forEach(a=>{if(a!==e.target)a.pause()}),true)
show(d.findIndex(r=>r.label==='S19'))
</script>""").substitute(data=json.dumps(data),m=len(eligible),one=score(1),five=score(5),chance=round(chance*len(eligible),1)))

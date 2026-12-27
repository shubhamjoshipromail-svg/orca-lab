"""Standalone matched listening sheet. First eligible example per class by row."""
import base64,io,wave,sys,hashlib
import pandas as pd
from tonal import np,proxy
from pathlib import Path
data=Path(sys.argv[1] if len(sys.argv)>1 else '../..')/'work/units/crops'
q=pd.read_csv('queries.csv')
b=pd.read_csv('donors.csv').set_index('row')
def unit(x):
    return (x/np.sqrt(np.mean(x.astype(float)**2))).astype('f')
def load(i,r,kind):
    with np.load(data/(r.file+'.npz')) as f:x=f[kind+str(i)]
    a=0 if kind=='p' else (len(x)-9600)//2
    x=x[a:a+9600]
    assert hashlib.sha256(x.tobytes()).hexdigest()==r.sha256
    return unit(x)
def uri(x):
    h=io.BytesIO()
    with wave.open(h,'wb') as f:
        f.setparams((1,2,16000,0,'NONE','NONE'))
        f.writeframes((unit(x)*.03*32767).clip(-32767,32767).astype('<i2').tobytes())
    return 'data:audio/wav;base64,'+base64.b64encode(h.getvalue()).decode()
html="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Two backgrounds, one call</title>
<style>body{margin:4vw auto;max-width:920px;padding:1rem;background:#f3f7f7;color:#122d37;font:17px/1.5 system-ui}section{background:white;border:1px solid #cfdddd;border-radius:1rem;padding:1rem;margin:1rem 0}button{font:inherit;background:#006a67;color:white;border:0;border-radius:.4rem;padding:.5rem;margin:.2rem;cursor:pointer}button:hover,button:focus{background:#123547}h2{margin:0}small{color:#486474}strong{display:inline-block;width:160px}</style>
<h1>Two backgrounds, one call</h1><p>Each row keeps the foreground fixed. Compare it alone and with two added field backgrounds at equal RMS. The tonal reconstruction retains up to three spectral peaks per frame. Some original background can survive.</p><p>BP is Boundary Pass and LK is Lime Kiln. These are the first eligible examples by archive row. Start with low playback volume.</p><audio id=player controls></audio><script>function hear(b){const p=document.querySelector('audio');p.src=b.dataset.src;p.play()}</script>"""
for label,g in q.groupby('current'):
    r=g.iloc[0]
    x=load(r.row,r,'x')
    u,v=[load(r[s],b.loc[r[s]],'p') for s in ('BP','LK')]
    html+=f'<section><h2>{label}</h2><small>{r.site} · {r.date} · archive row {r.row}</small>'
    for title,sounds in [('Field excerpt',[x,x+u,x+v]),('Tonal proxy',[unit(proxy(x)) + z for z in [0,u,v]]),('Background only',[u,v])]:
        html+='<p><strong>'+title+'</strong>'
        for name,a in zip(['Alone','BP','LK'][-len(sounds):],sounds):
            html+=f'<button onclick="hear(this)" data-src="{uri(a)}">{name}</button>'
        html+='</p>'
    html+='</section>'
Path('listen.html').write_text(html+'<p>Source recordings from SIMRES, VFPA and SMRU in the NOAA DCLDE archive. Excerpted, resampled, reconstructed and mixed by Orca Lab. See repository credits.</p></html>')

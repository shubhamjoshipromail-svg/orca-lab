const $=s=>document.getElementById(s),{rows:R,maps,near}=lab,N=R.length
const colors=['#70daca','#ffb66b','#89a9ff','#eb829a','#c7a4ff'],canvas=$('map'),ctx=canvas.getContext('2d')
let idx=0,model='perch',visible=[],points=[],reviews={},storeKey='orcalab-review-v1'
try{reviews=JSON.parse(localStorage.getItem(storeKey)||'{}')}catch{}
const days=[...new Set(R.map(r=>r.day))].sort()
for(let d of days)$('day').add(new Option(d,d))
$('counts').textContent=N.toLocaleString()+' windows · '+new Set(R.map(r=>r.Soundfile)).size+' recordings'
const site=s=>s.replaceAll('_',' ').replace(/\b\w/g,c=>c.toUpperCase())
function category(r){
 switch($('color').value){
 case 'Dataset':return site(r.Dataset)
 case 'duration':return r.seconds<1.5?'< 1.5 s':r.seconds<2?'1.5–2 s':r.seconds<3?'2–3 s':'3 s or longer'
 case 'fixed':return r.fixed?r.seconds.toFixed(2)+' s':'Other'
 case 'review':return r.review?'Flagged':'No flag'
 default:return r.day
 }}
function draw(){
 let w=canvas.clientWidth,h=canvas.clientHeight,dpr=devicePixelRatio||1
 canvas.width=w*dpr;canvas.height=h*dpr;ctx.scale(dpr,dpr)
 const cats=[...new Set(R.map(category))].sort()
 $('legend').innerHTML=cats.map((s,i)=>'<span><i style="background:'+colors[i]+'"></i>'+s+'</span>').join('')
 visible=[];points=[]
 R.forEach((r,i)=>{
 let q=$('quality').value
 if(($('day').value&&r.day!==$('day').value)||(q==='pass'&&r.review)||(q==='flag'&&!r.review)||(q==='fixed'&&!r.fixed)||(q==='other'&&r.fixed)||(q==='marked'&&!reviews[r.id]))return
 let [x,y]=maps[model][i];x=14+x*(w-28);y=14+y*(h-28)
 points[i]=[x,y];visible.push(i)
 ctx.fillStyle=colors[cats.indexOf(category(r))];ctx.globalAlpha=.78;ctx.beginPath();ctx.arc(x,y,3.3,0,7);ctx.fill()
 })
 ctx.globalAlpha=1
 if(points[idx]){ctx.strokeStyle='white';ctx.lineWidth=2;ctx.beginPath();ctx.arc(...points[idx],8,0,7);ctx.stroke()}
 $('visible').textContent=visible.length+' visible'+(points[idx]?'':' · selection outside filter')
}
function hit(e){let best=144,p=-1;for(let i of visible){let [x,y]=points[i],d=(e.offsetX-x)**2+(e.offsetY-y)**2;if(d<best){best=d;p=i}}return p}
canvas.onmousemove=e=>{let i=hit(e),t=$('tip');t.hidden=i<0;if(i>=0){t.textContent='#'+R[i].id+' · '+R[i].day+' · '+R[i].seconds.toFixed(2)+' s';t.style.left=Math.max(0,Math.min(canvas.clientWidth-192,e.offsetX+10))+'px';t.style.top=(e.offsetY-30)+'px'}}
canvas.onmouseleave=()=>$('tip').hidden=true
canvas.onclick=e=>{let i=hit(e);if(i>=0)select(i)}
function media(r){return '<img src="'+$('display').value+'/'+r.id+'.jpg" alt="Spectrogram of window '+r.id+'"><audio controls preload="metadata" src="audio/'+r.id+'.wav"></audio>'}
function matches(){
 let scope=$('scope').value
 $('matches').innerHTML=[model,model==='perch'?'acoustic':'perch'].map(k=>{
 let other=new Set(near[k==='perch'?'acoustic':'perch'][scope][idx].map(a=>a[0]))
 return '<h3 class="sectionTitle">'+(k==='perch'?'Perch 2':'Spectrogram')+'</h3><div class="cards">'+near[k][scope][idx].slice(0,4).map(([j,v])=>{
 let r=R[j];return '<div class="card"><div class="line"><button onclick="select('+j+')">#'+r.id+' ↗</button><span class="match">'+(other.has(j)?'Both · ':'')+v.toFixed(3)+'</span></div>'+media(r)+'<p>'+site(r.Dataset)+' · '+r.seconds.toFixed(2)+' s</p><p>'+r.day+(r.review?' · Flagged':'')+'</p></div>'
 }).join('')+'</div>'
 }).join('')
}
function select(i){
 if(i<0||i>=N){$('empty').textContent='ID missing or duplicate. See annotations.csv.';return}
 idx=i;let r=R[i];$('num').value=r.id;$('empty').textContent=''
 let flags=[r.overlap?'Overlapping windows':null,r.contrast<0?'Low contrast':null,r.clip_fraction?'Possible clipping':null,r.truncated?'Cut off':null,r.fixed?'Common window size':null].filter(Boolean)
 $('selected').innerHTML='<div class="line"><h2>#'+r.id+' · '+site(r.Dataset)+'</h2><span class="muted">'+r.day+'</span></div>'+media(r)+'<div class="meta">'+[['Window',r.seconds.toFixed(2)+' s'],['Peak',r.peak_hz+' Hz'],['Contrast',r.contrast.toFixed(1)+' dB'],['Source',r.rate/1000+' kHz']].map(([k,v])=>'<p>'+k+'<b>'+v+'</b></p>').join('')+'</div><div class="pill">'+(flags.join(' · ')||'No automated flags')+'</div><p class="filename">'+r.Soundfile+' · '+r.FileBeginSec.toFixed(2)+'–'+r.FileEndSec.toFixed(2)+' s</p><details style="margin:5px 0"><summary>Listen in original recording</summary><audio controls preload="metadata" src="recordings/'+r.Soundfile+'#t='+Math.max(0,r.FileBeginSec-2)+'"></audio></details>'
 $('rating').value=reviews[r.id]?.rating||'';$('note').value=reviews[r.id]?.note||'';$('save').textContent=''
 matches();draw();unitView();scaleView()
}
function save(){
 const r=R[idx],rating=$('rating').value,note=$('note').value
 if(!rating&&!note)delete reviews[r.id];else reviews[r.id]={id:r.id,file:r.Soundfile,start:r.FileBeginSec,end:r.FileEndSec,rating,note}
 try{localStorage.setItem(storeKey,JSON.stringify(reviews));$('save').textContent=Object.keys(reviews).length+' saved in this browser'}catch{$('save').textContent='Session only. Export to keep reviews.'}
 draw()
}
$('rating').onchange=$('note').oninput=save
$('export').onclick=()=>{let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(Object.values(reviews),null,2)],{type:'application/json'}));a.download='orca-reviews.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000)}
$('scope').onchange=matches
for(let key of ['color','day','quality'])$(key).onchange=draw
for(let k of ['perch','acoustic'])$(k).onclick=()=>{model=k;for(let a of ['perch','acoustic'])$(a).classList.toggle('on',k===a);matches();draw()}
$('go').onclick=()=>select(R.findIndex(x=>x.id===Number($('num').value)))
$('num').onkeydown=e=>{if(e.key==='Enter')$('go').click()}
$('random').onclick=()=>{if(visible.length)select(visible[Math.floor(Math.random()*visible.length)])}
document.addEventListener('play',e=>document.querySelectorAll('audio').forEach(a=>{if(a!==e.target)a.pause()}),true)
$('display').onchange=()=>document.querySelectorAll('#selected img,#matches img').forEach(im=>im.src=$('display').value+'/'+im.src.split('/').pop())
let pairOrder=0
function openID(id){select(R.findIndex(r=>r.id===id))}
function playSpan(id,start=0,length=1000,filtered=false,region=false){
 const p=$('unitPlayer');p.pause();p.ontimeupdate=null
 p.src=length===.32&&!region?'experiments/patches/'+id+'.wav':(filtered?'experiments/reduced/':'audio/')+id+'.wav'
 p.onloadedmetadata=()=>{p.currentTime=length===.32&&!region?0:Math.max(0,start);p.play().catch(()=>{})}
 p.ontimeupdate=()=>{if(p.currentTime>=start+length)p.pause()}
}
function pairStep(dir){pairOrder=(pairOrder+dir+examples.length)%examples.length;openID(examples[pairOrder])}
function unitView(){
 const r=R[idx],id=r.id,d=r.seconds,c=eventsByID[id],p=perchByID[id]
 const pct=x=>100*Math.max(0,Math.min(1,x/d)),pos=x=>10*pct(x)
 const box=(a,b,y,h,color)=>'<rect x="'+pos(a)+'" y="'+y+'" width="'+(pos(b)-pos(a))+'" height="'+h+'" fill="'+color+'"/>'
 $('unitTitle').textContent='#'+id+' · '+c.events.length+' detected event'+(c.events.length===1?'':'s')+' · '+p.frames.length+' Perch frames'
 const y=v=>83-Math.min(77,v/4)
 $('trace').innerHTML='<svg viewBox="0 0 1000 108" preserveAspectRatio="none">'+
 (c.near?box(c.at,c.at+.32,0,108,'#ffbf562d'):'')+
 '<polyline fill="none" stroke="#79baf4" stroke-width="2" vector-effect="non-scaling-stroke" points="'+c.score.map((v,i)=>pos(i/100)+','+y(v)).join(' ')+'"/><path d="M0 58H1000" stroke="#6c8295" stroke-dasharray="7 6"/>'+
 c.events.map(([a,b])=>box(a,b,88,7,'#7ce2c4')).join('')+(c.near?box(c.at,c.at+.32,99,5,'#ffcb76'):'')+'</svg><div class="line"><p>0 s</p><p>Dashed threshold · 10 dB</p><p>'+d.toFixed(2)+' s</p></div>'
 $('frames').innerHTML=p.frames.map((t,i)=>{
 let a=Math.max(0,t-.15625),b=Math.min(d,t+.15625),change=i?p.changes[i-1]:0
 return '<button style="left:'+pct(a)+'%;width:'+(pct(b)-pct(a))+'%;background:rgba(80,140,218,'+Math.min(.9,.09+change)+')" title="Center '+t.toFixed(3)+' s · cosine change '+change.toFixed(3)+'" onclick="playSpan('+[id,a,b-a]+')">'+(i+1)+'</button>'
 }).join('')
 $('eventText').textContent='Brighter frames changed more from the previous embedding. '+(c.events.length?'File time in seconds · '+c.events.map(([a,b])=>(a+r.FileBeginSec).toFixed(2)+'–'+(b+r.FileBeginSec).toFixed(2)).join(', '):'No activity passed the threshold.')
 $('eventPlay').innerHTML='<div><button onclick="playSpan('+id+')">▶ Original</button><button onclick="playSpan('+id+',0,1000,true)">▶ Reduced</button></div><div>'+c.events.map(([a,b],i)=>'<button onclick="playSpan('+[id,Math.max(a,0),Math.min(d,b)-Math.max(a,0)]+')">▶ Event '+(i+1)+'</button>').join('')+'</div>'
 if(c.near)showPair(0)
 else{$('pairView').innerHTML='<p>No uninterrupted 320 ms detection in this window. Try Next pair.</p>';$('unitButtons').innerHTML=''}
 for(let key of ['raw','filtered'])$(key+'Rank').innerHTML=p[key].map(j=>'<button onclick="openID('+j+')">#'+j+' ↗</button>').join('')
 $('abInfo').textContent=p.raw.filter(i=>p.filtered.includes(i)).length+' of 4 neighbors retained'
}
function showPair(n){
 const id=R[idx].id,c=eventsByID[id],[match,score]=c.near[n]
 $('pairView').innerHTML='<div class="line"><h3>320 ms comparison</h3><span class="match">Spectral cosine '+score.toFixed(3)+'</span></div><div class="pairSpec">'+[id,match].map(j=>{
  let t=eventsByID[j].at,r=R.find(x=>x.id===j)
  return '<div><b>#'+j+'</b> · '+r.day+'<img src="experiments/patches/'+j+'.jpg" alt="320 ms spectrogram"><button onclick="playSpan('+[j,t,.32]+')">▶ '+t.toFixed(2)+' s</button><button onclick="openID('+j+')">Open ↗</button></div>'
 }).join('')+'</div>'
 $('unitButtons').innerHTML='Other date '+c.near.map(([j],i)=>'<button class="'+(n===i?'on':'')+'" onclick="showPair('+i+')">#'+j+'</button>').join('')
}
$('nextUnit').onclick=()=>pairStep(1)
$('prevUnit').onclick=()=>pairStep(-1)

window.onresize=draw
select(Math.max(0,R.findIndex(r=>r.id===examples[0])))

const auditIDs=[956, 930, 977, 1254, 60, 1608, 344, 238, 988, 385, 679, 1217, 1477, 1108, 875, 1004, 886, 718, 1510, 1602, 1393, 683, 657, 761, 1036, 227, 1603, 1139, 1099, 1152, 944, 1014, 1360, 975, 283, 442, 45, 993, 772, 1172, 10, 1322, 338, 1141, 1055, 63, 1332, 195, 950, 630, 1067, 1466, 1259, 142, 1133, 1151, 1071, 425, 1500, 1366, 1123, 392, 1148, 1421, 1188, 824, 1317, 444, 451, 757, 905, 300, 882, 1063, 773, 860, 841, 913, 983, 964, 532, 245, 1016, 1333, 355, 693, 680, 1662, 1212, 125, 573, 96, 1408, 590, 1090, 1596, 216, 907, 925, 1068]
let pos=-1
$('audit').onclick=()=>{
 pos=(pos+1)%auditIDs.length
 select(R.findIndex(r=>r.id===auditIDs[pos]))
 $('empty').textContent='Audit '+(pos+1)+' / '+auditIDs.length
}

function scaleView(){
 const r=R[idx],p=scaleData[r.id],edges=[0,...p.edges,r.seconds],a=p.distance
 $('clipname').textContent='#'+r.id+' · '+p.edges.length+' candidate boundaries'
 const at=t=>1000*t/r.seconds
 $('changes').innerHTML='<svg viewBox="0 0 1000 130" style="width:100%;background:#081725;margin-top:8px"><polyline fill="none" vector-effect="non-scaling-stroke" stroke="#7fe2cc" stroke-width="2" points="'+a.map((x,i)=>at((i+.5)*.08)+','+(122-112*x/Math.max(.01,...a))).join(' ')+'"/>'+p.edges.map(t=>'<path d="M'+at(t)+' 2v128" stroke="#ffca75" stroke-width="4"/>').join('')+'</svg>'
 $('segments').innerHTML=edges.slice(1).map((t,i)=>'<button onclick="playSpan('+[r.id,edges[i],t-edges[i]]+',false,true)">▶ '+edges[i].toFixed(2)+'–'+t.toFixed(2)+'</button>').join('')
 let lengths=[320,640,1280]
 $('scales').innerHTML=lengths.map(n=>'<div><span style="display:inline-block;width:72px">'+n+' ms</span>'+p[n].map(j=>'<button onclick="openID('+j+')">#'+j+' ↗</button>').join('')+'</div>').join('')
 $('consistency').textContent=new Set(lengths.map(n=>p[n][0])).size===1?'Same first match at all three lengths':'First match changes with duration'
 $('testscore').innerHTML=['original','gap','pink'].map((c,i)=>'<div class="line" style="margin:9px 0"><b>'+['As recorded','Added unmarked audio','Added pink noise'][i]+'</b>'+benchmarks.filter(b=>b[1]===c&&['ssl1280','perch'].includes(b[0])).map(b=>'<span style="min-width:28%">'+(b[0]==='perch'?'Perch 2':'Local encoder')+' · '+b[2]+' / '+b[3]+'<div style="height:5px;background:#294050"><div style="height:5px;background:'+(b[0]==='perch'?'#8ba8ff':'#7fe2cc')+';width:'+100*b[2]/b[3]+'%"></div></div></span>').join('')+'</div>').join('')
}

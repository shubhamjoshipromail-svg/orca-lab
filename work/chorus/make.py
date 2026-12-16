from pathlib import Path
import numpy as np,pandas as pd,json,shutil
O=Path('../../outputs/OrcaLab/chorus')
d=pd.read_csv(O/'comparison.csv',keep_default_na=False);f=pd.read_csv(O/'forecast.csv')
s=Path('ui.html').read_text()
r=d.to_dict('records');ms=f.groupby('model').agg(loss=('nll','mean'),accuracy=('correct','mean')).reset_index()
for a in r:
 a['stems']=(O/'review'/(a['id']+'_bed.flac')).exists()
 a['frozen']=a['pred'];a['frozen_score']=a['score']
 assert (O/'plots'/(a['id']+'.jpg')).exists() and (O/'audio'/(a['id']+'.wav')).exists()
(O/'data.js').write_text('const DATA='+json.dumps(dict(rows=r,metrics=ms.to_dict('records'),classes=['call','whistle','click','gap']),allow_nan=False))
s=s[:s.index('<header>')]+'''<header><h1>Call sequences</h1><a href="../index.html">OrcaLab ↗</a><a href="Report.md">Research notes</a><a href="forecast.csv">Predictions</a></header>
<div style="padding:16px 24px 0"><h2>EAST POINT　 /　 72 NEXT CALLS</h2><strong style="font-size:24px">70 were S04. Both S10 calls surprised the model.</strong><p>Choose an event to hear its center. The seven excerpts below follow one bout in order, with the pauses removed. The fourth S04 was followed by S10. We cannot identify a second caller.</p>
<div class="ctl" id="bout"></div></div>'''+s[s.index('<main>'):]
s=s.replace('<label>File','''<label>Classifier<select id="mode"><option value="frozen">Original CNN</option><option value="fusion">Exploratory combined</option><option value="readout">Exploratory readout</option></select></label><label>File''').replace('Timeline — all events in file (filter matches highlighted)','Labeled events and sampled gaps · seconds').replace('Confusion matrix (filtered; rows truth, cols pred)','Filtered across files · annotations by prediction').replace('Model comparison — next-call log loss (nats, lower is better)','Next-call log loss · lower is better')
s=s.replace('const W=Math.max','const W=Math.max').replace('L=62','L=93')
s=s.replace('v.length>500?el','v.length>500?el').replace('500 of ${v.length}.`}):null','500 of ${v.length}.`}):""')
s=s.replace('models();render();','''let player,queue=[];
function stop(){if(player){player.pause();player.onended=null}queue=[]}
function play(){if(!queue.length)return;const r=queue.shift();pick(r._i);player=$('sel').querySelector('audio');player.onended=play;player.play().catch(()=>{})}
const series=R.filter(r=>r.group==='B525').sort((a,b)=>a.start-b.start);
$('bout').append(el('button',{text:'▶ Play bout',on:{click:()=>{stop();queue=series.slice();play()}}}),el('button',{text:'Stop',on:{click:stop}}));
series.forEach(r=>$('bout').append(el('button',{text:r.type+' · '+r.start.toFixed(1)+'s',style:r.type==='S10'?'color:#ffc86d':'',on:{click:()=>{stop();pick(r._i)}}})));
$('mode').onchange=e=>{const m=e.target.value;R.forEach(r=>{r.pred=r[m];r.score=r[m==='readout'?'confidence':m+'_score']});render()};
$('bout').append(el('button',{text:'Compare separated audio',on:{click:()=>pick(R.find(r=>r.stems&&r.truth==='call')._i)}}));
models();pick(series[4]._i);''')
s=s.replace("el('table',{},tb));\n}","""el('table',{},tb));
 b.append(el('p',{text:'640 ms midpoint · listening range 0–12 kHz. Timing labels cover the original annotation. Gap means an unmarked interval.'}));
 if(r.stems)for(const track of ['sustained','transients','bed'])b.append(el('span',{text:track+' · estimated'}),el('audio',{controls:'',preload:'none',src:'review/'+r.id+'_'+track+'.flac'}));
}""")
s=s.replace('</style>', 'main,header,body>div{max-width:1390px;margin:auto}select{max-width: min(440px,80vw)}td{overflow-wrap:anywhere}#sel table{table-layout:fixed}#sel th{width:72px}#plot{max-height:195px}#list{max-height:460px}#cm{overflow:auto}strong{line-height:1.22}</style>')
(O/'index.html').write_text(s)
p=O.parent/'index.html';s=p.read_text()
if 'chorus/index' not in s:p.write_text(s.replace('<a href="forecast/index.html">','<a href="chorus/index.html">Call sequences ↗</a> &nbsp; <a href="forecast/index.html">',1))
f.groupby(['day','model']).agg(n=('id','size'),loss=('nll','mean'),accuracy=('correct','mean')).to_csv(O/'dates.csv')
for file in 'chorus.zip plan.md check.log fusion.log refine.log'.split():shutil.copy(file,O/file)
(O/'code').mkdir(exist_ok=True)
for file in 'run study render get sequence verify refine fusion permute make'.split():shutil.copy(file+'.py',O/'code'/(file+'.py'))

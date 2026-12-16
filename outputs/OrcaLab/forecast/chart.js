const $=id=>document.getElementById(id), pct=x=>Math.round(100*x)+'%',fmt=x=>x.toFixed(4)
const ids=[...new Set(rows.map(d=>d.dep))],select=$('dep'),c=$('plot'),slider=$('cursor')
const names={constant:'Training event rate',motion:'Movement',calls:'Call scores',baseline:'Movement + noise',combined:'Movement + noise + calls'}
$('scores').innerHTML='<tr><th>Model</th>'+ids.map(id=>'<th>'+id+'</th>').join('')+'<th>Mean</th></tr>'+Object.entries(names).map(([key,name])=>{const a=ids.map(id=>scores.find(r=>r.dep===id&&r.model===key).brier);return '<tr><td>'+name+'</td>'+[...a,(a[0]+a[1])/2].map(v=>'<td>'+fmt(v)+'</td>').join('')+'</tr>'}).join('')
$('finding').textContent='Across '+result.test+' unseen windows, adding call features '+(result.gain>0?'reduced':'increased')+' mean forecast error by '+fmt(Math.abs(result.gain))+'. '+(result.passed?'The effect passed the planned checks. Replication needs more encounters.':'The evidence fell short of the planned test for a reliable gain.')
$('test').textContent='Time-shifted call scores matched or beat the observed gain in about '+(100*result.tail).toFixed(1)+'% of comparisons. The test gives each deployment equal weight.'
select.innerHTML=ids.map(id=>'<option>'+id+'</option>').join('')
let v=[]
function draw(){
 const w=c.clientWidth,h=c.clientHeight,k=+slider.value,ctx=c.getContext('2d'),r=devicePixelRatio||1
 c.width=w*r;c.height=h*r;ctx.scale(r,r);ctx.font='12px system-ui'
 let X=i=>42+(w-56)*i/(v.length-1),Y=p=>h-26-(h-65)*p
 for(let j=0;j<=4;j++){let y=Y(j/4);ctx.fillStyle='#a8bfd2';ctx.fillText(pct(j/4),0,y+4);ctx.fillStyle='#244159';ctx.fillRect(42,y,w-54,1)}
 ctx.fillStyle='#ffc071';v.forEach((a,i)=>{if(a.target)ctx.fillRect(X(i)-1,8,3,12)})
 for(let [name,color] of [['baseline','#9dade5'],['combined','#65e4ca']]){ctx.strokeStyle=color;ctx.lineWidth=1.6;ctx.beginPath();v.forEach((a,i)=>{if(i&&a.t-v[i-1].t===60)ctx.lineTo(X(i),Y(a[name]));else ctx.moveTo(X(i),Y(a[name]))});ctx.stroke();ctx.fillStyle=color;v.forEach((a,i)=>{ctx.beginPath();ctx.arc(X(i),Y(a[name]),i===k?5:1.5,0,7);ctx.fill()})}
 ctx.fillStyle='#deecf4';ctx.fillRect(X(k),26,1,h-45);ctx.fillText('First forecast',42,h-3);ctx.fillText('Last forecast',w-86,h-3)
 const a=v[k],id=a.dep+'_'+a.t
 if($('player').dataset.current!==id){
 $('player').dataset.current=id;$('player').src='audio/'+id+'.flac';$('spectrum').src='spectrograms/'+id+'.jpg'
 $('spot').style.left=peaks[id]/14.5*100+'%';$('stamp').textContent='Peak at '+peaks[id].toFixed(1)+' s · Mean score '+a.callAvg.toFixed(2)+' · '+Math.round(29*a.callFrac)+' of 29 half-seconds scored above 0.8.'
 }
 $('detail').innerHTML=[['Movement + noise',pct(a.baseline)],['With calls',pct(a.combined)],['Peak call score',a.callMax.toFixed(2)],['Depth change',(a.gain>0?'+':'')+a.gain.toFixed(1)+' m']].map(([key,val])=>'<div>'+key+'<strong>'+val+'</strong></div>').join('')
 $('caption').textContent=a.file+' · '+a.t+' s from tag start · '+(k+1)+' of '+v.length+' forecasts · '+v.filter(x=>x.target).length+' observed descents in this deployment. Missing windows are skipped.'
}
$('highest').onclick=()=>{slider.value=v.findIndex(a=>a.callAvg===Math.max(...v.map(d=>d.callAvg)));draw()};select.onchange=()=>{v=rows.filter(d=>d.dep===select.value);slider.max=v.length-1;slider.value=0;draw()}
slider.oninput=draw;c.onclick=e=>{slider.value=Math.round((e.offsetX-42)/(c.clientWidth-56)*(v.length-1));draw()};window.onresize=draw;select.onchange()

function example(t){select.value='oo14_264m';v=rows.filter(d=>d.dep===select.value);slider.max=v.length-1;slider.value=v.findIndex(a=>a.t===t);draw()}
document.querySelectorAll('[data-time]').forEach(b=>b.onclick=()=>example(+b.dataset.time))
example(2685)

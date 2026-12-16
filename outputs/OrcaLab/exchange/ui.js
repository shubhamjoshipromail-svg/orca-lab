const $=s=>document.querySelector(s),mean=(v,k)=>v.reduce((a,r)=>a+r[k],0)/v.length,fmt=x=>x==null?'—':x.toFixed(1),pct=x=>Math.round(x*100)+'%'
const test=calls.filter(c=>c.label==='S01'&&c.eligible),days=[...new Set(test.map(c=>c.date))].sort()
$('#scores').innerHTML='<tr><th>Day</th><th>Repeats / calls</th><th>Baseline</th><th>+ Bands</th></tr>'+days.map(d=>{
 const v=test.filter(c=>c.date===d)
 return '<tr><td>Aug '+d%100+'</td><td>'+v.filter(c=>c.target).length+' / '+v.length+'</td><td>'+mean(v,'baseErr').toFixed(4)+'</td><td>'+mean(v,'bandsErr').toFixed(4)+'</td></tr>'
}).join('')
const panels=[...document.querySelectorAll('article')]
panels.forEach((el,i)=>{
 el.innerHTML='<div class="row"><select aria-label="Call type"><option>S01</option><option>S04</option><option>S03</option></select><select aria-label="Recording"></select></div><div></div>'
 const [typ,sel]=el.querySelectorAll('select')
 typ.value=i?"S03":"S01"
 typ.onchange=()=>{
 sel.innerHTML=calls.filter(c=>c.label===typ.value).sort((a,b)=>a.date-b.date||a.file.localeCompare(b.file)||a.start-b.start).map(c=>'<option value="'+c.id+'">Aug '+c.date%100+' · '+c.id+'</option>').join('')
 sel.onchange()
 }
 sel.onchange=()=>{
 const c=calls.find(x=>x.id===sel.value)
 const fields=[['Lower change',fmt(c.lo)+' dB'],['Upper change',fmt(c.hi)+' dB'],['Shift · original / noise mix',fmt(c.shift)+' / '+fmt(c.mixed)+' dB'],['Gap alone',fmt(c.gap)+' dB'],['Template match',[c.lhit?'lower':'',c.hhit?'upper':''].filter(Boolean).join(' + ')||'none'],['Annotation overlap',c.isolated?'no':'yes']]
 if(c.label==='S01')fields.push(['Another S01 within 5 s',c.eligible?(c.target?'yes':'none marked'):'file edge'],['Baseline / with bands',c.eligible?pct(c.base)+' / '+pct(c.bands):'—'])
 el.lastElementChild.innerHTML='<figure><img alt="Call spectrogram" src="plots/'+c.id+'.png"><i>1.8–4.1 kHz</i><i>0.4–1.1 kHz</i></figure><audio controls preload="metadata" src="audio/'+c.id+'.wav"></audio><dl>'+fields.map(([k,v])=>'<dt>'+k+'</dt><dd>'+v+'</dd>').join('')+'</dl><small>'+c.file+' · '+fmt(c.start)+' s</small>'
 guides()
 }
 typ.onchange();sel.value=i?"LK1242":"LK922";sel.onchange()
})
function guides(){document.querySelectorAll('figure i').forEach(e=>e.hidden=!$('#toggle').checked)}
$('#toggle').onchange=guides
$('#swap').onclick=()=>panels.forEach(el=>{const s=el.querySelectorAll('select')[1];s.selectedIndex=(s.selectedIndex+1)%s.length;s.onchange()})

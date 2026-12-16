const $=id=>document.getElementById(id),sites={BP:'Boundary Pass',RB:'Roberts Bank',EP:'East Point'},colors={BP:'#75dfc8',RB:'#ffbf71',EP:'#96b6ff'}
const med=a=>{let v=[...a].sort((x,y)=>x-y);return (v[Math.floor((a.length-1)/2)]+v[Math.floor(a.length/2)])/2}
const db=v=>(v>0?'+':'')+v.toFixed(1),date=d=>d.slice(0,4)+'-'+d.slice(4,6)+'-'+d.slice(6)
let sets=[],cur=0,ix=0,field=4
for(let l of [...new Set(rows.map(r=>r[3]))].sort())$('type').add(new Option(l,l))
function redraw(){
 field=+$('shift').value;let q=rows.filter(r=>r[3]===$('type').value)
 sets=[];let html='<div class="labels"><span>Date</span><span>Median change</span><span>dB</span><span>n</span></div>'
 let limit=Math.max(16,...q.map(r=>Math.abs(r[field])))
 for(let s in sites){
  let arr=q.filter(r=>r[1]===s);if(!arr.length)continue
  html+='<span class="site" style="color:'+colors[s]+'">'+sites[s]+' · '+arr.length+'</span>'
  for(let d of [...new Set(arr.map(r=>r[2]))].sort()){
   let a=arr.filter(r=>r[2]===d).sort((x,y)=>x[field]-y[field]),v=med(a.map(r=>r[field])),w=v/limit*49
   html+='<button class="row" onclick="choose('+sets.length+')"><span>'+date(d)+'</span><span class="axis" style="--zero:50%"><i style="background:'+colors[s]+';width:'+Math.abs(w)+'%;left:'+(50+Math.min(w,0))+'%"></i></span><span>'+db(v)+'</span><span>'+a.length+'</span></button>';sets.push(a)
  }
 }
 $('chart').innerHTML=html;$('overall').textContent=q.filter(r=>r[field]>0).length+' of '+q.length+' calls had a positive change. Samples of other call types are for comparison only.'
 choose(Math.max(0,sets.findIndex(a=>a[0][1]==='RB')))
}
function choose(j){cur=j;document.querySelectorAll('.row').forEach((r,i)=>r.classList.toggle('active',j===i));load(Math.floor((sets[j].length-1)/2))}
function load(j){
 let a=sets[cur];ix=(j+a.length)%a.length
 let r=a[ix],id=r[0],off=(field===4?0:field===11?-.08:.08)/r[7]*100
 $('name').textContent=r[3]+' · '+id;$('site').textContent=sites[r[1]]
 $('details').textContent=date(r[2])+' · Pod label '+(r[8]||'unknown')+' · '+r[10].toFixed(2)+' s into recording'
 $('spec').src='listen/'+id+'.jpg';$('player').src='listen/'+id+'.wav';$('duration').textContent=r[7].toFixed(2)+' s'
 for(let [k,b,h] of [['early',25,55],['late',75,95]]){let box=$(k);box.style.left=Math.max(0,b+off)+'%';box.style.width=Math.max(0,Math.min(100,h+off)-Math.max(0,b+off))+'%'}
 $('lo').textContent=field===4?db(r[6])+' dB':'—';$('hi').textContent=field===4?db(r[5])+' dB':'—'
 $('diff').textContent=db(r[field])+' dB';$('caution').textContent=field===4?'':'Only the combined change is shown at shifted timings.'
 $('counter').textContent=(ix+1)+' / '+a.length+' · sorted by change'
 $('record').textContent=r[9].split('/').pop()
}
$('prev').onclick=()=>load(ix-1);$('next').onclick=()=>load(ix+1);$('weak').onclick=()=>load(0);$('strong').onclick=()=>load(-1);$('median').onclick=()=>choose(cur)
$('type').onchange=$('shift').onchange=redraw
$('reset').onclick=()=>{$('type').value='S01';$('shift').value='4';redraw()}
function bench(){let names={aves:'ESP-AVES2 Bio · B0',perch:'Perch 2',orca:'ORCA-FEATURE · local'}
 $('results').innerHTML=models.filter(r=>r.site===$('filter').value).map(r=>'<tr>'+[names[r.model],r.correct+' / '+r.n,(100*r.accuracy).toFixed(1)+'%',(100*r.macro_recall).toFixed(1)+'%',r.S01_true_positives+' / '+r.S01_total,r.S01_false_positives+' / '+r.other_total].map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')}
$('filter').onchange=bench;bench();$('reset').click()

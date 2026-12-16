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

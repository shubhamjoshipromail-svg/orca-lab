const encoderNames={aves:'AVES2 Bio',perch:'Perch 2',orca:'ORCA-FEATURE · local'}
$('transfer').innerHTML=scores.map(r=>'<tr>'+[encoderNames[r.model],sites[r.site],r.auc.toFixed(3),r.found+' / '+r.positives,r.false_alarms+' / '+r.negatives,db(r.median_all)+' dB',db(r.median_selected)+' dB'].map(c=>'<td>'+c+'</td>').join('')+'</tr>').join('')
$('aws').innerHTML=listens.map(([f,t,j])=>'<div><p>'+f.slice(3,11)+' · '+f.slice(12,18)+' · '+t+' s</p><audio src="listen/aws'+j+'.wav" controls preload="none"></audio></div>').join('')
document.addEventListener('play',e=>document.querySelectorAll('audio').forEach(p=>{if(p!==e.target)p.pause()}),true)

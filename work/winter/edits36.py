from pathlib import Path
p=Path('array.html')
s=p.read_text().replace('<p id=marks>', '<div id=hits></div><p id=marks>').replace('function draw(){','''function draw(){''').replace(" $('marks').replaceChildren()", """ $('hits').replaceChildren()
 for(let r of result.hits.filter(r=>r.file===f)){
 let b=document.createElement('button');b.textContent='Array · '+r.t+'–'+(r.t+6)+'s · '+r.fit+'/10 · A3 '+r.A3+'/5 · B3 '+r.B3+'/5'+(r.peak>=.1?' · HB flag':'')
 b.onclick=()=>play(r.t);$('hits').append(b)
 }
 $('marks').replaceChildren()""").replace('<section><h2>Why','''<section><h2>December 17 · one area, six detections</h2>
<p>Listen at 15–22 seconds. The rising sounds repeat. Both 1.2–3.5 and 3.5–8.2 kHz support the location in seconds 15 and 16. Masking the strongest transients moved each of the six estimates by at most 10 m. Neither check isolates a single call.</p>
<p id=interpret></p>
<p>Across all dates the local test produced 683 unambiguous directions across 4,320 triangle-seconds versus 26 after a 13-second shift. There were 1,297 overlapping triplets of similar bearings within five seconds versus 814 on average after shuffling. A sustained vessel sound could do this too. A triplet does not count as an animal or an exchange.</p>
<p>Orange marks flag a humpback detector score of at least 0.10. The detector may miss non-song sounds. A low score leaves species unknown.</p></section><section><h2>Why''').replace("$('summary').textContent=result.summary","$('summary').textContent=result.summary;$('interpret').textContent=result.interpret")
p.write_text(s)

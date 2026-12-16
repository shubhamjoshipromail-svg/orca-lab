from pathlib import Path
O=Path('../../outputs/OrcaLab/chorus')
p=O/'index.html';s=p.read_text().replace('<div class="ctl" id="bout"></div>', '''<div class="ctl" id="bout"></div>
<div class="ctl" style="align-items:center;margin-top:10px"><label>34-second recording · original timing<select id="layer"><option value="bout">Full mix</option><option value="sustained">Sustained sounds</option><option value="transients">Short transients</option><option value="bed">Background estimate</option></select></label><audio style="max-width:520px" id="full" controls src="bout.wav" preload="metadata"></audio><span id="now"></span></div>
<small class="mu">Switch layers at the same time point. These estimates can contain several sound sources. The 24 kHz listening copy excludes ultrasound.</small>''').replace('▶ Play bout','▶ Play excerpts').replace('function play(){','function play(){$("full").pause();').replace('models();pick(series[4]._i);','''const full=$('full');full.onplay=stop;
$('layer').onchange=()=>{const pos=full.currentTime,run=!full.paused;full.onloadedmetadata=()=>{full.currentTime=pos;if(run)full.play()};full.src=$('layer').value+'.wav';full.load()};
full.ontimeupdate=()=>{const t=full.currentTime+64;const c=series.find(r=>r.start<=t&&t<r.end);$('now').textContent=t.toFixed(1)+' s · '+(c?c.type:'between labels')};
models();pick(series[4]._i);''').replace('preload:\'none\'','preload:\'metadata\'')
p.write_text(s)

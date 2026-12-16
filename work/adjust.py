from pathlib import Path
o=Path('../outputs/OrcaLab')
p=o/'index.html'
p.write_text(p.read_text().replace('<label>Find by ID','<label>Display<select id="display"><option value="plots">Original spectrum</option><option value="detail">Reduce steady noise</option></select></label>\n<label>Find by ID').replace('The vertical axis','The optional noise-reduced view smooths log power and subtracts each frequency’s median over the window. It can hide steady tones and emphasize transients. It does not change your audio or the models. The vertical axis'))
p=o/'app.js'
p.write_text(p.read_text().replace('src="plots/', '''src="'+$('display').value+'/''').replace('preload="none"','preload="metadata"').replace("window.onresize=draw","""$('display').onchange=()=>document.querySelectorAll('img').forEach(im=>im.src=$('display').value+'/'+im.src.split('/').pop())
window.onresize=draw""").replace('r.id===1)', 'r.id===165)'))

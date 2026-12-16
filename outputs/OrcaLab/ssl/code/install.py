from pathlib import Path
p=Path('../index.html');s=p.read_text()
assert 'scale.js' not in s
p.write_text(s.replace('<section id="structure"',Path('content.html').read_text()+'<section id="structure"').replace('<script src="app.js">','<script src="ssl/benchmark.js"></script><script src="ssl/scale.js"></script><script src="app.js">').replace('Explore recurring sounds ↓</a>','Explore recurring sounds ↓</a> &nbsp; <a href="#encoder">Encoder test ↓</a>'))
p=Path('../app.js')
s=p.read_text().replace('draw();unitView()','draw();unitView();scaleView()').replace('function playSpan(id,start=0,length=1000,filtered=false)','function playSpan(id,start=0,length=1000,filtered=false,region=false)').replace('length===.32?', 'length===.32&&!region?')
p.write_text(s+'\n'+Path('panel.js').read_text())

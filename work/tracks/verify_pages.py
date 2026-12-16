import json,re,subprocess
from pathlib import Path
import soundfile as sf
base=Path('../../outputs/OrcaLab')
for page in ['cadence','array']:
 p=base/page
 html=(p/'index.html').read_text()
 a=re.findall('<script>(.*?)</script>',html,re.S)[0]
 subprocess.run(['node','--check'],input=a,text=True,check=True)
 if page=='cadence':
  data=json.loads((p/'runs.js').read_text().split('=',1)[1])
  assert len(data)==79
  assert sum(len(r['calls']) for r in data)==307
  for r in data:
   assert len(r['calls'])==len(r['m'])
   for k,_,d,_ in r['calls']:
    assert (p/(k+'.png')).exists() and abs(sf.info(p/(k+'.wav')).duration-d)<.001
 if page=='array' and (p/'array.js').exists():
  data=json.loads((p/'array.js').read_text().split('=',1)[1])
  assert len(data['matches'])==8 and len(data['angles'])==4
  assert len(data['traces'])==6 and all(len(x)==46 for x in data['traces'].values())
  for k in ['A','B','C','Top']:assert sf.info(p/(k+'.wav')).duration==46
 print(page,'missing links',[a for a in re.findall('href="(.*?)"',html) if not (p/a).exists()])

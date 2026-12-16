import json
from pathlib import Path
catalog=json.load(open('../fjord/catalog.json'))
o=[]
for i,s in [(17,1200),(58,120),(60,120),(65,120),(84,120)]:
 row=catalog[i]
 o.append({'id':i,'offset_s':s,'duration_s':1500,'file':row[2],'context':row[5]})
Path('recordings.json').write_text(json.dumps(o,indent=2))

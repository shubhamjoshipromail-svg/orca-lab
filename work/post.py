from pathlib import Path
import csv,json
o=Path('../outputs/OrcaLab')
ids=[int(r['id']) for r in csv.DictReader(open(o/'audit_sample.csv'))]
p=o/'index.html'
p.write_text(p.read_text().replace('<span id="empty">','<label>&nbsp;<button id="audit">Next audit clip</button></label><span id="empty">'))
p=o/'app.js'
p.write_text(p.read_text()+"""
const auditIDs="""+json.dumps(ids)+"""
let pos=-1
$('audit').onclick=()=>{
 pos=(pos+1)%auditIDs.length
 select(R.findIndex(r=>r.id===auditIDs[pos]))
 $('empty').textContent='Audit '+(pos+1)+' / '+auditIDs.length
}
""")

from pathlib import Path
p=Path('../outputs/OrcaLab/discovery/index.html').resolve()
Path('clicks.html').write_text(p.read_text().replace('<title>',f'<base href="{p.parent.as_uri()}/"><title>',1)+"""<script>
$('type').value='S04';$('shift').value='11';redraw();$('next').click();$('filter').value='RB';bench()
const test1=$('name').textContent.includes('S04')&&$('hi').textContent==='—'
$('reset').click();choose(11);$('weak').click()
if(test1&&document.querySelectorAll('.row').length===19&&document.querySelectorAll('#results tr').length===3&&document.querySelectorAll('#transfer tr').length===6&&document.querySelectorAll('#aws audio').length===6&&$('name').textContent.includes('EP')) document.title='CHECKED'
</script>""")

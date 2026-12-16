from pathlib import Path
p=Path('../outputs/OrcaLab/index.html').resolve()
Path('testunit.html').write_text(p.read_text().replace('<meta charset',f'<base href="{p.parent.as_uri()}/"><meta charset')+"""<script>
let a=idx;$('nextUnit').click();let b=idx;$('prevUnit').click();showPair(1);$('display').value='detail';$('display').onchange()
if(a===idx && a!==b && document.querySelectorAll('#frames button').length && document.querySelectorAll('#filteredRank button').length===4 && document.querySelector('.pairSpec img').src.includes('patches'))document.title='PASS'
document.querySelector('header').remove();document.querySelector('nav').remove();document.querySelector('.grid').remove()
</script>""")

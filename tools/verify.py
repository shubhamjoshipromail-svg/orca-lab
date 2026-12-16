"""Offline checks on committed results. Requires Python 3.11+ and no packages."""
from pathlib import Path
import ast, csv, json, zipfile
from collections import Counter
from html.parser import HTMLParser
from urllib.parse import urlparse,unquote

root=Path(__file__).resolve().parents[1]
lab=root/'outputs/OrcaLab'
social=root/'work/social'
def rows(p):
    with p.open() as f:
        return list(csv.DictReader(f))
events=rows(social/'events.csv')
assert len(events)==len({r['name'] for r in events})==598
assert all(r['shift']=='0' for r in events)
assert Counter(r['status'] for r in events)=={'flagged':521,'candidate':7,'uncertain':70}
assert len(rows(social/'humpback.csv'))==4348
assert len(rows(social/'switches.csv'))==3
scores={r['name']:float(r['hb']) for r in events}
assert all(max(scores[r['first']],scores[r['second']])>=.1 for r in rows(social/'switches.csv'))
assert (lab/'social/events.csv').read_bytes()==(social/'events.csv').read_bytes()
d=json.loads((lab/'social/data.js').read_text().removeprefix('const D=').strip().rstrip(';'))
assert {e['name'] for e in d['events']}==set(scores)
assert len(rows(lab/'annotations.csv'))==1730
assert len({r['canonical'] for r in rows(lab/'annotations.csv')})==1712
for p in root.rglob('*.ipynb'):
    for c in json.loads(p.read_text())['cells']:
        assert not c.get('outputs')
for p in lab.rglob('*.zip'):
    with zipfile.ZipFile(p) as z:
        assert z.testzip() is None
for p in (root/'work/social').glob('*.py'):
    ast.parse(p.read_text())
print('PASS: 1,730 annotations, 598 source estimates, 4,348 contexts, 3 flagged switches, notebooks and audit archives')

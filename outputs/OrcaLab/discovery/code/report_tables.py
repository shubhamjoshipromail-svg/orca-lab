from pathlib import Path
import csv
names={'perch':'Perch 2','aves':'ESP-AVES2 Bio B0','orca':'ORCA-FEATURE (local)'}
b=list(csv.DictReader(open('benchmark.csv')))
t=list(csv.DictReader(open('transfer.csv')))
assert len(b)==9 and len(t)==6
lines=['','| Encoder | Correct, 447 calls | Macro recall | Roberts Bank S01 AUC | East Point S01 AUC |','|---|---:|---:|---:|---:|']
for n,name in names.items():
 r=next(x for x in b if x['model']==n and x['site']=='all')
 auc=[float(next(x['auc'] for x in t if x['model']==n and x['site']==s)) for s in ['RB','EP']]
 lines.append(f"| {name} | {r['correct']} ({float(r['accuracy']):.1%}) | {float(r['macro_recall']):.1%} | {auc[0]:.3f} | {auc[1]:.3f} |")
lines+=['','AUC is a ranking measure. A value of 0.5 is chance. These tests have different control classes. They do not measure open-ocean detection against arbitrary background sounds. Differences between encoders are descriptive, with no claim of statistical superiority.','']
p=Path('Report.md')
s=p.read_text().replace('Code/boundaries.py','code/boundaries.py')
if '| Encoder |' not in s:s=s.replace('## Encoder comparisons','## Encoder comparisons\n'+'\n'.join(lines))
p.write_text(s)

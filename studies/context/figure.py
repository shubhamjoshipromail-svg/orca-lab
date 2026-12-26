from score import pd,aggregate
from pathlib import Path

s = pd.read_csv('summary.csv').query("scope=='cross'").pivot(index='model',columns='metric',values='score')
s.loc['fixed'] = aggregate(pd.read_csv('fixed.csv').query("scope=='cross'"))
e = pd.read_csv('expanded.csv').query("sample=='all'").set_index('model')
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="570" viewBox="0 0 900 570"><rect width="900" height="570" fill="#f5f8fa"/>']

def text(x,y,t,size=16,bold=400):
    svg.append(f'<text x="{x}" y="{y}" fill="#132f41" font-family="Arial,sans-serif" font-weight="{bold}" font-size="{size}">{t}</text>')

text(25,37,'Which call matches across recording sites?',26,700)
text(25,68,'Weighted success (%)   /   Dark tick marks 50%   /   Each column asks a different question',16)
for x,title in zip([245,465,685],['Conflicting context','Common gallery','Joint assignment']):
    text(x,112,title,17,700)
for y,title,data,models in [(148,'S01 vs S04    /    20 recordings',s,[('duration','Duration alone'),('perch','Perch 2'),('fixed','Perch 2 · middle 400 ms'),('aves','AVES2 B0'),('orca','Local ORCA-FEATURE')]),(389,'26 other call-type pairs    /    41 recordings',e,[('duration','Duration alone'),('center','Perch 2 · middle 400 ms'),('before','Perch 2 · prior 400 ms')])]:
    text(25,y,title,18,700)
    for k,label in models:
        y+=40
        text(25,y,label)
        for x,metric in zip([245,465,685],['conflict','gallery','assignment']):
            v = data.loc[k,metric]
            color = {'duration':'#ac5b22','before':'#768793'}.get(k,'#007b78')
            svg.append(f'<rect x="{x}" y="{y-15}" width="140" height="16" fill="#dfe7eb"/><rect x="{x}" y="{y-15}" width="{140*v}" height="16" fill="{color}"/><path d="M{x+70} {y-18}v22" stroke="#152c40" stroke-width="2"/>')
            text(x+148,y,f'{100*v:.1f}',15)
text(25,549,'Recordings and calls recur across comparisons. Results describe these samples only.',15)
Path('figure.svg').write_text('\n'.join(svg+['</svg>']))

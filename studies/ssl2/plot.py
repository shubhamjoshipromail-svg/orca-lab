"""Create a compact figure of paired probes and seven-way retrieval."""
from pathlib import Path
import pandas as pd
r=pd.read_csv('results.csv').query("sample=='all'").set_index('model')
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 610" width="1040" height="610"><rect width="1040" height="610" fill="#f4f8f9"/>']
def label(x,y,t,size=16,bold=400):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-family="Arial,sans-serif" font-weight="{bold}" fill="#163346">{t}</text>')
def dot(x,y,color):
    svg.append(f'<circle cx="{x:.2f}" cy="{y}" r="6" fill="{color}"/>')
label(30,44,'What can an encoder reveal about a recording?',28,700)
label(30,75,'Same 240 calls   /   Seven choices per query   /   Percentage scores balanced by date, class and site',17)
label(220,123,'Site decoding',19,700)
label(510,123,'Call retrieval',19,700)
label(805,123,'Label changes',19,700)
teal,amber='#00756f','#be5319'
for x,title,c in [(222,'Original',teal),(335,'Added',amber),(512,'Original',teal),(627,'Both',amber),(807,'After swap',amber)]:
    dot(x,151,c)
    label(x+12,156,title,15)
names={'full':'SSL · full pool','small':'SSL · 191 files','init':'Random CNN','shape':'Shape branch','perch':'Perch 2','aves':'AVES2 B0'}
for i,(key,title) in enumerate(names.items()):
    y=200+i*54
    label(28,y+5,title,18,700 if i==0 else 400)
    for x,cols,limit in [(215,['site16','donor16'],1),(507,['field','field_both'],.55),(800,['field_flip'],1)]:
        end=x+155
        svg.append(f'<path d="M{x} {y}H{end}" stroke="#bdcfd6" stroke-width="2"/>')
        if x==215:svg.append(f'<path d="M{x+77.5} {y-10}v20" stroke="#788995" stroke-dasharray="2 2"/>')
        for j,k in enumerate(cols):
            val=r.loc[key,k]
            yy=y if len(cols)==1 else y+(-7 if j==0 else 7)
            dot(x+val*155/limit,yy,teal if j==0 and len(cols)>1 else amber)
            label(end+12,yy+5,f'{100*val:.1f}',14)
for x,lim in [(215,100),(507,55),(800,100)]:
    label(x,506,'0',13)
    label(x+140,506,str(lim)+'%',13)
label(29,546,'Original and added site probes predict different sources. The dotted mark indicates 50% chance.',16)
label(29,573,'Both counts correct matches under both backgrounds. Fewer label changes can include stable mistakes.',16)
Path('matched.svg').write_text('\n'.join(svg+['</svg>']))

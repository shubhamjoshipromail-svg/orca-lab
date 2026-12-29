"""Render the seven-page Markdown manuscript with embedded open fonts."""
from pathlib import Path
import re
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.lib.colors import HexColor
from matplotlib import get_data_path
from xml.sax.saxutils import escape
for k,filename in [('body','DejaVuSerif'),('title','DejaVuSans-Bold'),('sans','DejaVuSans')]:
    pdfmetrics.registerFont(TTFont(k,str(Path(get_data_path())/'fonts/ttf'/(filename+'.ttf'))))
pages=Path('manuscript.md').read_text().split('\n---\n')
c=Canvas('manuscript.pdf',pagesize=(612,792))
c.setTitle(pages[0].splitlines()[0][2:])
c.setAuthor('Orca Lab | Working draft')
navy='#163044'
teal='#00685e'
muted='#405968'
w=506
def txt(x,y,s,font='sans',size=8,color=muted):
    c.setFillColor(HexColor(color));c.setFont(font,size);c.drawString(x,y,s)
def para(s,font,size,leading,color,after):
    global y
    s=re.sub(r'\[([^\]]+)\]\((https://[^)]+)\)',r'<link href="\2" color="#00685e">\1</link>',escape(s))
    p=Paragraph(s,ParagraphStyle('x',fontName=font,fontSize=size,leading=leading,textColor=HexColor(color)))
    y-=p.wrap(w,1000)[1]
    p.drawOn(c,53,y)
    y-=after
for i,page in enumerate(pages,1):
    txt(53,755,'ORCA LAB     /     BIOACOUSTICS', 'title',8,teal)
    txt(430,755,'RESEARCH ARTICLE    •    DRAFT',size=7.5)
    c.setStrokeColor(HexColor('#afc6c6'));c.line(53,744,559,744)
    c.line(53,45,559,45)
    txt(53,29,'Acoustic retrieval in killer whale recordings     /     Working paper',size=7.7)
    txt(524,29,f'{i:02d}  /  07','title',8,teal)
    y=727
    for s in page.strip().split('\n\n'):
        if s.startswith('# '):para(s[2:],'title',23.8,28,navy,11)
        elif s.startswith('## '):para(s[3:],'title',15.4,20,navy,10)
        elif s.startswith('### '):para(s[4:],'title',11.1,15,teal,6)
        elif s.startswith('!['):
            h=w*3.15/8.6
            y-=h
            c.drawImage('overlap.png',53,y,w,h)
            y-=5
        elif s.startswith('*'):para(s[1:-1],'sans',11.6 if i==1 else 9.1,15 if i==1 else 12.5,teal if i==1 else muted,12)
        elif s.startswith('|'):
            for j,line in enumerate(s.splitlines()):
                if j==1:continue
                cells=line.strip('|').split('|')
                widths=[108,87,85,105,121]
                y-=20
                c.setFillColor(HexColor(navy if j==0 else ('#e6f1ef' if j%2==0 else '#f4f7f8')))
                c.rect(53,y,w,20,fill=1,stroke=0)
                for k,cell in enumerate(cells):
                    txt(60+sum(widths[:k]),y+6,cell,'title' if j==0 else 'sans',8.5 if j==0 else 9.3,'#ffffff' if j==0 else navy)
            y-=8
        elif s.startswith('['):para(s,'sans',9.75,13.4,navy,7)
        else:para(s,'body',10.65,15.25,navy,9)
    print(i,round(y))
    c.showPage()
c.save()

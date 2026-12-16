import csv,glob,collections,json
from pathlib import Path
import soundfile as sf
files={i['name'].split('/')[-1]:i for i in json.load(open('files.json'))['items']}
rows=list(csv.DictReader(open('../outputs/OrcaLab/annotations.csv')))
p={i['Soundfile']:sf.info('wav/'+i['Soundfile']) for i in {r['Soundfile']:r for r in rows}.values() if Path('wav',i['Soundfile']).exists()}
print(len(p),len(set(files[f]['md5Hash'] for f in p)),collections.Counter((v.samplerate,v.channels) for v in p.values()))
short=[(r['id'],r['Soundfile'],round(float(r['FileEndSec'])-p[r['Soundfile']].duration,4)) for r in rows if r['Soundfile'] in p and float(r['FileEndSec'])>p[r['Soundfile']].duration+.00005]
print('short',len(short),short[:6])

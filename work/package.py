from pathlib import Path
import json,csv,shutil
o=Path('../outputs/OrcaLab')
d=o/'pipeline';d.mkdir(exist_ok=True)
for n in ['process','analyze','enhanced','agreement']:
 s=Path(n+'.py').read_text().replace("Path('../outputs/OrcaLab')","Path('..')").replace("Path('wav',","Path('../recordings',").replace("Path('wav',name)","Path('../recordings',name)").replace("pd.read_csv('../outputs/srkw_candidates.csv')","pd.read_csv('../annotations.csv')").replace("df.to_csv(out/'annotations.csv',index=False)","").replace("if groups:time.sleep(2)","if groups:raise FileNotFoundError(list(groups))")
 (d/(n+'.py')).write_text(s)
shutil.copy('perch.onnx',d/'perch.onnx')
names={r['Soundfile'] for r in csv.DictReader(open(o/'annotations.csv'))}
with open(o/'sources.csv','w') as f:
 w=csv.writer(f);w.writerow(['filename','bytes','md5_base64','url'])
 for i in json.load(open('files.json'))['items']:
  name=i['name'].split('/')[-1]
  if name in names:w.writerow([name,i['size'],i['md5Hash'],'https://storage.googleapis.com/noaa-passive-bioacoustic/'+i['name']])

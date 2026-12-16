from pathlib import Path
import json,base64,io,zipfile
out=Path('../../outputs/OrcaLab/forecast')
cells=[]
def add(s,kind='code'):
 cells.append(dict(cell_type=kind,metadata={},source=s.splitlines(keepends=True),**(dict(execution_count=None,outputs=[]) if kind=='code' else {})))
add("""# OrcaLab · Can sound forecast a descent?
Run on a fresh Colab CPU runtime with at least 32 GB temporary storage. This notebook downloads 56 public files (27.66 GB), checks MD5 hashes, decodes DTAG-2 audio, and fits the locked models. No Google Drive mount is needed. Keep the downloaded results before the runtime is released.

Tennessen et al. 2024 · [calibrated motion](https://zenodo.org/records/13308835) · [2010 audio](https://zenodo.org/records/13333019) · [2014 audio](https://zenodo.org/records/13328931). CC BY 4.0. Detector weights come from East Point annotations and same-file gap controls. A call-like signal can come from another whale, vessels or tag artifacts.
""",'markdown')
add(Path('protocol.md').read_text(),'markdown')
z=io.BytesIO()
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as f:
 for p in sorted((out/'code').iterdir()):
  if p.is_file():f.write(p,p.name)
add("""import base64,io,zipfile,hashlib,shutil,sys,subprocess,time,csv,requests,concurrent.futures as cf
from pathlib import Path
base=Path('/content/orcalab')
lab=base/'analysis'
root=base/'recordings'
for p in (lab,root):p.mkdir(parents=True,exist_ok=True)
# Self-contained frozen source, weights and public data inventory
bundle=base64.b64decode('"""+base64.b64encode(z.getvalue()).decode()+"""')
with zipfile.ZipFile(io.BytesIO(bundle)) as archive: archive.extractall(lab)
for line in (lab/'lock.sha256').read_text().splitlines():
    digest,name=line.split()
    assert hashlib.sha256((lab/name).read_bytes()).hexdigest()==digest
rows=list(csv.DictReader((lab/'tag_manifest.csv').open()))
assert len(rows)==56
assert shutil.disk_usage(root).free>sum(int(r['bytes']) for r in rows if not (root/r['file']).exists())+3e9
print('Locked source verified')""")
add("""def download(r):
    p=root/r['file']
    def valid(q):
        if not q.exists() or q.stat().st_size!=int(r['bytes']):return False
        with q.open('rb') as src:return 'md5:'+hashlib.file_digest(src,'md5').hexdigest()==r['checksum']
    if valid(p):return
    tmp=p.with_suffix('.part')
    for attempt in range(5):
        try:
            with requests.get(r['url'],stream=True,timeout=120) as res:
                res.raise_for_status()
                with tmp.open('wb') as dst:
                    for chunk in res.iter_content(262144):dst.write(chunk)
            assert valid(tmp)
            tmp.replace(p)
            print('Verified',p.name,flush=True)
            return
        except Exception:
            if attempt==4:raise
            time.sleep(20*(attempt+1))
with cf.ThreadPoolExecutor(6) as pool:
    list(pool.map(download,rows))""")
add("""subprocess.run([sys.executable,'worker.py',str(root)],cwd=lab,check=True)
import pandas as pd
display(pd.read_csv(lab/'scores.csv'))
display(pd.read_csv(lab/'alignment.csv'))
print((lab/'result.json').read_text())""")
add("""from google.colab import files
with zipfile.ZipFile(base/'forecast.zip','w',zipfile.ZIP_DEFLATED) as results:
    for pattern in ['predictions.csv','scores.csv','result.json','parameters.json','alignment.csv','*.ok','lock.sha256']:
        for p in lab.glob(pattern):results.write(p,p.name)
files.download(str(base/'forecast.zip'))""")
out.joinpath('OrcaForecast.ipynb').write_text(json.dumps(dict(nbformat=4,nbformat_minor=4,metadata=dict(kernelspec=dict(name='python3',display_name='Python 3')),cells=cells),indent=1))
for cell in cells:
 if cell['cell_type']=='code':compile(''.join(cell['source']),'notebook','exec')

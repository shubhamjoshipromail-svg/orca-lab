from pathlib import Path
import subprocess,time,sys,hashlib,csv,os
root=Path(sys.argv[1]).resolve()
subprocess.run(['cc','-O3','decode.c','-o','decode'],check=True)
for line in open('lock.sha256'):
 digest,f=line.split()
 assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==digest
rows=list(csv.DictReader(open('tag_manifest.csv')))
done=set()
while len(done)<len(rows):
 for r in rows:
  f=root/r['file']
  if f.name in done or not f.exists():continue
  with open(f,'rb') as stream:assert hashlib.file_digest(stream,'md5').hexdigest()==r['checksum'][4:]
  done.add(f.name)
 if len([k for k in done if k.endswith('.mat')])==5:
  subprocess.run([sys.executable,'extract.py',str(root)],check=True)
 if len(done)<len(rows):time.sleep(30)
subprocess.run([sys.executable,'score.py'],check=True)

import sys,subprocess,hashlib
from pathlib import Path
for l in open('freeze.sha256'):
 h,f=l.split();assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h
for script in ['get.py','study.py','render.py']:subprocess.run([sys.executable,'-u',script],check=True)

import requests,hashlib
from pathlib import Path
a=Path('../../../work/av.safetensors')
if not a.exists():
 a.parent.mkdir(exist_ok=True,parents=True)
 r=requests.get('https://huggingface.co/EarthSpeciesProject/esp-aves2-effnetb0-bio/resolve/main/esp-aves2-effnetb0-bio.safetensors',timeout=180)
 r.raise_for_status()
 a.write_bytes(r.content)
assert hashlib.sha256(a.read_bytes()).hexdigest()=='e34db5a8951f28f4d90cb06b396f4a4e716dd79e48a54e672017d832804868d7'

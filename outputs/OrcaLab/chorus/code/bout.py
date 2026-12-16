import requests,soundfile as sf,numpy as np,pandas as pd,hashlib,base64
from pathlib import Path
from scipy.signal import resample_poly
O=Path('../../outputs/OrcaLab/chorus')
f=pd.read_csv(O/'classified.csv').query("group=='B525'").file.iloc[0]
p=Path(f)
if not p.exists():
 a=requests.get('https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2027/dclde_2027_killer_whales/simres/audio/eastpoint/'+f,timeout=100);a.raise_for_status()
 assert base64.b64encode(hashlib.md5(a.content).digest()).decode() in a.headers['x-goog-hash'];p.write_bytes(a.content)
import json
assert hashlib.sha256(p.read_bytes()).hexdigest()==dict((r[0],r[1]) for r in json.load(open(O/'hashes.json')))[f]
y,s=sf.read(f,start=64*128000,stop=98*128000)
x=resample_poly(y,3,16)
sf.write(O/'bout.wav',.9*x/max(abs(x)),24000)

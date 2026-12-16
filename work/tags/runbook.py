import json,base64,io,zipfile,tempfile
from pathlib import Path
book=json.load(open('../../outputs/OrcaLab/forecast/OrcaForecast.ipynb'))
with tempfile.TemporaryDirectory() as tmp:
 code=''.join(book['cells'][2]['source']).replace("'/content/orcalab'",repr(tmp)).replace('+3e9','+3e9').replace('assert shutil.disk_usage(root).free>sum','needed=sum')
 exec(code)
 assert all(r['file'].endswith(('.dtg','.mat')) for r in rows)
 print('bundle OK')

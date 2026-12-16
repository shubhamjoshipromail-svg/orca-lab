from pathlib import Path
import pandas as pd,json
out=Path('../../outputs/OrcaLab/switches')
p=pd.read_csv('predictions.csv')
d=pd.read_csv(out/'delays.csv')
home=out.parent/'index.html'
if 'switches/index' not in home.read_text():home.write_text(home.read_text().replace('<a href="chorus/index.html">','<a href="switches/index.html">Switches &amp; Norway ↗</a> &nbsp; <a href="chorus/index.html">'))
(out/'index.html').write_text(Path('template.html').read_text().replace('ROWS_JSON',p[['date','site','current','next','y','end','base','history','gain','file']].to_json(orient='records')).replace('TIMING_JSON',d.values.tolist().__str__()))

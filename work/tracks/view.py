from evaluate import *
d=pd.read_csv(out/'seconds.csv')
v=pd.read_csv(out/'strict.csv')
d['strict']=v.hit; d['strict_track']=v.track
data=[]
for i in ids:
 g=d[d.id==i]
 data.append(dict(id=i,name=meta[i][3],time=g.startUTC.iloc[0],events=json.loads(g[['second','azimuth','range_m','hb','tone','hit','strict','track','strict_track']].round(4).to_json(orient='records'))))
(out/'index.html').write_text(Path('page.html').read_text().replace('DATAGOESHERE',json.dumps(data)))
home=out.parent/'index.html'
if 'tracks/index' not in home.read_text():home.write_text(home.read_text().replace('<a href="switches/index.html">','<a href="tracks/index.html">Norway tracks ↗</a> &nbsp; <a href="switches/index.html">'))

from multi import *
a=pd.read_csv(out/'samefile_checks.csv')
data=a[['id','t','file','isS01_A','azA','azB','beamA','beamB','correct']].round(4).to_json(orient='records')
(out/'index.html').write_text(Path('overlap.html').read_text().replace('MIXTURES',data))
home=out.parent/'index.html'
if 'overlap/index' not in home.read_text():home.write_text(home.read_text().replace('<a href="tracks/index.html">','<a href="overlap/index.html">Overlapping calls ↗</a> &nbsp; <a href="tracks/index.html">'))

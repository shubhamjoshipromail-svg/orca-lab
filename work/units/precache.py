from obtain import *
import random,threading
tls=threading.local()
def reused(*args,**kw):
 if not hasattr(tls,'s'):tls.s=requests.Session()
 return tls.s.get(*args,**kw)
requests.get=reused
q=[g for _,g in a.groupby('file')];random.Random(41).shuffle(q)
rest=[g for g in q[:30:-1] if g.site.iloc[0] in ['BP','RB'] or Path('../flac' if g.site.iloc[0]=='EP' else '../lime',g.file.iloc[0]).exists()]
with cf.ThreadPoolExecutor(3) as ex:list(ex.map(task,rest))

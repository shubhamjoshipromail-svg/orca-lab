from fetch import *
with getfile() as f:
 print(f.attrs['content_summary'],f.attrs['deployment_summary'])
 for k,g in f['recorders'].items():
  print(k,list(g))
  for n,h in g.items():print(n,str(h),getattr(h,'chunks',None))

from remote import *
def opened():return h5py.File(F('emissions.hdf5',7566064002),'r')
if __name__=='__main__':
 with opened() as f:
  g=f['emissions'];print(list(g)[:10]);s=g[list(g)[0]];print(list(s)[:10],str(dict(s.attrs))[:800])
  for k in list(s)[:6]:
   t=s[k];print(k,getattr(t,'shape',None),list(t.attrs)[:8],list(t)[:5] if isinstance(t,h5py.Group) else '')

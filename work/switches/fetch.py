from lib import *
import h5py,io,os,time
class F(io.RawIOBase):
 def __init__(self,p,n):
  self.p,self.n,self.pos=p,n,0
  self.d=Path(p.split('/')[-1]+'.cache');self.d.mkdir(exist_ok=True)
 def seek(self,a,w=0):self.pos=[0,self.pos,self.n][w]+a;return self.pos
 def tell(self):return self.pos
 def readinto(self,b):
  start=self.pos; end=min(start+len(b),self.n)
  while self.pos<end:
   i=self.pos//1048576*1048576;j=min(i+1048576,self.n)
   out=self.d/str(i)
   if not out.exists():
    for k in range(4):
     try:
      r=requests.get(url+self.p,auth=auth,headers={'Range':f'bytes={i}-{j-1}'},stream=True,timeout=50)
      assert r.status_code==206 and r.headers['content-range']==f'bytes {i}-{j-1}/{self.n}',(r.status_code,r.headers)
      x=r.content;assert len(x)==j-i;tmp=out.with_suffix(str(".")+str(os.getpid()));tmp.write_bytes(x);tmp.replace(out);break
     except Exception:
      if k==3:raise
      time.sleep(1)
   t=min(j,end);b[self.pos-start:t-start]=out.read_bytes()[self.pos-i:t-i];self.pos=t
  return end-start
def getfile():
 p,n=next(l.split() for l in open('r.txt') if '12-21--09-37' in l)
 return h5py.File(F(p,int(n)),'r')
if __name__=='__main__':
 with getfile() as f:
  print(list(f),list(f.attrs))
  def show(k,g):print(k,g,getattr(g,'chunks',None))
  f.visititems(show)

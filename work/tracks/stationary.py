from localize import *
def audit(i):
 q=[np.load(f'{i}{k}.npz') for k in 'ABCD']
 x=np.stack([v['x'] for v in q],1)
 d=pd.read_csv(f'sources{i}.csv')
 rows=[]
 for r in d.itertuples():
  if r.shift:continue
  seg=x[fs*r.second:fs*(r.second+1)]
  h=np.r_[0,-np.rint(np.array([r.ab,r.ac,r.ad])*20).astype(int)];h-=min(h)
  n=fs-h.max()
  if n<4000:continue
  u=np.stack([seg[j:j+n,k] for k,j in enumerate(h)])
  _,_,z=signal.stft(u,fs,nperseg=512,noverlap=312,padded=False,boundary=None)
  z=abs(z[:,30:211,:])**2
  shared=np.sort(10*np.log10((z+1e-18)/(np.median(z,axis=1,keepdims=True)+1e-18)),axis=0)[1]
  freq=shared.argmax(0);ids=freq[shared.max(0)>17]
  if len(ids):
   mode=np.bincount(ids).argmax()
   rows.append([i,r.second,(mode+30)*fs/512,(abs(ids-mode)<=1).mean(),len(ids)])
 out=pd.DataFrame(rows,columns=['id','second','peakHz','fixedFraction','strongFrames'])
 print(i,out.peakHz.value_counts().head(3).to_dict(),out.fixedFraction.median())
 return out
if __name__=='__main__':
 pd.concat([audit(i) for i in sys.argv[1:]]).to_csv('freq.csv',index=False)

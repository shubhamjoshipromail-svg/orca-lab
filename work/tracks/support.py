from replicate import *
# Conditional test of a fixed six-delay template. Local hydrophone offsets are bounded by 0.5 m per buoy.
def check():
 templ=pd.read_csv('sources65.csv').set_index('second')
 records=[]
 for c in chs[1:]:
  x=signal.resample_poly(getarray(c),1,5,axis=0)
  for t in range(90,136):
   y=phase(x[(t-88)*fs:(t-87)*fs])
   R=abs(fft.irfft(y[:,I]*y[:,J].conj(),axis=0))
   R/=np.sqrt(np.mean(R**2,axis=0,keepdims=True))
   for j in [113,118]:
    delays0=np.rint(20*templ.loc[j,['ab','ac','ad','bc','bd','cd']].values).astype(int)
    peaks=R[(delays0[None,:]+np.arange(-16,17)[:,None])%len(R),np.arange(6)].max(0)
    records.append([c,t,j,np.median(peaks),sum(peaks>=4.2),*peaks])
 d=pd.DataFrame(records,columns='subarray second template median strong ab ac ad bc bd cd'.split())
 d.to_csv(out/'locked_delays.csv',index=False)
 for j,g in d.groupby('template'):
  scores=g.groupby('second')['median'].median()
  print(j,scores.sort_values(ascending=False).head().round(3),g[g.second.isin([113,118])].iloc[:,:5].round(2))
if __name__=='__main__':check()

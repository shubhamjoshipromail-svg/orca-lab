from geometry import *
# Same windows and pass rule. Replace every receiver with a different time within its clip.
with open('null36.csv','w') as out:
 w=csv.writer(out);w.writerow(['file','t','mode','fit','median_peak_over_floor'])
 for path in sorted(Path('.').glob('2023-*.npz')):
  y=np.load(path)['x']
  for t in range(0,25,3):
   for mode in ['aligned','offset']:
    a=np.stack([np.roll(y[:,j],(j*4 if mode=='offset' else 0)*20000)[t*20000:(t+6)*20000] for j in range(7)],1)
    d=distances(tg,edges(a,train))
    n=len(a);h=rfft(a*windows.tukey(n,.15)[:,None],n*2,axis=0);h/=np.maximum(np.abs(h),1e-9)
    freq=np.arange(n+1)*10000/n;h[(freq<1200)|(freq>8200),:]=0
    ratios=[]
    for i,j in train:
     L=int((np.linalg.norm(P[j]-P[i])/1430+.03)*20000)
     c=np.abs(irfft(h[:,j]*h[:,i].conj()));v=np.r_[c[-L:],c[:L+1]]
     ratios.append(v.max()/np.median(v))
    w.writerow([path.stem,t,mode,(d<=.012).sum(0).max(),np.median(ratios)])

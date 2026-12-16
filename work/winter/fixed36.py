from scan36 import *
f='2023-12-17--06-20-00'
x=sf.read(f+".flac",dtype="float32")[0]
X=grid[(abs(grid-[5570,-920])<=250).all(1)]
T=times(X);counts=[]
for r in csv.DictReader(open('wide36.csv')):
 if r['file']!=f or not r['x']:continue
 a=x[int(r['t'])*20000:][:120000]
 n=(distances(T,edges(a,train))<=.012).sum(0)
 h=(distances(T,edges(a,valid)).reshape(2,5,-1)<=.012).sum(1)
 counts.append(np.where(h.min(0)>=2,n,0))
C=np.array(counts).T
np.savetxt('fixed36.csv',np.c_[X,C],fmt='%d',delimiter=',',header='x,y,t0,t12,t18,t24,t36,t48',comments='')
for k in [7,6,5]:
 print(k,(C.min(1)>=k).sum(),np.c_[X,C][C.min(1)>=k][:3])
print('max simultaneous',((C>=7).sum(1)).max())

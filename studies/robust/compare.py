from train import d, probe, pd, np, root, keep
from audio import extra

z=np.vstack((np.load(root/'perch.npy')[122:],np.load(root/'extra_perch.npy')[:len(extra)]))[keep]
cache=np.load('noisy.npz')
assert np.array_equal(cache['ids'],d.id)
rows=[]
for site in sorted(d.site.unique()):
    tr=(d.site!=site).to_numpy()
    for timed in [False,True]:
        p=probe(z,cache['z'],tr,timed)
        for i,a,b in zip(np.flatnonzero(~tr),*p):
            rows.append([d.id[i],'perch'+('+time' if timed else ''),a,b])
res=pd.DataFrame(rows,columns=['id','model','clean','noise'])
for label,old in [('perch','perch'),('perch+time','both')]:
    q=res[res.model==label].merge(pd.read_csv('predictions.csv'),on='id')
    assert np.max(abs(q.clean-q[old]))<.0001
res.to_csv('perch.csv',index=False,float_format='%.10f')

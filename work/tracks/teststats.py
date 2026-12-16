from multi import *
d=pd.read_csv('epclips.csv')
a=pd.read_csv(out/'samefile.csv')
a['file']=d.file.values[a.clipA];assert (a.file==d.file.values[a.clipB]).all()
a['overlap']=(np.minimum(d.end.values[a.clipA],d.end.values[a.clipB])-np.maximum(d.start.values[a.clipA],d.start.values[a.clipB]))>0
a['correct']=(a.beamA>a.beamB)==a.isS01_A
print('raw overlap',a.overlap.sum(),'unique clips',len(set(a.clipA)|set(a.clipB)))
b=a[~a.overlap].dropna().groupby('file').correct.agg(['sum','size'])
print(b.to_string());print(b.sum())
diff=(2*b['sum']-b['size']).to_numpy();stats=np.array(list(itertools.product([-1,1],repeat=len(diff))))@diff
print('file sign flip',np.mean(stats>=diff.sum()))
a.to_csv(out/'samefile_checks.csv',index=False)

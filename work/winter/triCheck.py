from scan36 import *
with open('triCheck.csv','w') as out:
 w=csv.writer(out);w.writerow('file group t count angle u v w target'.split())
 for path in sorted(Path('.').glob('2023-*.npz')):
  f=path.stem
  for k in [0,4]:
   target=''
   if f in names:
    with opened() as h:
     q=np.array([h['emissions/'+emits[names.index(f)]].attrs[j] for j in 'xy'])
     target=np.degrees(np.arctan2(*(q-P[k:k+3,:2].mean(0))))%360
   for t,y in enumerate(np.load(path)['x'].reshape(-1,20000,7)):
    w.writerow([f,'AB'[k//4],t,*triad(y,k),target])

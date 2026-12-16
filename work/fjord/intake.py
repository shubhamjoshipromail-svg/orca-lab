import zipfile,pathlib,time,shutil,os
from pathlib import Path
exec(open('../tracks/screen.py').read().split('for _ in range(1400)')[0])
from localize import process
for _ in range(1600):
 for name in ['fjord4.zip','fjord5.zip','fjordfix.zip']:
  z=Path.home()/'Downloads'/name
  if z.exists() and zipfile.is_zipfile(z):
   with zipfile.ZipFile(z) as f:
    for i in [17,58,60,61,39,44,10,11,30,57]:
     for k in 'ABCD':
      p=f'{i}{k}.npz'
      if p in f.namelist() and not Path(p).exists():
       assert f.getinfo(p).file_size<20000000
       f.extract(p)
 for i in [3,12,85,9,23,31,65,17,58,60,61,39,44,10,11,30,57]:
  if Path(f'sources{i}.csv').exists():continue
  for k in 'ABCD':
   f=f'{i}{k}.npz'
   if os.path.exists(f) and not os.path.exists(f+'.npy') and time.time()-os.stat(f).st_mtime>1:
    print(f,flush=True);np.save(f+'.npy',screen(sig.resample_poly(np.load(f)['x'],1,2)))
  if all(Path(f'{i}{k}.npz.npy').exists() for k in 'ABCD'):
   process(i)
 if len(glob.glob('sources*.csv'))==17:break
 time.sleep(3)

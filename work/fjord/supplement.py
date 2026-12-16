from pathlib import Path
import zipfile,time,os
exec(open('../tracks/screen.py').read().split('for _ in range(1400)')[0])
z=Path.home()/'Downloads/fjord5.zip'
while not (z.exists() and zipfile.is_zipfile(z)):time.sleep(3)
with zipfile.ZipFile(z) as f:
 for i in (30,11,10,44,39):
  for k in 'DCBA':
   p=f'{i}{k}.npz'
   if not Path(p).exists():
    assert f.getinfo(p).file_size<20000000
    tmp=Path(p+'.tmp');tmp.write_bytes(f.read(p));tmp.replace(p)
   if Path(p+'.npy').exists():continue
   print(p)
   y=screen(sig.resample_poly(np.load(p)['x'],1,2))
   np.save('tmp.npy',y)
   if not Path(p+'.npy').exists():os.replace('tmp.npy',p+'.npy')

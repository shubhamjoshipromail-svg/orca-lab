from sample import *
name='2023-12-17--06-20-00'
r=requests.get(url+'BottomHydrophones/flac/'+name+'.flac',auth=auth,headers={'Range':'bytes=0-75999999'},timeout=120)
assert r.status_code==206
f=sf.SoundFile(io.BytesIO(r.content))
x=np.vstack([sig.resample_poly(f.read(1000000,dtype='float32'),1,10,axis=0) for _ in range(12)])
assert x.shape==(1200000,7)
sf.write(name+'.flac',x,20000,subtype='PCM_24')

from bench import *
ids=[122+D.index[D.id==id][0] for id in ['RB1350','RB1526']]
for k in ['perch','aves']:
 a=np.load(k+'.npy')
 with torch.inference_mode():a[ids]=globals()[k](np.load('input.npz')['x'][ids])
 np.save(k+'.npy',a)

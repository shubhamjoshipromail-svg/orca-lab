"""Freeze random, scale-control and full encoder feature vectors after training."""
from learn import torch,Encoder,np
torch.set_num_threads(3)
data=dict(np.load('test.npz'))
for label in ('init','small','full'):
    m=Encoder()
    m.load_state_dict(torch.load(label+'.pt',map_location='cpu',weights_only=True))
    m.eval()
    with torch.no_grad():
        z={key:torch.cat([m(x) for x in (torch.tensor(a).float()/3).split(64)]).numpy() for key,a in data.items()}
    np.savez_compressed(label+'.npz',**z)

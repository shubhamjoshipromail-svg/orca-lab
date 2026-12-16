import numpy as np
from features import *
import soundfile as sf
from pathlib import Path
from scipy import signal
# High correlation screens across domains. Does not establish independence.
def signatures(x,s):
 return window(spect(x,s)).reshape(40,2,32,4).mean((1,3))
def norm(a):
 v=np.log(a+1e-7);v-=v.mean(2,keepdims=True)
 v=v.reshape(len(v),-1)
 return v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-8)
t=np.load('train.npz')['X']
a=norm(t.reshape(len(t),40,2,32,4).mean((2,4)))
q=np.load('evaluation/scores.npz')['query']
b=norm(np.stack([signatures(x,16000) for x in q]))
print('maximum normalized 40x32 log spectrum correlation to train',float((b@a.T).max()))

"""Regenerate the 40 selected embeddings from named WAVs, bypassing the caches."""
from score import ROOT, np, pd, select
import sys,os
from pathlib import Path
sys.path.insert(0,str((Path(__file__).resolve().parents[2]/'outputs/OrcaLab/discovery/code')))
os.chdir(ROOT)
import bench
import torch
import soundfile as sf

base = pd.read_csv('manifest.csv')
extra = pd.read_csv('external.csv')
d = pd.concat([base,extra],ignore_index=True)
pairs = select(d)
ix = sorted(set(pairs.i)|set(pairs.j))
samples = []
for r in d.iloc[ix].itertuples():
    x,s = sf.read('audio/'+r.id+'.wav',dtype='float32')
    samples.append(bench.crop(x[3000:3000+round((r.end-r.start)*s)],s))
with torch.inference_mode():
    for name in ['perch','aves','orca']:
        old = np.vstack((np.load(name+'.npy')[122:],np.load('extra_'+name+'.npy')[:len(extra)]))[ix]
        new = getattr(bench,name)(np.stack(samples))
        def norm(x):
            return x/np.linalg.norm(x,axis=1,keepdims=True)
        sim = norm(new)@norm(old).T
        print(name,sim.diagonal().min(),(sim.argmax(1)==np.arange(len(ix))).sum())
        assert sim.diagonal().min()>.9999 and np.array_equal(sim.argmax(1),np.arange(len(ix)))

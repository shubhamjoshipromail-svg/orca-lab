"""Fixed-duration intervention and multi-type sensitivity analysis."""
from score import ROOT, aggregate, select, evaluate, METRICS, combinations, pd, np
import soundfile as sf
import onnxruntime as ort
from scipy.signal import resample_poly

opts = ort.SessionOptions()
opts.intra_op_num_threads = 1
model = ort.InferenceSession(str(ROOT.parent/'pipeline/perch.onnx'),opts,providers=['CPUExecutionProvider'])


def embed(y):
    assert len(y)==6400
    x = np.pad(resample_poly(y.astype('f'),2,1),73600)
    v = model.run(None,{'inputs':x[None,:]})[0][0].astype(float)
    assert np.isfinite(v).all() and np.linalg.norm(v)>0
    return v/np.linalg.norm(v)


def center(x):
    i = (len(x)-6400)//2
    return x[i:i+6400]


def fixed():
    d = pd.concat([pd.read_csv(ROOT/f) for f in ('manifest.csv','external.csv')],ignore_index=True)
    pairs = select(d)
    vectors = {}
    for i in sorted(set(pairs.i)|set(pairs.j)):
        r = d.iloc[i]
        x,s = sf.read(ROOT/'audio'/(r.id+'.wav'),dtype='float32')
        assert s==20000 and x.ndim==1
        vectors[i] = embed(center(resample_poly(x[3000:3000+round((r.end-r.start)*s)],4,5)))
    z = np.zeros((len(d),len(vectors[i])))
    for i,v in vectors.items():
        z[i] = v
    t = evaluate(pairs,{'center':z@z.T})
    t.to_csv('fixed.csv',index=False)
    print(t.groupby('scope')[METRICS+['sites','d1','d2']].apply(aggregate))


def expand():
    d = pd.read_csv(ROOT.parent/'cadence/timing.csv').rename(columns={'current':'label','file':'url'})
    d['id'] = d.index
    d = d[(d.end-d.start>=.4)&(d.start>=.4)]
    groups = {}
    for a,b in combinations(sorted(d.label.unique()),2):
        if (a,b)==('S01','S04'):
            continue
        g = d[d.label.isin([a,b])]
        g = g.groupby('url').filter(lambda f:f.label.nunique()==2)
        if g.site.nunique()<2:
            continue
        p = select(g.replace({'label':{a:'S01',b:'S04'}}))
        if len(p) and p.site.nunique()>1:
            groups[a+'-'+b] = p
    files = pd.concat(groups,names=['labels','file']).rename(columns={'s01':'first','s04':'second'})
    files.to_csv('expanded_files.csv',float_format='%.8f')
    ids = sorted(set(files.i)|set(files.j))
    calls,pre = [],[]
    for i in ids:
        with np.load(ROOT.parents[2]/'work/units/crops'/(d.loc[i,'url']+'.npz')) as f:
            calls.append(embed(center(f['x'+str(i)])))
            pre.append(embed(f['p'+str(i)][-6400:]))
    length = np.log((d.end-d.start).loc[ids].to_numpy())
    matrices = {'duration':-abs(length[:,None]-length),'center':np.array(calls)@np.array(calls).T,
                'before':np.array(pre)@np.array(pre).T}
    trials = []
    for key,p in groups.items():
        p = p.copy()
        for c in ['i','j']:
            p[c] = p[c].map(ids.index)
        t = evaluate(p,matrices).query("scope=='cross'").copy()
        t['labels'] = key
        t['wrong'] = t.groupby(['left','right']).assignment.transform('first')==0
        assert (t[t.model=='duration'].wrong==(t[t.model=='duration'].assignment==0)).all()
        trials.append(t)
    t = pd.concat(trials,ignore_index=True)
    t.to_csv('expanded_trials.csv',index=False)
    out = []
    for key,g in t.groupby(['labels','model']):
        out.append([*key,len(g),*aggregate(g)])
    pd.DataFrame(out,columns=['labels','model','n',*METRICS]).to_csv('by_type.csv',index=False,float_format='%.8f')
    rows = []
    for tag,sub in [('all',t),('duration_wrong',t[t.wrong])]+[('omit_'+s,t[~t.sites.str.contains(s)]) for s in sorted(d.site.unique())]:
        for model,g in sub.groupby('model'):
            vals = [aggregate(x) for _,x in g.groupby('labels')]
            rows.append([tag,model,len(vals),len(g),*np.mean(vals,axis=0)])
    result = pd.DataFrame(rows,columns=['sample','model','types','trials',*METRICS])
    result.to_csv('expanded.csv',index=False,float_format='%.8f')
    print(result.round(3))


if __name__=='__main__':
    fixed()
    expand()

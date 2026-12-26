"""Replay scores without model downloads, plus small falsification tests."""
from score import np, pd, aggregate, null, scores, summarize, select

labels = np.array([0,1,0,1])
files = np.array([0,0,1,1])
for code,expected in [(labels,[1,1,1]),(files,[0,.5,.5]),(np.ones(4),[.5]*3)]:
    assert scores((code[:,None]==code).astype(float))==expected
assert scores(np.eye(4)[[3,2,1,0]])==[.5,0,0]
root = '../../outputs/OrcaLab/discovery/'
data = pd.concat([pd.read_csv(root+f+'.csv') for f in ['manifest','external']],ignore_index=True)
p = select(data)
pd.testing.assert_frame_equal(p,pd.read_csv('pairs.csv',index_col=0),check_names=False,atol=1e-8)
assert len(p)==20 and p.date.nunique()==12 and p.groupby('date').site.nunique().max()==1
t = pd.read_csv('trials.csv')
pd.testing.assert_frame_equal(summarize(t),pd.read_csv('summary.csv'),atol=1e-8)
assert not len(t.query("model=='duration' and assignment==0"))
g = t.query("model=='perch' and scope=='cross'")
dist = null(g)
pd.testing.assert_frame_equal(dist,pd.read_csv('null.csv'),atol=1e-10)
assert dist.loc[dist.score>=aggregate(g).assignment-1e-9,'count'].sum()==8
fixed = pd.read_csv('fixed.csv')
assert np.isclose(aggregate(fixed.query("scope=='cross'")).assignment,.656190476)
trials = pd.read_csv('expanded_trials.csv')
for r in pd.read_csv('expanded.csv').itertuples():
    x = trials[trials.model==r.model]
    if r.sample=='duration_wrong':
        x = x[x.wrong]
    if r.sample.startswith('omit_'):
        x = x[~x.sites.str.contains(r.sample[-2:])]
    assert len(x)==r.trials and x.labels.nunique()==r.types
    assert np.allclose(np.mean([aggregate(v) for _,v in x.groupby('labels')],axis=0),
                       [r.conflict,r.gallery,r.assignment])
print('Context challenge replay passed')

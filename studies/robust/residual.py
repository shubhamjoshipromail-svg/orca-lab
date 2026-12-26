"""Can an independent ridge regression recover duration within a call type?"""
from train import net, torch, spec, wave, d, t, np, root, keep, pd, normalize
from audio import extra
from sklearn.linear_model import Ridge
from scipy.stats import spearmanr

z=np.vstack((np.load(root/'perch.npy')[122:],np.load(root/'extra_perch.npy')[:len(extra)]))[keep]
X=torch.stack([spec(wave(i)) for i in range(len(d))])[:,None]
rows=[]
for site in sorted(d.site.unique()):
    features={'perch':z,'pooled':torch.nn.functional.avg_pool2d(X,4).flatten(1).numpy()}
    with torch.no_grad():
        for seed in (71,72,73):
            m=net()
            m.load_state_dict(torch.load(f'encoder-{site}-{seed}.pt',map_location='cpu',weights_only=True))
            m.eval()
            features[str(seed)]=torch.cat([m[:-1](b) for b in X.split(64)]).numpy()
    for label in ('S01','S04'):
        tr=((d.site!=site)&(d.label==label)).to_numpy()
        test=((d.site==site)&(d.label==label)).to_numpy()
        preds={}
        for name,x in features.items():
            v=normalize(x.astype(float))
            v-=v[tr].mean(0)
            v/=np.sqrt(np.mean(np.sum(v[tr]**2,axis=1)))
            preds[name]=Ridge(alpha=1).fit(v[tr],t[tr]).predict(v[test])
        preds['cnn']=np.mean([preds[str(seed)] for seed in (71,72,73)],axis=0)
        for name in ['perch','pooled','cnn']:
            rows.append([site,label,name,sum(test),spearmanr(preds[name],t[test]).statistic])
out=pd.DataFrame(rows,columns=['site','label','model','calls','rho'])
print(out.pivot(index=['site','label'],columns='model',values='rho').round(3))
print(out.groupby('model').rho.mean())
out.to_csv('recover.csv',index=False,float_format='%.7f')

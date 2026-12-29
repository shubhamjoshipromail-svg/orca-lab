"""Site-balanced condition means and hierarchical sensitivity intervals."""
import pandas as pd,numpy as np
from pathlib import Path
root=Path('scored')
seeds=list(range(201,211))
def read(tag,old=False):
    d=pd.read_csv(root/(('old_' if old else '')+tag+'.csv'))
    if old:
        d['sp']='AK'
        for k in ['first','last','split','copy']:
            d[k]=(d[k]*d.n-1)/(d.n-1)
    else:
        for k in d.columns[5:]:d[k]=(4*d[k]-1)/3
    return d.set_index(['sp','site','date','file']).drop(columns=['n','id'],errors='ignore')
def draw(arr,sites):
    """Repeat the site sample, dates within each selection and matched seed indices."""
    rng=np.random.default_rng(624)
    n=10000
    unique=np.unique(sites)
    nd,ns,nv=arr.shape
    seedw=rng.multinomial(ns,np.ones(ns)/ns,size=n)/ns
    counts=rng.multinomial(len(unique),np.ones(len(unique))/len(unique),size=n)
    mean=[];reps=np.zeros((n,nv))
    for j,k in enumerate(unique):
        y=arr[sites==k]
        mean.append(y.mean((0,1)))
        weights=rng.multinomial(counts[:,j]*len(y),np.ones(len(y))/len(y))/len(y)
        reps+=np.einsum('ij,ik,jkl->il',weights,seedw,y,optimize=True)/len(unique)
    mean=np.stack(mean)
    return mean,np.quantile(reps,[.025,.975],axis=0)
def run():
    summary=[];est=[];byseed=[];slopes=[]
    for old in [False,True]:
        b=read('spectrum',old)
        for sp in b.index.levels[0]:
            ctl=b.loc[sp]
            for model in ['spectrum','paired','global']+([] if old else ['pad','tile']):
                labels=[model+str(s) for s in seeds] if model in ['paired','global'] else [model]
                results=[]
                for tag in labels:
                    x=read(tag,old).loc[sp].loc[ctl.index]
                    v=x.groupby(level=['site','date']).mean()
                    base=ctl.groupby(level=['site','date']).mean()
                    summary.append(dict(sp=sp,model=model,tag=tag,**v.groupby(level='site').mean().mean().to_dict()))
                    if model=='spectrum':continue
                    delta=v-base[v.columns]
                    delta['interaction']=delta['copy']-delta.split
                    if not old and model in ['paired','global']:
                        delta['other']=delta.ind_copy-delta.ind_split
                        delta['mirror_effect']=delta['copy']-delta.mirror
                        delta['background']=delta.offcopy-delta.off
                    byseed.append(dict(sp=sp,model=model,tag=tag,**delta.groupby(level='site').mean().mean().to_dict()))
                    results.append(delta)
                if not results:continue
                for design in (['main','region'] if sp=='KW' else ['main']):
                    def grouped(d):
                        if design=='main':return d
                        return d.rename(index={'HaroStraitNorth':'Haro','HaroStraitSouth':'Haro'},level='site').groupby(level=['site','date']).mean()
                    r=[grouped(z) for z in results]
                    sites=r[0].index.get_level_values('site').to_numpy()
                    cols=['first','last','copy','split','interaction']+[k for k in ['other','mirror_effect','background'] if k in r[0]]
                    y=np.stack([z[cols].values for z in r],axis=1)
                    avg,ci=draw(y,sites)
                    loo=(avg.sum(0)-avg)/(len(avg)-1)
                    for j,k in enumerate(cols):
                        est.append([sp,design,model,k,avg[:,j].mean(),*ci[:,j],loo[:,j].min(),loo[:,j].max()])
                    for site,line in zip(np.unique(sites),avg):
                        slopes.append(dict(sp=sp,model=model,design=design,site=site,**dict(zip(cols,line))))
    pd.DataFrame(est,columns='sp design model endpoint mean low high min_loo max_loo'.split()).to_csv('contrasts.csv',index=False,float_format='%.8f')
    pd.DataFrame(slopes).to_csv('sites.csv',index=False,float_format='%.8f')
    pd.DataFrame(byseed).to_csv('seed_contrasts.csv',index=False,float_format='%.8f')
    s=pd.DataFrame(summary)
    s.to_csv('seed_means.csv',index=False,float_format='%.8f')
    s.drop(columns='tag').groupby(['sp','model']).mean().to_csv('adjusted.csv',float_format='%.8f')
if __name__=='__main__':run()

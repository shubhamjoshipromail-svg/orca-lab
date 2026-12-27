"""Secondary paired check on panels both methods retrieved correctly before mixing."""
from score import pd,np,load,unit,q,panels,labels,weights,models

def panel_results(name):
    v=load(name)
    outcomes=np.empty((len(q),100,3),dtype=bool)
    for site,g in q.groupby('site'):
        refs=panels.loc[panels.query_site==site,labels].to_numpy()
        ix=pd.Series(q.index,index=q.row).loc[refs.ravel()].to_numpy().reshape(refs.shape)
        y=np.array([labels.index(c) for c in g.current])[:,None]
        for j,k in enumerate(['field','fieldBP','fieldLK']):
            sim=unit(v[k][g.index])@unit(v['field']).T
            outcomes[g.index,:,j]=(sim[:,ix].argmax(2)==y)
    return outcomes
out={m:panel_results(m) for m in models}
w=weights(q)[:,None]/100
rows=[]
for left,right in [('full','perch'),('full','small'),('full','init'),('shape','perch'),('aves','perch')]:
    a,b=out[left],out[right]
    shared=a[:,:,0]&b[:,:,0]
    denom=np.sum(w*shared)
    assert denom>0
    rows.append([left,right,int(shared.any(1).sum()),denom,
                 np.sum(w*shared*a[:,:,1:].all(2))/denom,
                 np.sum(w*shared*b[:,:,1:].all(2))/denom])
res=pd.DataFrame(rows,columns=['left','right','calls_with_shared_hits','weighted_coverage','left_retained','right_retained'])
res.to_csv('retention.csv',index=False,float_format='%.8f')
print(res.round(4).to_string(index=False))

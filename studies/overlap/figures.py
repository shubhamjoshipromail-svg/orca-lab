import pandas as pd
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
mpl.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#b6c6cb','axes.labelcolor':'#153746','text.color':'#153746','xtick.color':'#355566','ytick.color':'#355566','axes.titleweight':'bold','axes.titlelocation':'left','axes.titlepad':12})
s=pd.read_csv('summary.csv').set_index(['method','condition'])
colors=['#b04022','#007568','#234874','#877999']
models=['counter','spectrum','perch','full']
names=['Paired CNN','Mean spectrum','Perch 2','Prior CNN']
fig,(a,b)=plt.subplots(1,2,figsize=(8.6,3.15),gridspec_kw={'width_ratios':[1.55,1]})
for i,(m,n,c) in enumerate(zip(models,names,colors)):
    y=s.loc[m].loc[['same','lag150','lag300','lag450','lag600','last']].hit.values*100
    a.plot(range(5),y[:5],color=c,marker=['o','s','^','D'][i],label=n,linewidth=1.9,ms=5)
    a.scatter(5.4,y[-1],color=c,marker=['o','s','^','D'][i],s=27)
a.axhline(31.381,color='#687d83',linestyle=':',linewidth=1)
a.axvline(4.7,color='#c6d4d8',linewidth=1)
a.set_xticks([0,1,2,3,4,5.4],['0','150','300','450','600','Last'])
a.set_ylim(20,100)
a.set_ylabel('Top-1 accuracy (%)')
a.set_xlabel('Candidate start offset (ms)')
a.set_title('A    Retrieval as clips move apart',fontsize=11)
fig.legend(loc='lower center',ncol=4,frameon=False,fontsize=9)
d=pd.read_csv('contrast.csv')
for i,k in enumerate(['HE','KB','MS','RB']):
    v=d[d.site==k].interaction.sort_values().values
    b.scatter(v,i+np.linspace(-.21,.21,len(v)),color='#6da6b5',s=18)
    b.scatter(v.mean(),i,marker='D',color='#142f48',s=30)
b.axvline(0,color='#8c999b',lw=1,ls=':')
b.set_yticks(range(4),['HE','KB','MS','RB'])
b.set_ylim(3.6,-.6)
b.set_xlabel('Adjusted interaction')
b.set_title('B    Dates and site means',fontsize=11)
fig.subplots_adjust(top=.84,bottom=.31,left=.08,right=.975,wspace=.30)
fig.savefig('overlap.png',dpi=240)

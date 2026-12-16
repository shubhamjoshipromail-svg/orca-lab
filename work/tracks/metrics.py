from multi import *
a=pd.concat([pd.read_csv(f'ep{i}.csv') for i in ids if i not in [3,65]])
a.to_csv(out/'stress.csv',index=False)
print(a.groupby('mode')[['matched','waveform','veto','correct','combined','combined_correct']].sum())
print(a.groupby(['mode','level'])[['veto','correct','combined','combined_correct']].sum())
print(a.groupby(['id','mode'])[['veto','correct']].sum())
print(len(set(a.call1)|set(a.call2)))
b=pd.concat([pd.read_csv(f'trial{i}.csv') for i in ids]);b.to_csv(out/'first.csv',index=False)
r=pd.concat([pd.read_csv(f'multi{i}.csv') for i in ids]);r.to_csv(out/'locations.csv',index=False);print(r.groupby('shift').size())

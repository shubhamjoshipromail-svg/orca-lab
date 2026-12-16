import numpy as np,pandas as pd
from pathlib import Path
import json
d=pd.read_csv('events.csv');s=pd.read_csv('strict.csv');q=pd.read_csv('distinct.csv');c=pd.read_csv('counts.csv')
print('distinct adjacencies',q.groupby('screen').distinct.agg(['size','sum']))
print(s.groupby('scope')[['strict_tracks','strict_switches']].sum())
print('non-flagged sessions',d.groupby('id').hb.agg(['min','median','max']))
print('unflagged temporal',sum((d.hb<.1)&(d.temporal>=.8)))
print('overlap',sum((d.status=='candidate')&(d.temporal>=.8)))
print('top pairs',q[q.distinct].sort_values('hb').head(3).to_string(index=False))

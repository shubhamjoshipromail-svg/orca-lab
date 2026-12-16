from pathlib import Path
s=Path('assign.py').read_text().replace('300918','41821')
a=s.index(' p1,p4=');b=s.index(' rows=[]',a)
s=s[:a]+''' pairs=[]
 for f,g in d.groupby('file'):
  pa,pb=[rng.permutation(g.index[g.label==k]) for k in ['S01','S04']]
  pairs.extend(zip(pa,pb))
 rng.shuffle(pairs)
 p1,p4=zip(*pairs)
 print('Matched files',len(pairs))
'''+s[b:]
s=s.replace('range(20)','range(10)').replace('trial=idx*20+j;t=4+j*8','trial=idx*10+j;t=7+j*16\n   if trial>=len(pairs):break').replace("out/'assignment.csv'","out/'samefile.csv'")
s=s.replace('     result.extend', '''     def save(k,y):
      sf.write(out/f'm{trial}-{k}.wav',.92*y/(max(abs(y))+1e-12),fs)
     save('mix',signal.sosfilt(signal.butter(4,700,fs=fs,btype='highpass',output='sos'),z[:,2]))
     for idx2,h in enumerate(hits):
      save(idx2,h['beam']);save('ref'+str(idx2),clean[idx2])
     result.extend''')
Path('matched.py').write_text(s)

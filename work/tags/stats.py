import struct,glob,collections
for f in sorted(glob.glob('*.start'))[::3]:
 b=open(f,'rb').read();i=116;C=collections.Counter();D=collections.Counter()
 while i<len(b)-2000:
  h=struct.unpack_from('>4HI',b,i);d=bin(int.from_bytes(b[i+16:i+16+h[2]],'big')+(1<<(h[2]*8)))[3:];i+=16+h[2]
  if h[1]!=48:continue
  j=436
  for l in range(35):
   k=int(d[j:j+5],2);C[k]+=1
   if k>16 or k<2:D[d[j:j+8]]+=1;break
   j+=5+k*25
  else:D['pass' if d[j:j+20]==format(0x5019,'020b') else 'fail']+=1
 print(f[:11],C.most_common(8),D.most_common(6))

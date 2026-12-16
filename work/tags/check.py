exec(open('try.py').read().split('for n in')[0])
import numpy as np
for d in ds[:12]:
 i=0
 for ch in range(1):
  vals=[]
  for l in range(36):
   k=int(d[i:i+5],2);i+=5
   if not l: print(hex(int(d[i:i+15],2)),end=' ');i+=15;k=16
   if d==ds[8]:print(l,k,i,d[i-5:i+25])
   if k==0 or k>16:print(l,k,i,d[i-5:i+80]);quit()
   for _ in range(25+int(l==0)):
    x=int(d[i:i+k],2);i+=k
    vals.append(x if x<2**(k-1) else x-2**k)
  a=np.array(vals); print(a[:3],a[23:29],a[25]+sum(a[26:]),sum(a[26:]),d[i:i+20],end=' ')
 print(len(d)-i)

import struct,collections
b=open('head','rb').read();i=116;ds=[]
while i<len(b)-1600:
 h=struct.unpack_from('>8H',b,i);d=b[i+16:i+16+h[2]].hex()
 ds.append(bin(int('1'+d,16))[3:]);i+=16+h[2]
for n in [5,10,12,15,20,24,25,30,32,50]:
 for j in range(3,17):
  for plus in [-1,0,1,2]:
   a=[int(d[436+j+n*(int(d[436:441],2)+plus):436+j+n*(int(d[436:441],2)+plus)+5],2) for d in ds]
   if sum(4<=x<=8 for x in a)>28:print(n,j,plus,collections.Counter(a))
for d in ds[:5]:
 i=436;arr=[]
 while i+5<len(d):
  k=int(d[i:i+5],2);i+=5+25*k;arr.append(k)
 print(arr[:15])
for d in ds[:3]:
 i=436
 for l in range(35):
  k=int(d[i:i+5],2);i+=5+25*k
 print(i,len(d),d[i:i+60],hex(int(d[i:i+36],2)))

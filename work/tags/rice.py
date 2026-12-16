import struct
b=open('oo10_261m04.dtg.start','rb').read();i=116;ds=[]
while i<len(b)-2000:
 h=struct.unpack_from('>4HI',b,i);d=bin(int.from_bytes(b[i+16:i+16+h[2]],'big')+(1<<(h[2]*8)))[3:];i+=16+h[2];ds.append(d)
for skip in range(1,7):
 for k in range(5):
  for bit in '01':
   good=0
   for d in ds[:60]:
    j=436
    try:
     for l in range(35):
      if d[j]=='0':j+=5+25*int(d[j:j+5],2)
      else:
       j+=skip
       for _ in range(25):j=d.index(bit,j)+1+k
     if d[j:j+20]==format(0x5019,'020b'):good+=1
    except:pass
   if good:print(skip,k,bit,good)
for sign in [-1,1]:
 err=[]
 for d,n in zip(ds,ds[1:]):
  if len(d)<8000:continue
  j=436;y=int(d[j-16:j],2)
  for _ in range(35):
   if d[j]=='0':
    k=int(d[j:j+5],2);j+=5
    for _ in range(25):
     x=int(d[j:j+k],2);j+=k;y+=x if x<2**(k-1) else x-2**k
   else:
    j+=1
    for _ in range(25):
     end=d.index('0',j);x=(end-j)*4+int(d[end+1:end+3],2);j=end+3;y+=sign*((x+1)//2 if x%2 else -x//2)
  err.append((y-int(n[20:36],2))%65536)
 print(sign,err.count(0),err[:15])

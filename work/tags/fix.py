from pathlib import Path
import hashlib
p=Path('decode.c');s=p.read_text();old=hashlib.sha256(p.read_bytes()).hexdigest()
change=' long dst=0; for(long src=28;src+270336<=n;src+=270336){memmove(buf+dst,buf+src+14,270320);dst+=270320;} n=dst;\n'
s=s.replace(' int prev=-1,',change+' int prev=-1,')
new=hashlib.sha256(s.encode()).hexdigest()
assert new=='4dcf987ba3c653aa30a92fff01379857cd50874364ce5a5680f1cbc361ad8cdf'
p.write_text(s)
l=Path('lock.sha256');l.write_text(l.read_text().replace(old,new))

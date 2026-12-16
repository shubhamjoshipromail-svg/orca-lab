#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static inline int bits(const uint8_t *p,int *pos,int n){
 int i=*pos; p+=i/8; *pos=i+n;
 return (((p[0]<<16)|(p[1]<<8)|p[2])>>(24-(i%8)-n))&((1<<n)-1);
}
static int word(const uint8_t *p){return p[0]*256+p[1];}
static int audio(const uint8_t *p,int bytes,int16_t *out,int *initial){
 int pos=0;
 if(bytes<60 || bytes>4096||bits(p,&pos,16)!=0x101 ||bits(p,&pos,4)!=9)return 1;
 int y=*initial=(int16_t)bits(p,&pos,16);
 for(int b=0;b<36;b++){
  int k=16;
  if(b && !bits(p,&pos,1)) k=bits(p,&pos,4);
  else if(b) k=0;
  if(pos+25*k>bytes*8)return 2;
  for(int j=0;j<25;j++){
   if(k){
    int x=bits(p,&pos,k);
    if(x&(1<<(k-1)))x-=1<<k;
    y=(k==16)?x:y+x;
   }else{
    int q=0;
    while(pos<bytes*8 && bits(p,&pos,1))q++;
    if(pos+2>bytes*8 || q>100)return 3;
    int x=q*4+bits(p,&pos,2);
    y+=(x&1)?(x+1)/2:-x/2;
   }
   out[25*b+j]=(int16_t)y;
  }
 }
 if(pos+20>bytes*8 || bits(p,&pos,16)!=0x501 ||bits(p,&pos,4)!=9)return 4;
 return 0;
}
int main(int argc,char **argv){
 if(argc<3)return 1;
 FILE *fp=fopen(argv[1],"rb"), *o=fopen(argv[2],"wb");if(!fp||!o)return 2;
 fseek(fp,0,SEEK_END);long n=ftell(fp); rewind(fp);uint8_t *buf=calloc(n+4,1);
 if(fread(buf,1,n,fp)!=n)return 3;
 long dst=0; for(long src=28;src+270336<=n;src+=270336){memmove(buf+dst,buf+src+14,270320);dst+=270320;} n=dst;
 int prev=-1,last=0,N=0,ok=0,err=0,ns=0;
 int16_t w[900];int32_t r[24]={0};
 for(long i=0;i+16<n;){
  uint8_t *p=buf+i;
  if(word(p)!=0xa951){i++;continue;}
  int id=word(p+2),len=word(p+4),m=word(p+6),t=word(p+8)*65536+word(p+10);
  if(len>4200||i+16+len>n){i++;continue;}
  if(id==48&&m==900){
   int base=0;N++;
   int e=audio(p+16,len,w,&base);
   if(!e){
    if(prev>=0 && t-prev>=4&&t-prev<=5){
     if(base==last)ok++;else err++;
    }
    prev=t;last=w[899];

    r[0]=t;r[1]=1;
    if(argc<4 && t%60000>=30000 && t%60000<45000){fwrite(r,4,2,o);fwrite(w,2,900,o);}
   }else prev=-1;
  }else if(id==32&&len==240&&m==10){
    ns++;
    if(argc<4){r[0]=t;r[1]=2;fwrite(r,4,2,o);fwrite(p+16,1,240,o);}
  }else if(id!=0x4030&&id!=0x4020){i++;continue;}
  i+=len+16;
 }
 fprintf(stderr,"%s %d %d %d %d\n",argv[1],N,ok,err,ns);
 fclose(o);free(buf);return 0;
}

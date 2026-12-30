/* stdin: "key reach" ; for every cycle the least imbalance |a-b|/2 between tricks -> table size gap reach */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
static int pen(int c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
static long H[80][64][3];
int main(){char k[200],r[20];while(scanf("%199s %19s",k,r)==2){char*s=strchr(k,'/');int a=s-k,b=strlen(s+1),n=a+b;
 static unsigned char q[2][1<<16];int h[2]={0,0},t[2]={a,b};memcpy(q[0],k,a);memcpy(q[1],s+1,b);int p=0,best=99;
 for(int g=0;g<400;g++){int d=abs((t[0]-h[0])-(t[1]-h[1]))/2;if(d<best)best=d;if(g&&p==0&&t[0]-h[0]==a&&!memcmp(q[0]+h[0],k,a)&&!memcmp(q[1]+h[1],s+1,b))break;
  unsigned char pl[128];int m=0,ow=0,la=-1,x=p;for(;;){int c=q[x][h[x]++];pl[m++]=c;int v=pen(c);if(v){la=x;ow=v;x^=1;}else if(la<0)x^=1;else if(--ow==0)break;}
  memcpy(q[la]+t[la],pl,m);t[la]+=m;p=la;}
 H[n][best][r[0]=='y'?0:r[0]=='n'?1:2]++;}
 for(int n=0;n<80;n++)for(int g=0;g<64;g++)if(H[n][g][0]|H[n][g][1]|H[n][g][2])printf("%d %d %ld %ld %ld\n",n,g,H[n][g][0],H[n][g][1],H[n][g][2]);}

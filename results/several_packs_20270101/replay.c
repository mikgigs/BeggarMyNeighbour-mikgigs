#include <stdio.h>
#include <string.h>
/* plain queue replay, hands up to 4000 cards */
static char a[2][4000000];int main(void){static char s[9000];scanf("%8999s",s);char*q=strchr(s,'/');int n0=q-s,n1=strlen(q+1);long b[2]={0,0},e[2]={n0,n1};memcpy(a[0],s,n0);memcpy(a[1],q+1,n1);int t=0;for(long k=1;k<100000;k++){static char p[9000];int np=0,x=t,owe=0;for(;;){if(b[x]==e[x]){printf("ends at trick %ld\n",k);return 0;}char c=a[x][b[x]++];p[np++]=c;int v=c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;if(v){owe=v;x=!x;}else if(owe){if(--owe==0){x=!x;break;}}else x=!x;}memcpy(a[x]+e[x],p,np);e[x]+=np;t=x;if(t==0&&e[0]-b[0]==n0&&!memcmp(a[0]+b[0],s,n0)&&!memcmp(a[1]+b[1],q+1,n1)){printf("returns after %ld tricks, hands %d %d\n",k,n0,n1);return 0;}}puts("open");}

/* relatives of a cycle: changes of one or two runs of blanks by up to 3. stdin: cycles; stdout: cards, least position, tricks, smallest hand (up to 78 cards) */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
static int pen(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
static int play(const char*w,int lim,char*key,int*per,int*mn){ /* returns 1 if the start returns; key = least start: smallest hand, led by either */
 char h[2][2048];int a[2]={0,0},b[2];const char*s=strchr(w,'/');b[0]=s-w;b[1]=strlen(s+1);memcpy(h[0],w,b[0]);memcpy(h[1],s+1,b[1]);int N=b[0]+b[1],p=0;char best[90]="",u[90],s0[90];int bm=99;strcpy(s0,w);
 for(int t=0;t<lim;t++){ if(b[p]>1800||b[p^1]>1800)for(int i=0;i<2;i++){memmove(h[i],h[i]+a[i],b[i]-a[i]);b[i]-=a[i];a[i]=0;}
  int c0=b[p]-a[p],c1=b[p^1]-a[p^1];memcpy(u,h[p]+a[p],c0);u[c0]='/';memcpy(u+c0+1,h[p^1]+a[p^1],c1);u[N+1]=0; if(t&&!strcmp(u,s0)){strcpy(key,best);*per=t;*mn=bm;return 1;}
  int m=c0<c1?c0:c1; if(m<bm||(m==bm&&strcmp(u,best)<0)){bm=m;strcpy(best,u);}
  char pile[90];int np=0,own=-1,d=0,x=p;for(;;){if(a[x]==b[x])return 0;char k=h[x][a[x]++];pile[np++]=k;int q=pen(k);if(q){own=x;d=q;x^=1;}else if(own>=0){if(!--d)break;}else x^=1;}
  memcpy(h[own]+b[own],pile,np);b[own]+=np;p=own;}
 return 0;}
int main(){char w[200];while(scanf("%199s",w)==1){ char c[40];int g[40],n=0,sl=0,nc=0;/* gaps g[i] before token i; tokens = courts, '/', end */
  int k=0;for(char*q=w;;q++){if(*q=='-'){k++;continue;}g[n]=k;c[n++]=*q;k=0;if(!*q)break;}
  int pos[40];for(int i=0;i<n-1;i++)if(c[i]!='/')pos[nc++]=i;
  for(int i=0;i<n;i++)for(int j=i;j<n;j++)for(int l=j;l<=j;l++)for(int x=-3;x<=3;x++)for(int y=(j==i?0:-3);y<=(j==i?0:3);y++)for(int z=(l==j?0:-3);z<=(l==j?0:3);z++){
   if((j>i&&!y)||(l>j&&!z)||(!x&&(i||j||l)))continue;int G[40];memcpy(G,g,sizeof g);G[i]+=x;G[j]+=y;G[l]+=z;if(G[i]<0||G[j]<0||G[l]<0)continue;int N=nc;for(int q=0;q<n;q++)N+=G[q];if(N>78)continue;
   char v[90];int m=0;for(int q=0;q<n;q++){for(int r=0;r<G[q];r++)v[m++]='-';v[m++]=c[q];}
   char key[90];int per,mn;if(play(v,300,key,&per,&mn))printf("%d %s %d %d\n",N,key,per,mn);}
 }}

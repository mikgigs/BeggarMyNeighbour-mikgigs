/* general cut: for each cycle "P/Q" (first field) and each hand as tape: recurrent boundaries, their crossing sequences.
 out: key  period_cards  then per tape: k pieces/lap, distinct sequences, max min-period, loops(pairs same seq in a lap), closing(sub-paths seq->shift), constant state count */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned long long u;
#define B 1000003ULL*2654435761ULL+0
#define M (1<<20)
static const u BB=0x9E3779B97F4A7C15ULL|5;
static unsigned char S[2][M]; static u mn[M];static u H[2][M],PW[M]; static int nplay[2];
static u st[2][M]; static int ln[2][M];
static int ao[2][M],bo[2][M],ts[2][M],tn[2][M];static unsigned char LG[2*M+9];static int lg;
#include "tabs.h"
static int phi[M],mark[M],per[M]; static u sq[M],sh[M];
static int val(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:c=='*'?5:0;}
static u cv[6]={0x1234567,0xabcdef123,0x777777777,0x5bd1e995aa,0x3c6ef372fe94f82bULL,0xa4093822299f31d1ULL};
static int isring(u x,u r){return x==r;}
int main(int ac,char**av){ static char line[4096];load(av[1]);if(ac>3){LO=atoi(av[2]);HI=atoi(av[3]);}PW[0]=1;int ED=ac>1;for(int i=1;i<M;i++)PW[i]=PW[i-1]*BB;
 u ringst; { /* other "-" pile "-J" */ u h=cv[0]; u p=cv[0]*BB+cv[1]; ringst=(h*31+1)*0xff51afd7ed558ccdULL ^ (p*17+2); }
 while(fgets(line,sizeof line,stdin)){ if(line[0]=='#')continue; char*k=strtok(line," \t\n"); if(!k)continue; char*sl=strchr(k,'/'); if(!sl)continue;
  int a[2]={0,0},b[2]; int l0=sl-k,l1=strlen(sl+1); int n=l0+l1;
  for(int p=0;p<2;p++){char*q=p?sl+1:k;int l=p?l1:l0;H[p][0]=0;for(int i=0;i<l;i++){S[p][i]=val(q[i]);H[p][i+1]=H[p][i]*BB+cv[S[p][i]];}b[p]=l;}
#define HH(p) (H[p][b[p]]-H[p][a[p]]*PW[b[p]-a[p]])
  u s0=HH(0),s1=HH(1); int lead=0,ok=0;lg=0; static unsigned char pile[512];
  while(1){ int t=lead,pen=0,last=-1,np=0,tst=lg; u ph=0; 
   while(1){ if(a[t]>=b[t]||a[t]>=M-2)goto bad; int o=1-t; st[t][a[t]]=((HH(o)*31+(b[o]-a[o]))*0xff51afd7ed558ccdULL)^(ph*17+np); ln[t][a[t]]=b[t]-a[t];ao[t][a[t]]=a[o];bo[t][a[t]]=b[o];ts[t][a[t]]=tst;tn[t][a[t]]=lg;
     int c=S[t][a[t]++]; pile[np++]=c;LG[lg++]=c; ph=ph*BB+cv[c]; if(np>500)goto bad;
     if(c){pen=c>4?4:c;last=t;t=o;} else if(pen){ if(--pen==0)break; } else t=o; }
   if(b[last]+np>=M-2)goto bad; for(int i=0;i<np;i++){S[last][b[last]]=pile[i];H[last][b[last]+1]=H[last][b[last]]*BB+cv[pile[i]];b[last]++;} lead=last;
   if(lead==0&&b[0]-a[0]==l0&&HH(0)==s0&&HH(1)==s1){ok=1;break;} }
  bad: if(!ok){printf("%s BAD\n",k);continue;}
  if(!ED)printf("%s %d",k,a[0]+a[1]);
  for(int p=0;p<2;p++){ int N=a[p]; for(int i=0;i<N;i++){phi[i]=(i+ln[p][i])%N;mark[i]=0;}
   /* recurrent = image after N iterations; strip by indegree */
   static int deg[M],stk[M];int sp=0; memset(deg,0,N*sizeof(int)); for(int i=0;i<N;i++)deg[phi[i]]++; for(int i=0;i<N;i++)if(!deg[i])stk[sp++]=i;
   while(sp){int i=stk[--sp];mark[i]=-1;if(--deg[phi[i]]==0)stk[sp++]=phi[i];}
   int nr=0,maxm=0,ring=0,cst=0; static int orb[M]; 
   for(int i=0;i<N;i++)if(mark[i]==0){ int m=0;for(int j=i;mark[j]==0;j=phi[j]){mark[j]=1;orb[m++]=j;}
     int d=1; for(;d<=m;d++)if(m%d==0){int g=1;for(int x=0;x<m&&g;x++)if(st[p][orb[x]]!=st[p][orb[(x+d)%m]])g=0;if(g)break;}
     {static u G[2*M];G[0]=0;for(int y=0;y<2*d;y++)G[y+1]=G[y]*BB+st[p][orb[y%d]];for(int x=0;x<m;x++){int r=x%d;u h=(G[r+d]-G[r]*PW[d])+d*0xc2b2ae3d27d4eb4fULL;sq[orb[x]]=h;per[orb[x]]=d;}u b0=~0ULL;for(int x=0;x<d;x++)if(sq[orb[x]]<b0)b0=sq[orb[x]];for(int x=0;x<m;x++)mn[orb[x]]=b0;} if(d>maxm)maxm=d; nr+=m; }
   for(int i=0;i<N;i++)if(mark[i]==1)sh[i]=sq[phi[i]];
   /* one lap from every recurrent start; k is constant */
   int f=-1;for(int i=0;i<N;i++)if(mark[i]==1){f=i;break;}
   int kk=0,loops=0,clos=0,dist=0; if(f>=0){ static int L[4096]; int end=ln[p][f]; for(int x=0;x<end;x++){int j=(f+x)%N;if(mark[j]==1&&kk<4096)L[kk++]=j;}
     for(int x=0;x<kk;x++){int nw=1;for(int y=0;y<x;y++){if(sq[L[x]]==sq[L[y]]){loops++;nw=0;}if(sq[L[x]]==sh[L[y]])clos++;}dist+=nw;if(per[L[x]]==1)cst++;if(st[p][L[x]]==ringst&&per[L[x]]==1)ring++;}}
   if(!ED)printf(" | %d %d %d %d %d %d %d",kk,dist,maxm,loops,clos,cst,ring);
   else if(kk){ for(int i=0;i<N;i++)if(mark[i]==1&&sq[i]==mn[i]){ int j=i+1;while(mark[j%N]!=1)j++; 
     swap(p,i,j,sq[i],sq[j%N]); } } }
  if(!ED)putchar('\n'); } }

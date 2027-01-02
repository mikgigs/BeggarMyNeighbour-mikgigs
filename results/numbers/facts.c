/* facts < "cycle pack cards tricks ..." (lines of the cycle bank): one round of every cycle is played. Prints records and counts.
   Build: gcc -O3 -march=native -fopenmp -o facts facts.c */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int pen(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
typedef struct{long v;char s[130];int n,t;}Rec;
enum{MAXT,MINT,MAXC,MINC,BIGT,COURTS,MINH,RUN,LEAD,NR};static const char*nm[]={"most tricks in a round","fewest tricks","most cards played in a round","fewest cards played","biggest trick (cards)","most courts in one trick","largest smallest hand, share of the pack in percent","most tricks won in a row","largest smallest hand, cards"};
static Rec R[2][NR];static long cnt[2][NR];static long T[2][10001],C[2][200],B[2][64],K[2][40],n[2];
static void rec(int f,int k,long v,const char*s,int N,int t,int max){Rec*r=&R[f][k];int better=!r->s[0]||(max?v>r->v:v<r->v)||0;if(better){cnt[f][k]=1;r->v=v;strcpy(r->s,s);r->n=N;r->t=t;}else if(v==r->v)cnt[f][k]++;}
int main(void){char ln[999],s[300],pk[99];int N0,t0;while(fgets(ln,999,stdin)){if(*ln=='#'||sscanf(ln,"%299s %98s %d",s,pk,&N0)!=3||!strchr(s,'/'))continue;
 char h[2][200],s0[200],u[200];char*sl=strchr(s,'/');int c[2]={(int)(sl-s),(int)strlen(sl+1)},N=c[0]+c[1],P=0;memcpy(h[0],s,c[0]);memcpy(h[1],sl+1,c[1]);strcpy(s0,s);int nc=0;for(char*q=s;*q;q++)nc+=pen(*q)>0;int full=!strcmp(pk,"AAAAJJJJKKKKQQQQ");
 long cards=0;int big=0,mc=0,mh=999,run=0,mr=0,lw=-1,first=-1,tr=0,ok=0;for(int t=0;t<20000;t++){if(t){memcpy(u,h[P],c[P]);u[c[P]]='/';memcpy(u+c[P]+1,h[P^1],c[P^1]);u[N+1]=0;if(!strcmp(u,s0)&&P==0){ok=1;tr=t;break;}}int m=c[0]<c[1]?c[0]:c[1];if(m<mh)mh=m;
  char pile[200];int np=0,own=-1,d=0,x=P,i[2]={0,0},k=0;for(;;){if(i[x]==c[x]){ok=-1;break;}char y=h[x][i[x]++];pile[np++]=y;if(pen(y)){k++;own=x;d=pen(y);x^=1;}else if(own>=0){if(!--d)break;}else x^=1;}if(ok<0)break;
  cards+=np;if(np>big)big=np;if(k>mc)mc=k;if(own==lw)run++;else run=1;if(run>mr)mr=run;lw=own;for(int z=0;z<2;z++){c[z]-=i[z];memmove(h[z],h[z]+i[z],c[z]);}memcpy(h[own]+c[own],pile,np);c[own]+=np;P=own;}
 if(ok!=1){fprintf(stderr,"not closed %s\n",s);continue;}
 for(int f=0;f<=full;f++){n[f]++;T[f][tr]++;if(big<64)B[f][big]++;if(mc<40)K[f][mc]++;rec(f,MAXT,tr,s,N,tr,1);rec(f,MINT,tr,s,N,tr,0);rec(f,MAXC,cards,s,N,tr,1);rec(f,MINC,cards,s,N,tr,0);rec(f,BIGT,big,s,N,tr,1);rec(f,COURTS,mc,s,N,tr,1);rec(f,MINH,mh*10000L/N,s,N,tr,1);rec(f,RUN,mr,s,N,tr,1);rec(f,LEAD,mh,s,N,tr,1);}}
 for(int f=0;f<2;f++){printf("N %d %ld\n",f,n[f]);for(int k=0;k<NR;k++)printf("R %d %d %ld %ld %d %d %s # %s\n",f,k,R[f][k].v,cnt[f][k],R[f][k].n,R[f][k].t,R[f][k].s,nm[k]);for(int i=0;i<=10000;i++)if(T[f][i])printf("T %d %d %ld\n",f,i,T[f][i]);for(int i=0;i<64;i++)if(B[f][i])printf("B %d %d %ld\n",f,i,B[f][i]);for(int i=0;i<40;i++)if(K[f][i])printf("K %d %d %ld\n",f,i,K[f][i]);}}

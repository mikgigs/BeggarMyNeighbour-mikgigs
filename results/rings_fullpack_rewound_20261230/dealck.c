/* independent replay written from the rules: linked queue per player, card by card; stdin "deal"; argv none.
   reports deals that end, unequal hands, and counts */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
typedef struct{unsigned char q[2][256];unsigned char hd[2],tl[2];int t;}G; /* ring buffers of 256 */
static int need(int c){switch(c){case'J':return 1;case'Q':return 2;case'K':return 3;case'A':return 4;}return 0;}
static int trick(G*g){unsigned char tb[128];int n=0,owe=0,last=-1,t=g->t;while(1){if(g->hd[t]==g->tl[t])return 0;int c=g->q[t][g->hd[t]++];tb[n++]=c;int v=need(c);if(v){last=t;owe=v;t=1-t;}else if(last<0)t=1-t;else if(--owe==0)break;}for(int i=0;i<n;i++)g->q[last][g->tl[last]++]=tb[i];g->t=last;return 1;}
static int same(G*a,G*b){if(a->t!=b->t)return 0;for(int p=0;p<2;p++){unsigned char x=a->hd[p],y=b->hd[p];if((unsigned char)(a->tl[p]-x)!=(unsigned char)(b->tl[p]-y))return 0;while(x!=a->tl[p])if(a->q[p][x++]!=b->q[p][y++])return 0;}return 1;}
static int inf(const char*d){G a;memset(&a,0,sizeof a);const char*s=strchr(d,'/');int x=s-d,y=strlen(s+1);if(x!=y)return -1;for(int i=0;i<x;i++){a.q[0][i]=d[i];a.q[1][i]=s[1+i];}a.tl[0]=a.tl[1]=x;G b=a;for(long k=0;k<50000000;k++){if(!trick(&a)||!trick(&b)||!trick(&b))return 0;if(same(&a,&b))return 1;}return -2;}
int main(){enum{B=1<<18};static char(*L)[80];L=malloc(B*80);long n=0,bad=0;for(;;){int m=0;while(m<B&&fgets(L[m],80,stdin)){L[m][strcspn(L[m],"\n")]=0;if(L[m][0]!='#')m++;}if(!m)break;
 #pragma omp parallel for reduction(+:bad) schedule(dynamic,256)
 for(int i=0;i<m;i++){int r=inf(L[i]);if(r!=1){bad++;fprintf(stderr,"BAD %d %s\n",r,L[i]);}}n+=m;}printf("deals %ld not infinite %ld\n",n,bad);}

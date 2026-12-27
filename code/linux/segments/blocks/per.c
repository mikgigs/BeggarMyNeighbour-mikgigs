#include <stdio.h>
#include <string.h>
static int pen(int c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
typedef struct{int c[2][256];int h[2],n[2];}G;
static int rd;
static int pop(G*g,int p){int x=g->c[p][g->h[p]];g->h[p]=(g->h[p]+1)&255;g->n[p]--;if(p==0)rd++;return x;}
static void push(G*g,int p,int x){g->c[p][(g->h[p]+g->n[p])&255]=x;g->n[p]++;}
static int isreg(G*g){return g->n[1]==2&&g->c[1][g->h[1]]=='J'&&g->c[1][(g->h[1]+1)&255]=='-';}
static int trick(G*g,int p){int pile[256],np=0,need=0,last=-1,q=p;for(;;){if(!g->n[q])return -1;int x=pop(g,q);pile[np++]=x;int v=pen(x);
 if(v){need=v;last=q;q^=1;continue;}if(need){if(--need==0){for(int i=0;i<np;i++)push(g,last,pile[i]);return last;}}else q^=1;}}
static int bmap(const char*B,int L,char*out){G g;memset(&g,0,sizeof g);for(int i=0;i<L;i++)push(&g,0,B[i]);push(&g,0,'-');g.c[1][0]='J';g.c[1][1]='-';g.n[1]=2;rd=0;
 int p=0;for(int t=0;t<100000;t++){int w=trick(&g,p);if(w<0)return -1;p=w;if(p==0&&isreg(&g)){if(rd>L)return -1;if(rd==L){int n=g.n[0];
 if(g.c[0][(g.h[0]+n-1)&255]!='-')return -1;for(int i=0;i<n-1;i++)out[i]=g.c[0][(g.h[0]+i)&255];out[n-1]=0;return n-1;}}}return -1;}
/* prints: block period T(block) */
int main(){char B[300],cur[300],nx[300],t1[300];while(scanf("%299s",B)==1){int L=strlen(B),l=L,per=0;strcpy(cur,B);
 if(bmap(B,L,t1)<0){printf("%s 0 -\n",B);continue;}
 for(int it=1;it<=400;it++){int m=bmap(cur,l,nx);if(m<0)break;strcpy(cur,nx);l=m;if(l==L&&!strcmp(cur,B)){per=it;break;}}
 printf("%s %d %s\n",B,per,t1);}}

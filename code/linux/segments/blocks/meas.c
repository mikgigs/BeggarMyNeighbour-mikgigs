/* per block: period, laps per map, max register size, max pile, max (cards read - cards written to tape) during bmap */
#include <stdio.h>
#include <string.h>
static int pen(int c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
typedef struct{int c[2][256];int h[2],n[2];}G;
static int RM,PM,rd,wr,LM;
static int pop(G*g,int p){int x=g->c[p][g->h[p]];g->h[p]=(g->h[p]+1)&255;g->n[p]--;if(p==0)rd++;return x;}
static void push(G*g,int p,int x){g->c[p][(g->h[p]+g->n[p])&255]=x;g->n[p]++;if(p==1&&g->n[1]>RM)RM=g->n[1];if(p==0)wr++;}
static int isreg(G*g){return g->n[1]==2&&g->c[1][g->h[1]]=='J'&&g->c[1][(g->h[1]+1)&255]=='-';}
static int trick(G*g,int p){int pile[256],np=0,need=0,last=-1,q=p;for(;;){if(!g->n[q])return -1;int x=pop(g,q);pile[np++]=x;if(np>PM)PM=np;
 if(rd-wr>LM)LM=rd-wr;int v=pen(x);if(v){need=v;last=q;q^=1;continue;}if(need){if(--need==0){for(int i=0;i<np;i++)push(g,last,pile[i]);return last;}}else q^=1;}}
static int bmap(const char*B,int L,char*out,int*laps){G g;memset(&g,0,sizeof g);for(int i=0;i<L;i++)push(&g,0,B[i]);push(&g,0,'-');g.c[1][0]='J';g.c[1][1]='-';g.n[1]=2;rd=0;wr=0;
 int p=0;*laps=0;for(int t=0;t<100000;t++){int w=trick(&g,p);if(w<0)return -1;p=w;if(p==0&&isreg(&g)){(*laps)++;if(rd>L)return -1;if(rd==L){int n=g.n[0];
 if(g.c[0][(g.h[0]+n-1)&255]!='-')return -1;for(int i=0;i<n-1;i++)out[i]=g.c[0][(g.h[0]+i)&255];out[n-1]=0;return n-1;}}}return -1;}
int main(){char B[300];int H[3][400]={{0}};int pmax=0,rmax=0,pl=0,lagmax=0,lapmax=0,n=0;
 while(scanf("%299s",B)==1){int L=strlen(B);char cur[300],nx[300];strcpy(cur,B);int l=L,per=0;RM=PM=LM=0;int lp;
  for(int it=1;it<=400;it++){int m=bmap(cur,l,nx,&lp);if(m<0)break;if(lp>lapmax)lapmax=lp;strcpy(cur,nx);l=m;if(l==L&&!strcmp(cur,B)){per=it;break;}}
  n++;H[0][per<400?per:399]++;H[1][RM]++;H[2][PM]++;if(per>pmax)pmax=per;if(LM>lagmax)lagmax=LM;}
 printf("blocks %d  max laps/map %d  max read-written lag %d\n",n,lapmax,lagmax);
 const char*nm[3]={"period","max register","max pile"};for(int k=0;k<3;k++){printf("%s:",nm[k]);for(int i=0;i<400;i++)if(H[k][i])printf(" %d:%d",i,H[k][i]);printf("\n");}}

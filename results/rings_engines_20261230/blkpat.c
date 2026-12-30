/* blkpat: stdin strict one-Jack blocks (one per line); follows the block over its whole period with card identities and
   prints "block period P0 P1 ..." = court word of every phase, * = court that never wins a trick in the period. */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
typedef struct{int c[2][512],h[2],n[2];}G; static char S[130]; static int won[130];
static int pen(int i){char c=S[i];return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
static int pop(G*g,int p){int x=g->c[p][g->h[p]];g->h[p]=(g->h[p]+1)&511;g->n[p]--;return x;}
static void push(G*g,int p,int x){g->c[p][(g->h[p]+g->n[p])&511]=x;g->n[p]++;}
static int trick(G*g,int p){int pile[300],np=0,need=0,last=-1,q=p;for(;;){if(!g->n[q])return -1;int x=pop(g,q);pile[np++]=x;int v=pen(x);
 if(v){need=v;last=q;q^=1;continue;} if(need){if(--need==0){for(int i=0;i<np;i++)if(pen(pile[i]))won[pile[np-1-0]]|=0;
   for(int i=np-1;i>=0;i--)if(pen(pile[i])){won[pile[i]]=1;break;} for(int i=0;i<np;i++)push(g,last,pile[i]);return last;}}else q^=1;}}
int main(){char b[200];while(scanf("%199s",b)==1){int L=strlen(b);static int ph[2000][64];memset(won,0,sizeof won);
  /* a ring of the block alone: ids 0..L-1, tail blank L, register L+1 L+2 */
  memcpy(S,b,L);S[L]='-';S[L+1]='J';S[L+2]='-';G g;memset(&g,0,sizeof g);for(int i=0;i<=L;i++)push(&g,0,i);push(&g,1,L+1);push(&g,1,L+2);
  int per=0,ok=0,p=0;char st[200];
  for(long t=0;t<200000&&per<2000;t++){ if(p==0&&g.n[1]==2&&S[g.c[1][g.h[1]]]=='J'&&S[g.c[1][(g.h[1]+1)&511]]=='-'){
      int k=0;for(int i=0;i<g.n[0];i++)st[k++]=S[g.c[0][(g.h[0]+i)&511]];st[k]=0;
      if(per&&k==L+1&&!strncmp(st,b,L)&&st[L]=='-'){ok=1;break;}
      k=0;for(int i=0;i<g.n[0];i++){int x=g.c[0][(g.h[0]+i)&511];if(pen(x)&&k<63)ph[per][k++]=x;}ph[per][k]=-1;per++;}
    p=trick(&g,p);if(p<0)break;}
  /* identities may be permuted after one period: free-ness is per position class, so run on for 60 periods */
  if(!ok){printf("%s BAD\n",b);continue;}
  /* winners by position at the start phase, closed under the permutation */
  for(int r=0;r<60*per;){int w=trick(&g,p);if(w<0)break;p=w;if(p==0&&g.n[1]==2&&S[g.c[1][g.h[1]]]=='J')r++;}
  printf("%s %d",b,per);for(int j=0;j<per&&j<40;j++){putchar(' ');for(int k=0;ph[j][k]>=0;k++){int x=ph[j][k];putchar(S[x]=='J'||won[x]?S[x]:'*');}}putchar('\n');}
}

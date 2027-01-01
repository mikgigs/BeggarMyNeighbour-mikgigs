/* leng MODE < keys. Lengthening: in one period player x reads the word w_x; the hand is the beginning of w_x w_x w_x...; hand made longer by i periods of w_x.
   MODE t: prints the cycle with (i,j)=(1,0),(0,1),(1,1); MODE f: prints only longer games whose courts are 4 of each rank */
#include <stdio.h>
#include <string.h>
typedef unsigned char u8;static int PN[256];typedef struct{u8 c[2][256];u8 h[2];int n[2];}G;
static char rd[2][60000];static int rn[2];
static inline int trick(G*g,int l){u8 p[128];int np=0,t=l,need=0;for(;;){if(!g->n[t])return -1;u8 c=g->c[t][g->h[t]++];g->n[t]--;if(rn[t]<59000)rd[t][rn[t]++]=c;p[np++]=c;int q=PN[c];if(q){need=q;t^=1;}else if(need){if(!--need){int w=t^1;u8 e=g->h[w]+g->n[w];for(int i=0;i<np;i++)g->c[w][e++]=p[i];g->n[w]+=np;return w;}}else t^=1;}}
static int same(G*g,int l,const char*s,int a,int b){if(l||g->n[0]!=a)return 0;for(int i=0;i<a;i++)if(g->c[0][(u8)(g->h[0]+i)]!=(u8)s[i])return 0;for(int i=0;i<b;i++)if(g->c[1][(u8)(g->h[1]+i)]!=(u8)s[a+1+i])return 0;return 1;}
int main(int ac,char**av){int f=av[1][0]=='f';PN['J']=1;PN['Q']=2;PN['K']=3;PN['A']=4;const char*R="JQKA";char s[300];long N=0,H=0;while(scanf("%299s",s)==1){char*q=strchr(s,'/');if(!q)continue;N++;int a=q-s,b=strlen(q+1);G g;g.h[0]=g.h[1]=0;g.n[0]=a;g.n[1]=b;memcpy(g.c[0],s,a);memcpy(g.c[1],q+1,b);rn[0]=rn[1]=0;int l=0,ok=0;for(int i=0;i<3000;i++){l=trick(&g,l);if(l<0)break;if(same(&g,l,s,a,b)){ok=1;break;}}if(!ok||rn[0]>58000||rn[1]>58000)continue;
  int c[3][4]={{0}};for(char*p=s;*p;p++)for(int r=0;r<4;r++)c[0][r]+=*p==R[r];for(int x=0;x<2;x++)for(int i=0;i<rn[x];i++)for(int r=0;r<4;r++)c[1+x][r]+=rd[x][i]==R[r];
  for(int i=0;i<=3;i++)for(int j=0;j<=3;j++){if(!i&&!j)continue;if(!f&&(i>1||j>1))continue;if(f){int k=1;for(int r=0;r<4;r++)if(c[0][r]+i*c[1][r]+j*c[2][r]!=4)k=0;if(!k)continue;}
   int la=a+i*rn[0],lb=b+j*rn[1];if(la+lb>220)continue;H++;for(int x=0;x<la;x++)putchar(rd[0][x%rn[0]]);putchar('/');for(int x=0;x<lb;x++)putchar(rd[1][x%rn[1]]);if(!f)printf(" i%d j%d N %d %d from %s",i,j,rn[0],rn[1],s);putchar('\n');}}
 fprintf(stderr,"cycles %ld longer %ld\n",N,H);}

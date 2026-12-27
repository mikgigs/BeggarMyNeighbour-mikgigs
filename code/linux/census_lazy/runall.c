/* runall RANK: for court rank RANK, per size: number of class cycles (m0 = 2, J0-free) in which some hand at some trick
   boundary has a complete blank run of length b after a RANK card (cycles counted once per b). Was: does the Jack-run rule hold in every hand at every trick boundary of a cycle (not only the canonical long hand)?
   For bank cycles of pack PACK, sizes [N1, N2], m0 = 2 and J0-free: over one period, for both hands at each trick
   boundary, every Jack followed by a complete run (ended by a court) must have run length 2 mod 3. Runs that reach the
   hand's end are open (not checked). Prints per size: cycles, cycles with a violation, histogram of complete Jack runs. */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#define CAP 256
static int pen(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
typedef struct{char c[CAP];int h,n;}Q;
static void push(Q*q,char x){q->c[(q->h+q->n++)%CAP]=x;}
static char pop(Q*q){char x=q->c[q->h];q->h=(q->h+1)%CAP;q->n--;return x;}
static void str(Q*q,char*s){for(int i=0;i<q->n;i++)s[i]=q->c[(q->h+i)%CAP];s[q->n]=0;}
static long CY[80],BAD[80],RH[80][40],OPEN[80][40];static int LR[40];static char RK;
static int chk(const char*s,int n){int L=strlen(s),bad=0;for(int i=0;i<L;i++)if(s[i]==RK){int e=i+1,b=0;while(e<L&&s[e]=='-'){e++;b++;}
  if(e<L)LR[b<39?b:39]=1;}return bad;}
int main(int argc,char**argv){const char*PACK=argv[1];int N1=atoi(argv[2]),N2=atoi(argv[3]);RK=argv[4][0];
 for(int f=5;f<argc;f++){char cmd[600];snprintf(cmd,600,"zcat %s",argv[f]);FILE*z=popen(cmd,"r");char line[512];
  while(fgets(line,512,z)){char key[300],pack[40];int n;if(sscanf(line,"%299s %39s %d",key,pack,&n)!=3)continue;
   if(strcmp(pack,PACK)||n<N1||n>N2)continue;char*sl=strchr(key,'/');*sl=0;Q h[2];h[0].h=h[0].n=h[1].h=h[1].n=0;
   for(char*c=key;*c;c++)push(&h[0],*c);for(char*c=sl+1;*c;c++)push(&h[1],*c);char a0[CAP],b0[CAP];strcpy(a0,key);strcpy(b0,sl+1);
   int p=0,ok=0,bm=999,j0=0,bad=0;memset(LR,0,sizeof LR);
   for(int t=0;t<200000;t++){char x[CAP],y[CAP];str(&h[0],x);str(&h[1],y);int m=h[0].n<h[1].n?h[0].n:h[1].n;if(m<bm)bm=m;
    if(chk(x,n)|chk(y,n))bad=1;
    char pile[CAP];int np=0,b=0,tp=1,q=p,dead=0;
    while(tp>0){if(!h[q].n){dead=1;break;}char c=pop(&h[q]);pile[np++]=c;if(c=='-'){if(b)tp--;else q^=1;}else{b=1;tp=pen(c);q^=1;}}
    if(dead)break;for(int k=0;k+1<np;k++)if(pile[k]=='J'&&pile[k+1]!='-')j0=1;
    q^=1;for(int k=0;k<np;k++)push(&h[q],pile[k]);p=q;
    if(p==0){str(&h[0],x);str(&h[1],y);if(!strcmp(x,a0)&&!strcmp(y,b0)){ok=1;break;}}}
   if(!ok||bm!=2||j0)continue;CY[n]++;for(int b=0;b<40;b++)if(LR[b])RH[n][b]++;}
  pclose(z);}
 for(int n=0;n<80;n++)if(CY[n]){printf("n=%d cycles %ld | %c run: cycles with it:",n,CY[n],RK);for(int b=0;b<40;b++)if(RH[n][b])printf(" %d:%ld",b,RH[n][b]);
  printf("\n");}return 0;}

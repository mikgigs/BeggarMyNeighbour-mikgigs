/* Gap statistics of the canonical long hand (m0 = 2, J0-free, given pack) over the bank:
   for each court rank R in the hidden part, the run of blanks right after it (b), histogram per rank, and per size the
   max interior run. Also the sequence (rank, run) pairs: which (R, b) followed by which (R', b'). */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#define CAP 256
static int pen(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
typedef struct{char c[CAP];int h,n;}Q;
static void push(Q*q,char x){q->c[(q->h+q->n++)%CAP]=x;}
static char pop(Q*q){char x=q->c[q->h];q->h=(q->h+1)%CAP;q->n--;return x;}
static void str(Q*q,char*s){for(int i=0;i<q->n;i++)s[i]=q->c[(q->h+i)%CAP];s[q->n]=0;}
static long H[80][5][40], MX[80], CY[80], PAIR[5][12][5][12];
int main(int argc,char**argv){const char*PACK=argv[1];
 for(int f=2;f<argc;f++){char cmd[600];snprintf(cmd,600,"zcat %s",argv[f]);FILE*z=popen(cmd,"r");char line[512];
  while(fgets(line,512,z)){char key[300],pack[40];int n;if(sscanf(line,"%299s %39s %d",key,pack,&n)!=3)continue;
   if(strcmp(pack,PACK)||n>=80)continue;char*sl=strchr(key,'/');*sl=0;Q h[2];h[0].h=h[0].n=h[1].h=h[1].n=0;
   for(char*c=key;*c;c++)push(&h[0],*c);for(char*c=sl+1;*c;c++)push(&h[1],*c);char a0[CAP],b0[CAP];strcpy(a0,key);strcpy(b0,sl+1);
   int p=0,ok=0,bm=999,j0=0;char best[600]="",bl[CAP];
   for(int t=0;t<200000;t++){char x[CAP],y[CAP],s[600];str(&h[p],x);str(&h[p^1],y);int m=h[0].n<h[1].n?h[0].n:h[1].n;snprintf(s,600,"%s/%s",x,y);
    if(m<bm||(m==bm&&strcmp(s,best)<0)){bm=m;strcpy(best,s);strcpy(bl,x);}
    char pile[CAP];int np=0,b=0,tp=1,q=p,dead=0;
    while(tp>0){if(!h[q].n){dead=1;break;}char c=pop(&h[q]);pile[np++]=c;if(c=='-'){if(b)tp--;else q^=1;}else{b=1;tp=pen(c);q^=1;}}
    if(dead)break;for(int k=0;k+1<np;k++)if(pile[k]=='J'&&pile[k+1]!='-')j0=1;
    q^=1;for(int k=0;k<np;k++)push(&h[q],pile[k]);p=q;
    if(p==0){str(&h[0],x);str(&h[1],y);if(!strcmp(x,a0)&&!strcmp(y,b0)){ok=1;break;}}}
   if(!ok||bm!=2||j0)continue;CY[n]++;
   int L=strlen(bl)-2; int i=0; while(i<L&&bl[i]=='-')i++;      /* skip the prefix */
   int pr=-1,pb=-1;
   while(i<L){char R=bl[i];int b=0;i++;while(i<L&&bl[i]=='-'){b++;i++;}
    int last=(i>=L); int rr=pen(R); if(!last){H[n][rr][b<39?b:39]++; if(b>MX[n])MX[n]=b;}
    if(pr>=0&&!last&&b<12&&pb<12)PAIR[pr][pb][rr][b]++; if(!last){pr=rr;pb=b;} }
  }pclose(z);}
 for(int n=0;n<80;n++)if(CY[n]){printf("n=%d cycles %ld max-run %ld |",n,CY[n],MX[n]);
  for(int r=1;r<=4;r++){printf(" %c:",".JQKA"[r]);for(int b=0;b<40;b++)if(H[n][r][b])printf(" %d:%ld",b,H[n][r][b]);printf(" |");}printf("\n");}
 printf("pairs (R b)->(R' b') never seen, among R,R' in JQKA, b,b' <= 4:\n");
 for(int r=1;r<=4;r++)for(int b=0;b<=4;b++)for(int r2=1;r2<=4;r2++)for(int b2=0;b2<=4;b2++){
  long any=0;for(int x=0;x<1;x++)any=PAIR[r][b][r2][b2];
  long rowtot=0;for(int y=1;y<=4;y++)for(int z=0;z<12;z++)rowtot+=PAIR[r][b][y][z];
  if(!any&&rowtot)printf(" %c%d->%c%d",".JQKA"[r],b,".JQKA"[r2],b2);}
 printf("\n");return 0;}

/* Bank check of "J--CC" (a Jack, two blanks, two courts in a row; C = Q/K/A/J): pack PACK, sizes N1..N2, m0 = 2,
   J0-free. Per size: cycles; cycles whose canonical long hand contains it; cycles where some hand at some trick
   boundary contains it. Also the same for "J--C" + end of hand is not counted (open). */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#define CAP 256
static int pen(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
typedef struct{char c[CAP];int h,n;}Q;
static void push(Q*q,char x){q->c[(q->h+q->n++)%CAP]=x;}
static char pop(Q*q){char x=q->c[q->h];q->h=(q->h+1)%CAP;q->n--;return x;}
static void str(Q*q,char*s){for(int i=0;i<q->n;i++)s[i]=q->c[(q->h+i)%CAP];s[q->n]=0;}
static long RB[80][5][40], LRB[5][40]; static int NN; static int has(const char*s){int L=strlen(s);for(int i=0;i+3<L;i++)if(s[i]=='J'&&s[i+1]=='-'&&s[i+2]=='-'&&s[i+3]!='-'){int e=i+4,b=0;while(e<L&&s[e]=='-'){e++;b++;}if(e<L)LRB[pen(s[i+3])][b<39?b:39]++;}return 0;}
static long CY[80],CAN[80],ALL[80];
int main(int argc,char**argv){const char*PACK=argv[1];int N1=atoi(argv[2]),N2=atoi(argv[3]);
 for(int f=4;f<argc;f++){char cmd[600];snprintf(cmd,600,"zcat %s",argv[f]);FILE*z=popen(cmd,"r");char line[512];
  while(fgets(line,512,z)){char key[300],pack[40];int n;if(sscanf(line,"%299s %39s %d",key,pack,&n)!=3)continue;
   if(strcmp(pack,PACK)||n<N1||n>N2)continue;char*sl=strchr(key,'/');*sl=0;Q h[2];h[0].h=h[0].n=h[1].h=h[1].n=0;
   for(char*c=key;*c;c++)push(&h[0],*c);for(char*c=sl+1;*c;c++)push(&h[1],*c);char a0[CAP],b0[CAP];strcpy(a0,key);strcpy(b0,sl+1);
   NN=n; memset(LRB,0,sizeof LRB); int p=0,ok=0,bm=999,j0=0,any=0;char best[600]="",bl[CAP];
   for(int t=0;t<200000;t++){char x[CAP],y[CAP],s[600];str(&h[p],x);str(&h[p^1],y);int m=h[0].n<h[1].n?h[0].n:h[1].n;snprintf(s,600,"%s/%s",x,y);
    if(m<bm||(m==bm&&strcmp(s,best)<0)){bm=m;strcpy(best,s);strcpy(bl,x);}
    if(has(x)||has(y))any=1;
    char pile[CAP];int np=0,b=0,tp=1,q=p,dead=0;
    while(tp>0){if(!h[q].n){dead=1;break;}char c=pop(&h[q]);pile[np++]=c;if(c=='-'){if(b)tp--;else q^=1;}else{b=1;tp=pen(c);q^=1;}}
    if(dead)break;for(int k=0;k+1<np;k++)if(pile[k]=='J'&&pile[k+1]!='-')j0=1;
    q^=1;for(int k=0;k<np;k++)push(&h[q],pile[k]);p=q;
    if(p==0){str(&h[0],x);str(&h[1],y);if(!strcmp(x,a0)&&!strcmp(y,b0)){ok=1;break;}}}
   if(!ok||bm!=2||j0)continue;CY[n]++; for(int r=0;r<5;r++)for(int b=0;b<40;b++)RB[n][r][b]+=LRB[r][b];if(has(bl))CAN[n]++;if(any)ALL[n]++;}
  pclose(z);}
 long T[5][40]={{0}}; for(int n=0;n<80;n++)for(int r=1;r<=4;r++)for(int b=0;b<40;b++)T[r][b]+=RB[n][r][b]; for(int r=1;r<=4;r++){printf("after J--%c, complete run:",".JQKA"[r]);for(int b=0;b<40;b++)if(T[r][b])printf(" %d:%ld",b,T[r][b]);printf("\n");}
 return 0;}

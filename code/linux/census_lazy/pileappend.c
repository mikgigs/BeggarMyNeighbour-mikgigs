/* At every pile append in one period of each bank cycle (pack PACK, sizes N1..N2, m0 = 2, J0-free):
   R = rank of the last court of the receiving hand (the hand ends with R + pen(R) blanks, a pile end), b = leading blanks
   of the new pile, F = the new pile's first court. Histogram (R, b) and (R, b, F). Also how many pile appends see an
   empty receiving hand. */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#define CAP 256
static int pen(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
typedef struct{char c[CAP];int h,n;}Q;
static void push(Q*q,char x){q->c[(q->h+q->n++)%CAP]=x;}
static char pop(Q*q){char x=q->c[q->h];q->h=(q->h+1)%CAP;q->n--;return x;}
static void str(Q*q,char*s){for(int i=0;i<q->n;i++)s[i]=q->c[(q->h+i)%CAP];s[q->n]=0;}
static long RB[5][40], RBF[5][40][5], ODD[5]; static long CY;
int main(int argc,char**argv){const char*PACK=argv[1];int N1=atoi(argv[2]),N2=atoi(argv[3]);
 for(int f=4;f<argc;f++){char cmd[600];snprintf(cmd,600,"zcat %s",argv[f]);FILE*z=popen(cmd,"r");char line[512];
  while(fgets(line,512,z)){char key[300],pack[40];int n;if(sscanf(line,"%299s %39s %d",key,pack,&n)!=3)continue;
   if(strcmp(pack,PACK)||n<N1||n>N2)continue;char*sl=strchr(key,'/');*sl=0;Q h[2];h[0].h=h[0].n=h[1].h=h[1].n=0;
   for(char*c=key;*c;c++)push(&h[0],*c);for(char*c=sl+1;*c;c++)push(&h[1],*c);char a0[CAP],b0[CAP];strcpy(a0,key);strcpy(b0,sl+1);
   static long rb[5][40],rbf[5][40][5],odd[5];memset(rb,0,sizeof rb);memset(rbf,0,sizeof rbf);memset(odd,0,sizeof odd);
   int p=0,ok=0,bm=999,j0=0;
   for(int t=0;t<200000;t++){int m=h[0].n<h[1].n?h[0].n:h[1].n;if(m<bm)bm=m;
    char pile[CAP];int np=0,b=0,tp=1,q=p,dead=0;
    while(tp>0){if(!h[q].n){dead=1;break;}char c=pop(&h[q]);pile[np++]=c;if(c=='-'){if(b)tp--;else q^=1;}else{b=1;tp=pen(c);q^=1;}}
    if(dead)break;for(int k=0;k+1<np;k++)if(pile[k]=='J'&&pile[k+1]!='-')j0=1;
    q^=1;
    {Q*w=&h[q];char s[CAP];str(w,s);int L=strlen(s);int i=L-1;while(i>=0&&s[i]=='-')i--;
     if(i>=0){int R=pen(s[i]);int tb=L-1-i; if(tb!=R)odd[R]++;
      int lb=0;while(lb<np&&pile[lb]=='-')lb++;int F=lb<np?pen(pile[lb]):0;rb[R][lb<39?lb:39]++;rbf[R][lb<39?lb:39][F]++;}}
    for(int k=0;k<np;k++)push(&h[q],pile[k]);p=q;
    if(p==0){char x[CAP],y[CAP];str(&h[0],x);str(&h[1],y);if(!strcmp(x,a0)&&!strcmp(y,b0)){ok=1;break;}}}
   if(!ok||bm!=2||j0)continue;CY++;
   for(int r=0;r<5;r++){ODD[r]+=odd[r];for(int b=0;b<40;b++){RB[r][b]+=rb[r][b];for(int F=0;F<5;F++)RBF[r][b][F]+=rbf[r][b][F];}}}
  pclose(z);}
 printf("cycles %ld\n",CY);
 for(int r=1;r<=4;r++){printf("hand ends %c (+%d blanks; other tails %ld): new pile leading blanks b:",".JQKA"[r],r,ODD[r]);
  for(int b=0;b<40;b++)if(RB[r][b])printf(" %d:%ld",b,RB[r][b]);printf("\n");
  for(int b=0;b<12;b++)if(RB[r][b]){printf("   b=%d first court:",b);for(int F=1;F<=4;F++)if(RBF[r][b][F])printf(" %c:%ld",".JQKA"[F],RBF[r][b][F]);printf("\n");}}
 return 0;}

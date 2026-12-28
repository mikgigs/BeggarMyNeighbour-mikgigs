/* deal2cycle (2026-12-28, deeper analysis of the brute_exact_20261223 deal sets, user "queue the deeper analysis"):
   for each input line "hand1/hand2" (hand1 leads, '-' blank), play trick by trick (rules as bank_truekey.c) until a
   trick-boundary position (leader hand, other hand) repeats (Brent). Prints
     deal key tricks preperiod small
   key = the cycle's bank key (minimum over its trick-boundary positions of (leader, other), as bank_truekey/check_bank),
   tricks = cycle length in tricks, preperiod = tricks before the cycle, small = smallest hand size on the cycle;
   "deal END tricks" if the game ends, "deal CAP" if no repeat within MAXT tricks.
   Usage: deal2cycle < deals > rows      Progress: every 20000 deals a line on stderr. */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#define CAP 128
#define MAXT 50000000L
static int pen(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
typedef struct{char c[2][CAP];int h[2],n[2],p;}S;   /* p = leader */
static void push(S*s,int w,char x){s->c[w][(s->h[w]+s->n[w]++)%CAP]=x;}
static char pop(S*s,int w){char x=s->c[w][s->h[w]];s->h[w]=(s->h[w]+1)%CAP;s->n[w]--;return x;}
static void str(const S*s,int w,char*o){for(int i=0;i<s->n[w];i++)o[i]=s->c[w][(s->h[w]+i)%CAP];o[s->n[w]]=0;}
static int same(const S*a,const S*b){ /* same position: same leader-hand and other-hand contents */
  int la=a->p,lb=b->p; if(a->n[la]!=b->n[lb]||a->n[la^1]!=b->n[lb^1])return 0;
  for(int k=0;k<2;k++){int wa=k?la^1:la,wb=k?lb^1:lb;for(int i=0;i<a->n[wa];i++)if(a->c[wa][(a->h[wa]+i)%CAP]!=b->c[wb][(b->h[wb]+i)%CAP])return 0;}
  return 1;}
static int step(S*s){ /* one trick; 0 if the game ends */
  char pile[CAP];int np=0,b=0,tp=1,q=s->p;
  while(tp>0){if(!s->n[q])return 0;char c=pop(s,q);pile[np++]=c;if(c=='-'){if(b)tp--;else q^=1;}else{b=1;tp=pen(c);q^=1;}}
  q^=1;for(int k=0;k<np;k++)push(s,q,pile[k]);s->p=q;
  return s->n[0]&&s->n[1];}
int main(void){char line[400];long nd=0;
 while(fgets(line,sizeof line,stdin)){char d[300];if(sscanf(line,"%299s",d)!=1)continue;char*sl=strchr(d,'/');if(!sl)continue;
  S s;memset(&s,0,sizeof s);*sl=0;for(char*c=d;*c;c++)push(&s,0,*c);for(char*c=sl+1;*c;c++)push(&s,1,*c);*sl='/';s.p=0;
  /* Brent: find cycle length lam */
  S t=s;long pw=1,lam=1,tt=0;int end=0;
  if(!step(&t)){printf("%s END 1\n",d);goto nxt;} tt=1;
  while(!same(&s,&t)){if(pw==lam){s=t;pw*=2;lam=0;}if(!step(&t)){end=1;break;}lam++;tt++;if(tt>MAXT)break;}
  if(end){printf("%s END %ld\n",d,tt);goto nxt;} if(tt>MAXT){printf("%s CAP\n",d);goto nxt;}
  { /* preperiod mu */
   S a,b;memset(&a,0,sizeof a);for(char*c=d;*c&&*c!='/';c++)push(&a,0,*c);for(char*c=strchr(d,'/')+1;*c;c++)push(&a,1,*c);a.p=0;
   b=a;for(long i=0;i<lam;i++)step(&b);long mu=0;while(!same(&a,&b)){step(&a);step(&b);mu++;}
   /* min key and smallest hand over the cycle */
   char ba[CAP],bb[CAP],x[CAP],y[CAP];int small=999;str(&a,a.p,ba);str(&a,a.p^1,bb);
   for(long i=0;i<lam;i++){str(&a,a.p,x);str(&a,a.p^1,y);int r=strcmp(x,ba);if(r<0||(r==0&&strcmp(y,bb)<0)){strcpy(ba,x);strcpy(bb,y);}
     int m=a.n[0]<a.n[1]?a.n[0]:a.n[1];if(m<small)small=m;step(&a);}
   printf("%s %s/%s %ld %ld %d\n",d,ba,bb,lam,mu,small);}
  nxt: if(++nd%20000==0)fprintf(stderr,"deals %ld\n",nd);}
 fprintf(stderr,"deals %ld done\n",nd);return 0;}

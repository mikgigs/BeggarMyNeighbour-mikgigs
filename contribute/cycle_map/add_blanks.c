/* Changes the number of leading blanks of known cycles and checks that the result is a cycle again.
   Input: the key of one cycle on each line (first column of the cycle bank). Argument: the number of blanks to add (negative: to remove).
   Every position of the cycle in which the other hand is exactly "J-" and the hand to move starts with a blank is tried, until one gives a cycle.
   Output: key of the new cycle, its tricks, the leading blanks before the change, its cards, key of the old cycle. Packs up to 220 cards. The totals go to stderr.
   Build: gcc -O3 -o add_blanks add_blanks.c
   Example, 60 tricks at 34 cards to 66 tricks at 40:
   zcat results/cycle_bank/bank_0*.txt.gz | awk '$2=="AAAAJJJJKKKKQQQQ"&&$3==34&&$4==60{print $1}' | ./add_blanks 6 > out.txt */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
typedef struct{char h[2][260];int n[2];}S;   /* mover = 0 */
static int pen(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
static int step(S*s,int*sw){char pile[400];int np=0,a[2]={0,0},x=0,own=-1,pay=0;for(;;){if(a[x]==s->n[x])return 0;char c=s->h[x][a[x]++];pile[np++]=c;if(c!='-'){own=x;pay=pen(c);x^=1;}else if(own<0)x^=1;else if(!--pay)break;if(np>390)return 0;}
 S r;int l=s->n[own]-a[own];memcpy(r.h[0],s->h[own]+a[own],l);memcpy(r.h[0]+l,pile,np);r.n[0]=l+np;int o=own^1;r.n[1]=s->n[o]-a[o];memcpy(r.h[1],s->h[o]+a[o],r.n[1]);if(!r.n[1]||!r.n[0])return 0;*s=r;*sw^=own;return 1;}
static void str(S*s,char*o){memcpy(o,s->h[0],s->n[0]);o[s->n[0]]='/';memcpy(o+s->n[0]+1,s->h[1],s->n[1]);o[s->n[0]+s->n[1]+1]=0;}
static void rd(char*k,S*s){char*q=strchr(k,'/');s->n[0]=q-k;s->n[1]=strlen(q+1);memcpy(s->h[0],k,s->n[0]);memcpy(s->h[1],q+1,s->n[1]);}
static int eq(S*a,S*b){return a->n[0]==b->n[0]&&a->n[1]==b->n[1]&&!memcmp(a->h[0],b->h[0],a->n[0])&&!memcmp(a->h[1],b->h[1],a->n[1]);}
int main(int ac,char**av){int D=atoi(av[1]);char k[400],b[400],c[400];long in=0,tried=0,hit=0;while(scanf("%399s%*[^\n]",k)==1){in++;S s,z;rd(k,&s);z=s;int sw=0,done=0,any=0;for(int t=0;t<9000&&!done;t++){ if(s.n[1]==2&&s.h[1][0]=='J'&&s.h[1][1]=='-'){int L=0;while(L<s.n[0]&&s.h[0][L]=='-')L++;if(L>=1&&L+D>=0){any=1;S u;u.n[0]=s.n[0]+D;memset(u.h[0],'-',L+D);memcpy(u.h[0]+L+D,s.h[0]+L,s.n[0]-L);u.n[1]=2;memcpy(u.h[1],s.h[1],2);S v=u;int w=0;b[0]=0;for(int q=1;q<9000;q++){if(!step(&v,&w))break;str(&v,c);if(!b[0]||strcmp(c,b)<0)strcpy(b,c);if(eq(&u,&v)&&!w){printf("%s %d %d %d %s\n",b,q,L,(int)strlen(b)-1,k);done=1;break;}}}}
  if(!step(&s,&sw)||(eq(&s,&z)&&!sw))break;} tried+=any;hit+=done;} fprintf(stderr,"D %+d: cycles %ld, with a J- position %ld, cycle after the change %ld\n",D,in,tried,hit);}

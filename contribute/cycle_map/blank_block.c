/* Checks that a cycle carries a block of extra blanks (theorem "Adding blanks" of paper 2). Input: one cycle key a line. Output: tricks in one period, meetings.
   Then 6 * (2^i - 1) blanks can be added for every i, and every meeting takes i tricks more.
   Build: gcc -O3 -o blank_block blank_block.c
   x = a block of extra blanks, never looked at. Start: leader "--x R", other hand "J-". The block may be touched only at the start of a trick in which
   the leader's hand is "--x..." and the other hand is exactly "J-"; then the tricks with the blanks are played for every size of the block at once:
   the other hand leads next with "--J-", the block lies at the bottom of the pile. Prints: cycles, closed, times the block was met. */
#include <stdio.h>
#include <string.h>
typedef struct{char h[2][80];int n[2];}S;
static int pen(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
/* one trick, hand 0 leads; 0 = the block was touched or a hand ran out */
static int trick(S*s,int pre,int*sw){char pile[100];int np=0,a[2]={0,0},x=0,own=-1,pay=0;if(pre)pile[np++]='x';for(;;){if(a[x]==s->n[x])return 0;char c=s->h[x][a[x]++];if(c=='x')return 0;pile[np++]=c;if(c!='-'){own=x;pay=pen(c);x^=1;}else if(own<0)x^=1;else if(!--pay)break;}
 S r;int l=s->n[own]-a[own],o=own^1;memcpy(r.h[0],s->h[own]+a[own],l);memcpy(r.h[0]+l,pile,np);r.n[0]=l+np;r.n[1]=s->n[o]-a[o];memcpy(r.h[1],s->h[o]+a[o],r.n[1]);if(!r.n[1]||!r.n[0])return 0;*s=r;*sw^=own;return 1;}
/* blanks around the block are the same cards: move the block to the end of its run */
static void norm(S*s){for(int i=0;i<2;i++)for(int k=0;k+1<s->n[i];k++)if(s->h[i][k]=='x'&&s->h[i][k+1]=='-'){s->h[i][k]='-';s->h[i][k+1]='x';}}
static int clean(S*s){return s->n[1]==2&&!memcmp(s->h[1],"J-",2)&&!memcmp(s->h[0],"--x",3);}
static int eq(S*a,S*b){return a->n[0]==b->n[0]&&a->n[1]==b->n[1]&&!memcmp(a->h[0],b->h[0],a->n[0])&&!memcmp(a->h[1],b->h[1],a->n[1]);}
int main(){char k[200];long in=0,ok=0,M[64]={0};while(scanf("%199s%*[^\n]",k)==1){in++;char*q=strchr(k,'/');S s;s.n[0]=q-k;s.n[1]=strlen(q+1);memcpy(s.h[0],k,s.n[0]);memcpy(s.h[1],q+1,s.n[1]);int sw=0,good=0;
  for(int t=0;t<100&&!good;t++){ if(s.n[1]==2&&!memcmp(s.h[1],"J-",2)&&!memcmp(s.h[0],"--",2)&&s.h[0][2]!='-'){ S u=s;memmove(u.h[0]+3,u.h[0]+2,u.n[0]-2);u.h[0][2]='x';u.n[0]++;S v=u;int w=0,met=0,g=0,fail=0;
      for(g=0;g<400&&!fail;g++){ norm(&v); if(g&&eq(&u,&v)&&!w)break; if(clean(&v)){met++;S r;r.n[0]=4;memcpy(r.h[0],"--J-",4);r.n[1]=v.n[0]-3;memcpy(r.h[1],v.h[0]+3,r.n[1]);v=r;w^=1;if(!trick(&v,1,&w))fail=1;g++;}else if(!trick(&v,0,&w))fail=1;}
      if(!fail&&g<400){good=1;ok++;M[met<63?met:63]++;printf("%d %d\n",g,met);} }
   if(!trick(&s,0,&sw))break;} }
 fprintf(stderr,"cycles %ld, closed for every size of the block %ld;",in,ok);for(int i=0;i<64;i++)if(M[i])fprintf(stderr," met %d times: %ld",i,M[i]);fprintf(stderr,"\n");}

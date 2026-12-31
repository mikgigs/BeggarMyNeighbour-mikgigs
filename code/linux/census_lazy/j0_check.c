// j0_check.c - the rule J0 and its weaker form on known cycles.
//   J0:   no Jack is answered at once by a court.
//   LEAD: no Jack that opens a trick is answered at once by a court.
// Input: cycle bank lines "key pack n tricks reach". Every cycle is played through one period.
// Output: "S n class reach long" per cycle (class J = smallest hand J-, M = 3 cards or more; long = smallest hand
// above 17 cards), and "J0 n smallest_hand tricks lead reach position" for a cycle that breaks J0 (lead 1 = it breaks
// LEAD too). BAD = the position does not repeat. Tricks count to the first repeat of the position with the player
// who leads written first; for 72 cycles the bank counts until the players are the same too, which is twice as long.
// Build: gcc -O3 -o j0_check j0_check.c
// Run:   zcat results/cycle_bank/bank_0?.txt.gz | awk '$2=="AAAAJJJJKKKKQQQQ" && $3%2==0 && $3<=52' | ./j0_check |
//        grep -v "^S" | cut -d" " -f1-6 | sort | uniq -c
// Result (2026-12-31): 4,940,468 cycles at 24-52 cards; 80 break J0, none breaks LEAD.
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
static int pen(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
int main(){static char l[1024];static char h[2][4096];
 while(fgets(l,1024,stdin)){ if(l[0]=='#')continue; char key[256],pack[64],tr[16],re[16];int n;
  if(sscanf(l,"%255s %63s %d %15s %15s",key,pack,&n,tr,re)!=5)continue;
  char*s=strchr(key,'/');*s=0;int p[2]={0,0},e[2];strcpy(h[0],key);strcpy(h[1],s+1);e[0]=strlen(h[0]);e[1]=strlen(h[1]);
  char a0[128],b0[128];strcpy(a0,h[0]);strcpy(b0,h[1]);int L=0,t=0,m0=99,j0=0,jl=0,ok=0;char mh[128]="";
  while(t<20000){ // trick, leader L
   char pile[128];int c=0,who=L,last=-1,due=0,paid=0;
   for(;;){ if(p[who]==e[who])goto out; char x=h[who][p[who]++];pile[c++]=x;int q=pen(x);
     if(q){ if(due&&paid==0&&pile[last]=='J'){j0=1; if(last==0)jl=1;} last=c-1;due=q;paid=0;who^=1;}
     else if(due){ if(++paid==due){who^=1;break;} }
     else who^=1; }
   int w=who; if(e[w]+c>4000){memmove(h[w],h[w]+p[w],e[w]-p[w]);e[w]-=p[w];p[w]=0;}
   memcpy(h[w]+e[w],pile,c);e[w]+=c;L=w;t++;
   for(int k=0;k<2;k++){int z=e[k]-p[k]; if(z<m0){m0=z;memcpy(mh,h[k]+p[k],z);mh[z]=0;}}
   int A=e[L]-p[L],B=e[!L]-p[!L];
   if(A==(int)strlen(a0)&&B==(int)strlen(b0)&&!memcmp(h[L]+p[L],a0,A)&&!memcmp(h[!L]+p[!L],b0,B)){ok=1;break;}
  }
  out: if(!ok){printf("BAD %s/%s\n",a0,b0);continue;}
   if(j0)printf("J0 %d %d %d %d %s %s/%s\n",n,m0,t,jl,re,a0,b0);
  printf("S %d %s %s %d\n",n,m0==2?"J":"M",re,m0>17); }
}

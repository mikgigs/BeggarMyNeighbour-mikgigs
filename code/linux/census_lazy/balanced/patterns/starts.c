/* starts < "key ..." : census start of each cycle (smallest position at the smallest hand), one per line; with an argument also the number of tricks until both players have the same hands again */
#include <stdio.h>
#include <string.h>
static int pen(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
int main(int ac,char**av){char ln[999],s[300];while(fgets(ln,999,stdin)){if(*ln=='#'||sscanf(ln,"%299s",s)!=1||!strchr(s,'/'))continue;
  static char h[2][9000];char*sl=strchr(s,'/');int c[2]={(int)(sl-s),(int)strlen(sl+1)},N=c[0]+c[1],P=0,bm=999;memcpy(h[0],s,c[0]);memcpy(h[1],sl+1,c[1]);char best[300]="",u[300],s0[300];strcpy(s0,s);int ok=0,T=0;
  for(int t=0;t<20000;t++){int m=c[0]<c[1]?c[0]:c[1];memcpy(u,h[P],c[P]);u[c[P]]='/';memcpy(u+c[P]+1,h[P^1],c[P^1]);u[N+1]=0;if(t&&!strcmp(u,s0)){ok=1;T=P?2*t:t;break;}if(m<bm||(m==bm&&strcmp(u,best)<0)){bm=m;strcpy(best,u);}
   char pile[300];int np=0,own=-1,d=0,x=P,i[2]={0,0};for(;;){if(i[x]==c[x]){ok=-1;break;}char k=h[x][i[x]++];pile[np++]=k;if(pen(k)){own=x;d=pen(k);x^=1;}else if(own>=0){if(!--d)break;}else x^=1;}if(ok<0)break;
   for(int z=0;z<2;z++){c[z]-=i[z];memmove(h[z],h[z]+i[z],c[z]);}memcpy(h[own]+c[own],pile,np);c[own]+=np;P=own;}
  if(ok==1){if(ac>1)printf("%s %d\n",best,T);else puts(best);}else fprintf(stderr,"bad %s\n",s);}}

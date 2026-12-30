/* skeleton of a cycle: courts that never win a trick become '*'; canonical = least position (leader/other) over trick starts */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
static int v(int c){return c=='J'?1:c=='Q'?2:c=='K'?3:(c=='A'||c=='*')?4:0;}
int main(int ac,char**av){long CAP=atol(av[1]);long tot=0,feas=0,out=0;static char line[4096],best[512],cur[512];static unsigned char Q[2][1<<21];
 while(fgets(line,sizeof line,stdin)){char*k=strtok(line," \t\n");if(!k||*k=='#')continue;char*s=strchr(k,'/');if(!s)continue;int l[2]={s-k,strlen(s+1)},n=l[0]+l[1];if(n>120)continue;
  char C[128];int a[2]={0,0},b[2]={0,0};char won[128]={0};int rr[128]={0};int id=0;for(int p=0;p<2;p++){char*q=p?s+1:k;for(int i=0;i<l[p];i++){C[id]=q[i];Q[p][b[p]++]=id++;}}
  char C0[128];memcpy(C0,C,n);int lead=0,ok=0,pass=0;best[0]=0;
  /* pass 0: winners over orbits until position AND won set repeat (card ids move inside the cycle): loop laps until no new winner in a full id period; bounded */
  int since=0,laps=0;char it[256];
#define STR(o,f) {int z=0;for(int i=a[lead];i<b[lead];i++)o[z++]=f?(C[Q[lead][i]]!='-'&&!won[Q[lead][i]]?'*':C[Q[lead][i]]):C[Q[lead][i]];o[z++]='/';for(int i=a[1-lead];i<b[1-lead];i++)o[z++]=f?(C[Q[1-lead][i]]!='-'&&!won[Q[1-lead][i]]?'*':C[Q[1-lead][i]]):C[Q[1-lead][i]];o[z]=0;}
  unsigned char i0[2][128];memcpy(i0[0],Q[0],l[0]);memcpy(i0[1],Q[1],l[1]);
  for(;pass<1;pass++){ long steps=0; while(1){ if(pass){STR(cur,1);if(!best[0]||strcmp(cur,best)<0)strcpy(best,cur);}
    int t=lead,pen=0,last=-1,lc=-1,np=0,bl=0;unsigned char P[256];
    while(1){if(a[t]>=b[t])goto fin;int c=Q[t][a[t]++];P[np++]=c;int r=v(C[c]);if(r){ if(lc>=0&&C[lc]=='*'&&bl>rr[lc])rr[lc]=bl; bl=0;pen=r;last=t;lc=c;t=1-t;}else if(pen){bl++;if(--pen==0)break;}else t=1-t;}
    won[lc]=1;if(C[lc]=='*')goto fin;for(int i=0;i<np;i++)Q[last][b[last]++]=P[i];lead=last;
    if(b[last]>(1<<21)-400){for(int p=0;p<2;p++){memmove(Q[p],Q[p]+a[p],b[p]-a[p]);b[p]-=a[p];a[p]=0;}}
    if(lead==0&&b[0]-a[0]==l[0]&&!memcmp(Q[0]+a[0],i0[0],l[0])&&!memcmp(Q[1]+a[1],i0[1],l[1]))break; /* ids back: full period */
    if(++steps>3000000)goto fin; } if(b[0]>(1<<20)||b[1]>(1<<20))for(int p=0;p<2;p++){memmove(Q[p],Q[p]+a[p],b[p]-a[p]);b[p]-=a[p];a[p]=0;} }
  { int left[5]={0,4,4,4,4};int st[64],ns=0;for(int i=0;i<n;i++){if(C[i]=='*')st[ns++]=i;else if(C[i]!='-')left[v(C[i])]--;} tot++;
   if(left[1]<0||left[2]<0||left[3]<0||left[4]<0||left[1]+left[2]+left[3]+left[4]!=ns)continue;
   int need=0,ok2=1;for(int m=4;m>=1;m--){int a1=0,b1=0;for(int i=0;i<ns;i++)if(rr[st[i]]+1>=m)a1++;for(int j=m;j<=4;j++)b1+=left[j];if(a1>b1)ok2=0;} for(int i=0;i<ns;i++)if(rr[st[i]]+1>4)ok2=0;
   if(!ok2)continue; feas++; /* stars with the highest need first */
   for(int x=0;x<ns;x++)for(int y=x+1;y<ns;y++)if(rr[st[y]]>rr[st[x]]){int z=st[x];st[x]=st[y];st[y]=z;}
   int ch[65]={0},d=0;long e=0;ch[0]=0; while(d>=0&&e<CAP){ if(d==ns){char o[256];int z=0;for(int i=0;i<l[0];i++)o[z++]=C[i];o[z++]='/';for(int i=l[0];i<n;i++)o[z++]=C[i];o[z]=0;puts(o);e++;d--;if(d>=0){left[ch[d]]++;C[st[d]]='*';}continue;}
     int c=ch[d]+1;if(c<rr[st[d]]+1)c=rr[st[d]]+1;while(c<=4&&!left[c])c++; if(c>4){ch[d]=0;d--;if(d>=0){left[ch[d]]++;C[st[d]]='*';}continue;} ch[d]=c;left[c]--;C[st[d]]="-JQKA"[c];d++;ch[d]=0; }
   for(int i=0;i<ns;i++)C[st[i]]='*'; out+=e; } continue; fin:fprintf(stderr,"FAIL %s\n",k);} fprintf(stderr,"skeletons %ld fillable %ld decks %ld\n",tot,feas,out);}

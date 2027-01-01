#include <stdio.h>
#include <string.h>
/* reads keys P/Q; plays each cycle; splits it at positions */
/* where the other hand is J- and the long hand leads; prints statistics of Jacks played by the long hand per lap */
typedef struct{char c[2][128];int n[2];}G; static int pen(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
/* hand 0 leads; returns winner or -1; cnt[h]=cards played, jk[h]=jacks played */
static int trick(G*g,int lead,int*cn,int*jk){char p[256];int np=0,t=lead,need=0,h[2]={0,0};cn[0]=cn[1]=jk[0]=jk[1]=0;int w=-1;
 for(;;){if(h[t]>=g->n[t])return -1;char c=g->c[t][h[t]++];p[np++]=c;cn[t]++;if(c=='J')jk[t]++;
  int q=pen(c);if(q){need=q;t^=1;continue;} if(need){if(--need==0){w=t^1;break;}}else t^=1;}
 for(int i=0;i<2;i++){memmove(g->c[i],g->c[i]+h[i],g->n[i]-h[i]);g->n[i]-=h[i];}
 memcpy(g->c[w]+g->n[w],p,np);g->n[w]+=np;return w;}
static int key(G*g,int l,char*o){memcpy(o,g->c[l],g->n[l]);o[g->n[l]]='/';memcpy(o+g->n[l]+1,g->c[l^1],g->n[l^1]);int k=g->n[0]+g->n[1]+1;o[k]=0;return k;}
int main(void){char s[256];long tot=0,jm=0,bad=0,hist[6]={0},two=0,twoj=0;
 while(scanf("%255s",s)==1){tot++;char*q=strchr(s,'/');G g;g.n[0]=q-s;g.n[1]=strlen(q+1);memcpy(g.c[0],s,g.n[0]);memcpy(g.c[1],q+1,g.n[1]);int l=0;char st[256]="",k[256];int lh=-1,jj=0,seen=0,cc=0,any=0,mx=0,t2=0,f=0,cj=0;
  for(int i=0;i<20000;i++){ /* look for first J- position, then one full period from it */
   for(int h=0;h<2;h++)if(g.n[h]==2&&g.c[h][0]=='J'&&g.c[h][1]=='-'&&l==(h^1)){key(&g,l,k);
     if(seen&&lh==l){hist[jj>5?5:jj]++;if(jj==2)t2=1;if(jj>mx)mx=jj;if(jj==1&&cc==3)cj=1;if(!strcmp(k,st)){f=1;break;}}
     if(!seen){seen=1;strcpy(st,k);lh=l;} if(lh==l){jj=cc=0;}}
   if(f)break; int cn[2],jk[2];int w=trick(&g,l,cn,jk);if(w<0){bad++;break;}if(seen){jj+=jk[lh];cc+=cn[lh];}l=w;if(!seen&&i>3000)break;}
  if(seen)jm++;if(t2){two++;if(cj)twoj++;if(two<=5)printf("%s\n",s);}}
 printf("cycles %ld, visiting J- %ld, ended %ld\nlaps by Jacks played: 0:%ld 1:%ld 2:%ld 3:%ld 4:%ld 5+:%ld\ncycles with a two-Jack lap %ld, with also a lap of 3 cards and one Jack %ld\n",tot,jm,bad,hist[0],hist[1],hist[2],hist[3],hist[4],hist[5],two,twoj);}

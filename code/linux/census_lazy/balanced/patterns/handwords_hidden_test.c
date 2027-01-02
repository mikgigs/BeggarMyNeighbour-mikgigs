/* handwords_hidden_test 1 W < starts : hide-one-family test for the words of W cards over the join between the winner's hand and the won pile (blank, J, other):
   the cycles of each family (order of Jacks and other courts) are tried on the words of all other families. MODE 0 instead of 1: blank and court only */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
typedef unsigned long long u64;typedef struct{char f[24];int n,cls,fd;}Fam;static Fam F[4000];static int nf;
static int fam(const char*k){for(int i=0;i<nf;i++)if(!strcmp(F[i].f,k))return i;strcpy(F[nf].f,k);return nf++;}
static inline int pen(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
#define HS (1u<<26)
static u64*K;static int*V;            /* key -> family+1, or -1 = two families */
static int mode,W;
static inline u64 mixh(u64 x){x^=x>>31;x*=0x9E3779B97F4A7C15ull;x^=x>>29;return x;}
static int put(u64 k,int f){u64 h=mixh(k)&(HS-1);for(;;){u64 o=K[h];if(!o){if(__sync_bool_compare_and_swap(&K[h],0,k)){V[h]=f+1;return 1;}continue;}if(o==k){int v=V[h];if(v!=f+1&&v!=-1&&v!=0)V[h]=-1;return 0;}h=(h+1)&(HS-1);}}
static int get(u64 k){u64 h=mixh(k)&(HS-1);while(K[h]){if(K[h]==k)return V[h];h=(h+1)&(HS-1);}return 0;}
static int play(const char*s0,int n,int f,int test){char h[2][128],u[130];const char*sl=memchr(s0,'/',n);int c[2]={sl-s0,n-1-(sl-s0)},P=0;memcpy(h[0],s0,c[0]);memcpy(h[1],sl+1,c[1]);
 for(int t=0;t<20000;t++){if(t&&c[P]==sl-s0){memcpy(u,h[P],c[P]);u[c[P]]='/';memcpy(u+c[P]+1,h[P^1],c[P^1]);if(!memcmp(u,s0,n))return 1;}
  char pile[130];int np=0,own=-1,d=0,x=P,i[2]={0,0};for(;;){if(i[x]==c[x])return -1;char k=h[x][i[x]++];pile[np++]=k;if(pen(k)){own=x;d=pen(k);x^=1;}else if(own>=0){if(!--d)break;}else x^=1;}
  for(int z=0;z<2;z++){c[z]-=i[z];memmove(h[z],h[z]+i[z],c[z]);}int o=c[own];memcpy(h[own]+o,pile,np);c[own]+=np;P=own;
  if(mode==2){u64 k=1;if(np>31)continue;for(int q=0;q<np;q++)k=k<<2|(pile[q]=='-'?0:pile[q]=='J'?1:2);if(test){if(get(k)!=-1)return 0;}else put(k,f);}
  else{u64 k=0,m=(mode?(1ull<<2*W):(1ull<<W))-1;int a=o-W+1;if(a<0)a=0;for(int q=a;q<c[own];q++){char ch=h[own][q];k=(mode?k<<2|(ch=='-'?0:ch=='J'?1:2):k<<1|(ch!='-'))&m;if(q-a+1>=W&&q>=o&&q<o+W-1){u64 z=k|(m+1);if(test){if(get(z)!=-1)return 0;}else put(z,f);}}}}return -1;}
int main(int a,char**v){mode=atoi(v[1]);W=atoi(v[2]);K=calloc(HS,8);V=calloc(HS,4);char*buf=malloc(1300000000);size_t B=fread(buf,1,1299999999,stdin);buf[B]=0;long n=0;char**S=malloc(13000000*8);int*fa=malloc(13000000*4);short*ln=malloc(13000000*2);
 int last=-1;for(char*p=buf;*p;){char*e=strchr(p,'\n');char k[24];int c=0,sl=0,l=e-p;for(int i=0;i<l;i++)if(p[i]=='/'){sl=i;k[c++]='/';}else if(p[i]!='-')k[c++]=p[i]=='J'?'J':'c';k[c]=0;int q=last>=0&&!strcmp(F[last].f,k)?last:fam(k);last=q;S[n]=p;fa[n]=q;ln[n]=l;int m=sl<l-1-sl?sl:l-1-sl;F[q].n++;F[q].cls|=m<=2?1:m<14?2:4;n++;p=e+1;}
 #pragma omp parallel for schedule(dynamic,4096)
 for(long i=0;i<n;i++)play(S[i],ln[i],fa[i],0);
 long w=0;for(long i=0;i<HS;i++)w+=K[i]!=0;
 #pragma omp parallel for schedule(dynamic,4096)
 for(long i=0;i<n;i++)if(play(S[i],ln[i],fa[i],1)==1){
 #pragma omp atomic
 F[fa[i]].fd++;}
 printf("mode %d W %d words %ld",mode,W,w);if(mode<2)printf(" of %.3g",mode?__builtin_powi(3,W):(double)(1ull<<W));char*cn[]={"2","3-13","14+"};for(int c=0;c<3;c++){long x=0,y=0,z=0,q=0;for(int i=0;i<nf;i++)if(F[i].cls>>c&1){x++;y+=F[i].fd>0;z+=F[i].n;q+=F[i].fd;}printf(" | %s: fam %ld/%ld %.2f%%",cn[c],y,x,100.*q/z);}puts("");}

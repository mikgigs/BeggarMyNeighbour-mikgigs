/* ophold LIST < starts : 1. cycles that use an opening of LIST; 2. hide-one-family test of openings up to 6 cards (3 kinds: blank, J, other) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
typedef struct{char f[24];int n,cls,fd[7];}Fam;static Fam F[4000];static int nf;
static int fam(const char*k){for(int i=0;i<nf;i++)if(!strcmp(F[i].f,k))return i;strcpy(F[nf].f,k);return nf++;}
static int pen(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
static unsigned char LI[7][4096];
/* set of openings of a cycle: bits by length, index base 4 */
static int play(const char*s0,int n,unsigned char S[7][4096]){char h[2][128],u[130];const char*sl=memchr(s0,'/',n);int c[2]={sl-s0,n-1-(sl-s0)},P=0;memcpy(h[0],s0,c[0]);memcpy(h[1],sl+1,c[1]);
 for(int t=0;t<20000;t++){if(t&&c[P]==sl-s0){memcpy(u,h[P],c[P]);u[c[P]]='/';memcpy(u+c[P]+1,h[P^1],c[P^1]);if(!memcmp(u,s0,n))return 1;}
  char pile[130];int np=0,own=-1,d=0,x=P,i[2]={0,0},X=0;for(;;){if(i[x]==c[x])return 0;char k=h[x][i[x]++];pile[np]=k;if(np<6){X|=(k=='-'?0:k=='J'?1:2)<<(2*np);S[np+1][X]=1;}np++;if(pen(k)){own=x;d=pen(k);x^=1;}else if(own>=0){if(!--d)break;}else x^=1;}
  for(int z=0;z<2;z++){c[z]-=i[z];memmove(h[z],h[z]+i[z],c[z]);}memcpy(h[own]+c[own],pile,np);c[own]+=np;P=own;}return 0;}
int main(int a,char**v){FILE*f=fopen(v[1],"r");char ws[32];while(fscanf(f,"%31s",ws)==1){int L=strlen(ws),x=0;if(L>6)continue;for(int i=0;i<L;i++)x|=(ws[i]==95?0:ws[i]==74?1:2)<<(2*i);LI[L][x]=1;}
 char*buf=malloc(1200000000);size_t B=fread(buf,1,1199999999,stdin);buf[B]=0;long n=0,cap=13000000;char**S=malloc(cap*8);int*fa=malloc(cap*4);short*ln=malloc(cap*2);
 int last=-1;for(char*p=buf;*p;){char*e=strchr(p,'\n');char k[24];int c=0,sl=0,l=e-p;for(int i=0;i<l;i++)if(p[i]=='/'){sl=i;k[c++]='/';}else if(p[i]!='-')k[c++]=p[i]=='J'?'J':'c';k[c]=0;int q=last>=0&&!strcmp(F[last].f,k)?last:fam(k);last=q;S[n]=p;fa[n]=q;ln[n]=l;int m=sl<l-1-sl?sl:l-1-sl;F[q].n++;F[q].cls|=m<=2?1:m<14?2:4;n++;p=e+1;}
 static unsigned char A[4000][7][4096];if(nf>4000)return 1;long hit=0,bad=0;
 #pragma omp parallel for schedule(dynamic,4096) reduction(+:hit,bad)
 for(long i=0;i<n;i++){unsigned char T[7][4096]={0};if(!play(S[i],ln[i],T))bad++;int h=0;for(int L=1;L<7;L++)for(int x=0;x<1<<2*L;x++)if(T[L][x]){if(!A[fa[i]][L][x])A[fa[i]][L][x]=1;if(LI[L][x])h=1;}if(h){hit++;if(hit<3)printf("uses a listed opening: %.*s\n",ln[i],S[i]);}}
 printf("cycles %ld, not closed %ld, families %d, cycles using a listed opening %ld\n",n,bad,nf,hit);

 static int C[7][4096];for(int i=0;i<nf;i++)for(int L=1;L<7;L++)for(int x=0;x<4096;x++)C[L][x]+=A[i][L][x];
 enum{w=12};int(*W)[2]=calloc((size_t)15*16*2<<w,8);char*mi=malloc(n);
#define WIN(CODE) {const char*p=S[i];int l=ln[i];for(int z=0;z<=l;z++){int lp=z+1<w?w-1-z:0,sl=w,ep=z==l,b=0;for(int j=lp;j<w;j++){int q=z-w+1+j;if(q>=l)continue;if(p[q]=='/')sl=j;else if(p[q]!='-')b|=1<<j;}int*t=W[((size_t)((lp*16+sl)*2+ep)<<w)+b];CODE}}
 for(long i=0;i<n;i++)WIN(if(!t[0])t[0]=fa[i]+1;else if(t[0]!=fa[i]+1)t[1]=1;)
 static int J[4000][4];
 #pragma omp parallel for schedule(dynamic,4096)
 for(long i=0;i<n;i++){int m=0;WIN(m+=!t[1];)unsigned char T[7][4096]={0};play(S[i],ln[i],T);int ok=1;for(int L=1;L<7&&ok;L++)for(int x=0;x<1<<2*L;x++)if(T[L][x]&&C[L][x]<2){ok=0;break;}
  int*j=J[fa[i]];if(m==0){
 #pragma omp atomic
 j[0]++;}if(ok&&m<=6){
 #pragma omp atomic
 j[1]++;}if(ok&&m<=10){
 #pragma omp atomic
 j[2]++;}if(ok){
 #pragma omp atomic
 j[3]++;}}
 char*nm[]={"old: 12 places, none unknown","new: 6 unknown + openings","10 unknown + openings","openings alone"};char*cn[]={"2","3-13","14+"};
 for(int r=0;r<4;r++)for(int c=0;c<3;c++){long x=0,y=0,z=0,q=0;for(int i=0;i<nf;i++)if(F[i].cls>>c&1){x++;y+=J[i][r]>0;z+=F[i].n;q+=J[i][r];}printf("%-30s smallest hand %-5s families %ld/%ld (%.0f%%) cycles %.2f%%\n",nm[r],cn[c],y,x,100.*y/x,100.*q/z);}}

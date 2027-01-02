/* handwords_test TRAIN W [LIST] < starts : collects the words of W cards (blank _, J, or c = Q, K, A) over the join between the winner's hand and the won pile from all cycles of TRAIN
   (writes them to LIST: the file for HANDWORDS of lcbal.c), then counts the cycles of stdin that use another word. TRAIN and stdin: one cycle start a line (starts.c) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
static int pen(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
static int k3(char c){return c=='-'?0:c=='J'?1:2;}
/* set of words of one cycle */
static int run(const char*s0,int n,int W,unsigned char*S,const unsigned char*ok,int*miss){char h[2][160],u[160];const char*sl=memchr(s0,'/',n);int c[2]={sl-s0,n-1-(sl-s0)},c0=c[0],P=0;memcpy(h[0],s0,c[0]);memcpy(h[1],sl+1,c[1]);
 for(int t=0;t<20000;t++){if(t&&c[P]==c0){memcpy(u,h[P],c[P]);u[c[P]]='/';memcpy(u+c[P]+1,h[P^1],c[P^1]);if(!memcmp(u,s0,n))return 1;}
  char pile[160];int np=0,own=-1,d=0,x=P,i[2]={0,0};for(;;){if(i[x]==c[x])return 0;char k=h[x][i[x]++];pile[np++]=k;if(pen(k)){own=x;d=pen(k);x^=1;}else if(own>=0){if(!--d)break;}else x^=1;}
  for(int z=0;z<2;z++){c[z]-=i[z];memmove(h[z],h[z]+i[z],c[z]);}int o=c[own];memcpy(h[own]+o,pile,np);c[own]+=np;P=own;
  int e0=o+1>W?o+1:W;for(int e=e0;e<o+W&&e<=c[own];e++){int x3=0;for(int q=e-W;q<e;q++)x3=3*x3+k3(h[own][q]);if(S)S[x3]=1;else if(!ok[x3])(*miss)++;}}return 0;}
static char*load(FILE*f,long*n,char***S){size_t cap=1<<26,B=0,r;char*b=malloc(cap);while((r=fread(b+B,1,cap-B-1,f))){B+=r;if(cap-B<1<<20)b=realloc(b,cap*=2);}b[B]=0;long k=0;for(size_t i=0;i<B;i++)k+=b[i]=='\n';*S=malloc((k+1)*sizeof**S);*n=0;for(char*p=b;*p;){(*S)[(*n)++]=p;p=strchr(p,'\n');*p++=0;}return b;}
int main(int a,char**v){int W=atoi(v[2]);long nt,ns;char**T,**S;FILE*f=fopen(v[1],"r");load(f,&nt,&T);load(stdin,&ns,&S);int M=1;for(int i=0;i<W;i++)M*=3;unsigned char*A=calloc(M,1);
 #pragma omp parallel
 {unsigned char*L=calloc(M,1);
 #pragma omp for schedule(dynamic,4096)
 for(long i=0;i<nt;i++)run(T[i],strlen(T[i]),W,L,0,0);
 #pragma omp critical
 for(int i=0;i<M;i++)A[i]|=L[i];}
 int w=0;for(int i=0;i<M;i++)w+=A[i];if(a>3){FILE*o=fopen(v[3],"w");for(int i=0;i<M;i++)if(A[i]){int d=i,p=M/3;for(int q=0;q<W;q++){fputc("_Jc"[d/p],o);d%=p;p/=3;}fputc(10,o);}fclose(o);}long bad=0;int shown=0;
 #pragma omp parallel for schedule(dynamic,4096) reduction(+:bad)
 for(long i=0;i<ns;i++){int m=0;run(S[i],strlen(S[i]),W,0,A,&m);if(m){bad++;
 #pragma omp critical
 if(shown++<3)printf("  e.g. %s\n",S[i]);}}
 printf("W %d: %d of %d words from %ld cycles; %ld of %ld new cycles use an unknown word\n",W,w,M,nt,bad,ns);}

// complete search, no assumption: every hand split and every place of the courts
#include <cstdio>
#include <cstring>
#include <cstdlib>
static int pn(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:0;}
static bool inf(const char*s,int n,int k){static thread_local char h[2][1<<15];int a[2]={0,0},b[2]={k,n-k};memcpy(h[0],s,k);memcpy(h[1],s+k,n-k);int l=0,cl=0,c0=k,c1=n-k;char s0[64],s1[64];memcpy(s0,s,k);memcpy(s1,s+k,n-k);long nx=1;
 for(long t=1;;t++){char p[64];int np=0,o=-1,d=0,q=l;for(;;){if(a[q]==b[q])return false;char c=h[q][a[q]++];p[np++]=c;int v=pn(c);if(v){o=q;d=v;q^=1;}else if(o>=0){if(!--d)break;}else q^=1;}
  if(b[o]+np>32000){int m=b[o]-a[o];memmove(h[o],h[o]+a[o],m);a[o]=0;b[o]=m;}memcpy(h[o]+b[o],p,np);b[o]+=np;l=o;
  if(l==cl&&b[0]-a[0]==c0&&!memcmp(h[0]+a[0],s0,c0)&&!memcmp(h[1]+a[1],s1,c1))return true;if(t==nx){nx*=2;c0=b[0]-a[0];c1=b[1]-a[1];memcpy(s0,h[0]+a[0],c0);memcpy(s1,h[1]+a[1],c1);cl=l;}}}
int main(int c,char**v){const char*R=v[1];for(int n=atoi(v[2]);n<=atoi(v[3]);n++){bool g=false;char s[64];for(int i=0;i<n&&!g;i++)for(int j=0;j<n&&!g;j++)for(int k=0;k<n&&!g;k++){if(i==j||j==k||i==k)continue;memset(s,'-',n);s[i]=R[0];s[j]=R[1];s[k]=R[2];for(int z=1;z<n&&!g;z++)g=inf(s,n,z);}if(!g)printf("%s none at %d\n",R,n);}}

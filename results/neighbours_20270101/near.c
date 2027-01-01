/* near MODE < keys: blank changes of each start; prints "n bankkey tricks" of every cycle reached. MODE 1: one gap by +-1,+-3; MODE 2: one gap +-1 and another +-2 ; MODE 3: every position of the cycle, one gap by +-1 */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
static int P[128];typedef struct{char h[2][4096];int a[2],b[2];}S;static __thread S s;
static int trick(int*p){int own=-1,d=0,x=*p,np=0;char pile[128];for(;;){if(s.a[x]==s.b[x])return 0;char k=s.h[x][s.a[x]++];pile[np++]=k;int q=P[(int)k];if(q){own=x;d=q;x^=1;}else if(own>=0){if(!--d)break;}else x^=1;}
 if(s.b[own]+np>4090){for(int i=0;i<2;i++){memmove(s.h[i],s.h[i]+s.a[i],s.b[i]-s.a[i]);s.b[i]-=s.a[i];s.a[i]=0;}}memcpy(s.h[own]+s.b[own],pile,np);s.b[own]+=np;*p=own;return 1;}
static int set(const char*w){const char*q=strchr(w,'/');s.a[0]=s.a[1]=0;s.b[0]=q-w;s.b[1]=strlen(q+1);memcpy(s.h[0],w,s.b[0]);memcpy(s.h[1],q+1,s.b[1]);return s.b[0]+s.b[1];}
static int cmp(const char*a,int n,const char*b,int m){int c=memcmp(a,b,n<m?n:m);return c?c:n-m;}
static void test(const char*w,int lim){int N=set(w),p=0,n0=s.b[0],n1=s.b[1],t=0;const char*q=w+n0+1;char kb[2][128];int ka=n0,kc=n1;memcpy(kb[0],w,n0);memcpy(kb[1],q,n1);
 for(;;){if(!trick(&p))return;if(++t>lim)return;int c0=s.b[p]-s.a[p],c1=s.b[p^1]-s.a[p^1];char*x=s.h[p]+s.a[p],*y=s.h[p^1]+s.a[p^1];if(c0==n0&&!memcmp(x,w,n0)&&!memcmp(y,q,n1))break;int c=cmp(x,c0,kb[0],ka);if(c<0||(!c&&cmp(y,c1,kb[1],kc)<0)){memcpy(kb[0],x,c0);ka=c0;memcpy(kb[1],y,c1);kc=c1;}}
 printf("%d %.*s/%.*s %d\n",N,ka,kb[0],kc,kb[1],t);}
static void vary(const char*w,int mode,int lim){int L=strlen(w);int st[64],n=0;for(int i=0;i<=L;i++)if(i==L||w[i]!='-')st[n++]=i;char v[200];
 static const int D1[]={-1,1,-3,3},D3[]={-1,1};
 for(int i=0;i<n;i++){int e=st[i],g=e-(i?st[i-1]+1:0);int K=mode==1?4:2;for(int z=0;z<K;z++){int d=mode==1?D1[z]:D3[z];if(g+d<0)continue;int m;if(d<0){memcpy(v,w,e+d);strcpy(v+e+d,w+e);}else{memcpy(v,w,e);memset(v+e,'-',d);strcpy(v+e+d,w+e);}
   if(mode!=2){test(v,lim);continue;}
   int L2=strlen(v),s2[64],n2=0;for(int q=0;q<=L2;q++)if(q==L2||v[q]!='-')s2[n2++]=q;char u[200];for(int j=0;j<n2;j++)if(j!=i){int f=s2[j],h=f-(j?s2[j-1]+1:0);for(int y=-2;y<=2;y+=4){if(h+y<0)continue;if(y<0){memcpy(u,v,f+y);strcpy(u+f+y,v+f);}else{memcpy(u,v,f);memset(u+f,'-',y);strcpy(u+f+y,v+f);}test(u,lim);}}}}}
int main(int a,char**v){P['J']=1;P['Q']=2;P['K']=3;P['A']=4;int mode=atoi(v[1]),lim=300;char ln[400],w[300];while(fgets(ln,400,stdin)){if(sscanf(ln,"%299s",w)!=1)continue;if(mode==0){int L=strlen(w);char v[300];for(int i=0;i<L;i++)if(w[i]!='-'&&w[i]!='/')for(int j=i+1;j<L;j++)if(w[j]!='-'&&w[j]!='/'&&w[j]!=w[i]){strcpy(v,w);v[i]=w[j];v[j]=w[i];test(v,lim);}continue;}if(mode<3){vary(w,mode,lim);continue;}
  static char all[9000][160];int c=0;set(w);int p=0;for(;c<9000;){int c0=s.b[p]-s.a[p],c1=s.b[p^1]-s.a[p^1];sprintf(all[c],"%.*s/%.*s",c0,s.h[p]+s.a[p],c1,s.h[p^1]+s.a[p^1]);if(c&&!strcmp(all[c],w))break;c++;if(!trick(&p))break;}for(int i=0;i<c;i++)vary(all[i],3,lim);}}

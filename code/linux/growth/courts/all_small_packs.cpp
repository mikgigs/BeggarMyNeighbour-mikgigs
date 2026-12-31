// all COURTS N : every deal with the given court multiset (any order) and N cards, every split; prints each cycle once: n peak period_tricks key
#include <bits/stdc++.h>
using namespace std;typedef unsigned char u8;
static int v(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
struct G{u8 q[2][4096];int h[2],n[2];};
static inline bool trick(G&g,int&lead){static u8 pl[256];int np=0,pen=0,last=-1,t=lead;for(;;){if(!g.n[t])return false;u8 c=g.q[t][g.h[t]&4095];g.h[t]++;g.n[t]--;pl[np++]=c;if(c){pen=c;last=t;t^=1;}else if(pen){if(!--pen){for(int i=0;i<np;i++)g.q[last][(g.h[last]+g.n[last]++)&4095]=pl[i];lead=last;return true;}}else t^=1;}}
static string str(G&g,int l){string s;for(int k=0;k<2;k++){int p=l^k;for(int i=0;i<g.n[p];i++)s+="-JQKA"[g.q[p][(g.h[p]+i)&4095]];if(!k)s+='/';}return s;}
int main(int c,char**a){string W=a[1];sort(W.begin(),W.end());for(int N=atoi(a[2]);N<=atoi(a[3]);N++){int k=W.size();unordered_set<string>keys;map<int,int>H;vector<int>p(k);
 string w=W;do{for(int i=0;i<k;i++)p[i]=i;for(;;){u8 d[256]={0};for(int i=0;i<k;i++)d[p[i]]=v(w[i]);
  for(int s=1;s<N;s++){G g;memcpy(g.q[0],d,s);memcpy(g.q[1],d+s,N-s);g.h[0]=g.h[1]=0;g.n[0]=s;g.n[1]=N-s;int l=0;bool fin=false;for(int i=0;i<12*N&&!fin;i++)fin=!trick(g,l);if(fin)continue;
   G t=g;int tl=l;string s0=str(g,l),best=s0,x;int pk=0,per=0;bool ok=true;for(;;){pk=max(pk,min(g.n[0],g.n[1]));if(!trick(g,l)){ok=false;break;}per++;x=str(g,l);if(x==s0)break;if(x<best)best=x;if(per>5000){s0=x;per=0;best=x;pk=0;}}
   if(ok&&keys.insert(best).second){H[pk]++;if(c>4)printf("%d %d %d %s\n",N,pk,per,best.c_str());}}
  int i=k-1;while(i>=0&&p[i]==N-k+i)i--;if(i<0)break;p[i]++;for(int j=i+1;j<k;j++)p[j]=p[j-1]+1;}
 }while(next_permutation(w.begin(),w.end()));
 if(H.size()){printf("## %s n %d cycles %zu peaks",W.c_str(),N,keys.size());for(auto&h:H)printf(" %d:%d",h.first,h.second);puts("");fflush(stdout);}}}

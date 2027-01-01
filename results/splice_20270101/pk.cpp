// pk THREADS < "STATE TAPE" : plays on from the middle of the trick; distinct cycle keys with tricks and smallest hand
#include <bits/stdc++.h>
#include <thread>
#include <mutex>
#include <atomic>
using namespace std;typedef unsigned char u8;struct G{u8 c[2][256];u8 h[2];int n[2];};static int PN[256];
static int trick(G&g,int t,u8*p,int np,int need){for(;;){if(!g.n[t])return -1;u8 c=g.c[t][g.h[t]++];g.n[t]--;p[np++]=c;int q=PN[c];if(q){need=q;t^=1;}else if(need){if(!--need){int w=t^1;u8 e=g.h[w]+g.n[w];for(int i=0;i<np;i++)g.c[w][e++]=p[i];g.n[w]+=np;return w;}}else t^=1;}}
static string str(const G&g,int l){string s;s.reserve(90);for(int k=0;k<2;k++){int a=l^k;for(int i=0;i<g.n[a];i++)s+=(char)g.c[a][(u8)(g.h[a]+i)];if(!k)s+='/';}return s;}
int main(int c,char**a){int T=atoi(a[1]);PN['J']=1;PN['Q']=2;PN['K']=3;PN['A']=4;vector<string>L;static char x[400],y[400];vector<unordered_set<string>>O(T);mutex mx;atomic<long>n{0},bad{0};vector<thread>th;
 for(int q=0;q<T;q++)th.emplace_back([&,q]{char s[400],t[400];u8 p[256];for(;;){vector<pair<string,string>>B;{lock_guard<mutex>g(mx);while(B.size()<20000&&scanf("%399s %399s",s,t)==2)B.push_back({s,t});}if(B.empty())break;for(auto&b:B){n++;size_t z=b.first.find(':');G g;g.h[0]=g.h[1]=0;g.n[0]=b.second.size();g.n[1]=z;memcpy(g.c[0],b.second.data(),g.n[0]);memcpy(g.c[1],b.first.data(),z);int np=b.first.size()-z-1,need=0;for(int i=0;i<np;i++){p[i]=b.first[z+1+i];if(PN[p[i]])need=PN[p[i]];else if(need)need--;}
   int l=trick(g,0,p,np,need);for(int i=0;i<1500&&l>=0;i++)l=trick(g,l,p,0,0);if(l<0){bad++;continue;}string A=str(g,l),m=A,C;int k=0,mn=99;do{l=trick(g,l,p,0,0);k++;mn=min(mn,min(g.n[0],g.n[1]));C=str(g,l);if(C<m)m=C;}while(C!=A&&k<30000);if(C==A)O[q].insert(m+" "+to_string(k)+" "+to_string(mn));}}});
 for(auto&t:th)t.join();unordered_set<string>all;for(auto&o:O){all.insert(o.begin(),o.end());}for(auto&s:all){size_t i=s.find(' ');int k[4]={0};for(size_t j=0;j<i;j++)k[0]+=s[j]=='J',k[1]+=s[j]=='Q',k[2]+=s[j]=='K',k[3]+=s[j]=='A';if(k[0]==4&&k[1]==4&&k[2]==4&&k[3]==4)puts(s.c_str());}fprintf(stderr,"positions %ld ending %ld cycles %zu\n",n.load(),bad.load(),all.size());}

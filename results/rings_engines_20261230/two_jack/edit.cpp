// edit: one- and two-card edits of infinite games, no assumption on their form.
// usage: edit KEYS OUT MODE [MAXN] ; MODE 1 = all single edits, 2 = single edit + one blank added/removed/moved. THREADS env.
// Every phase of each cycle (all trick starts) is edited: move any card anywhere, swap two cards, add / remove a blank.
// OUT: one position per new cycle found (not among the inputs), cycle identity = hash of its smallest-hash state.
#include <cstdio>
#include <cstring>
#include <cstdlib>
#include <string>
#include <vector>
#include <unordered_set>
#include <mutex>
#include <atomic>
#include <omp.h>
#include <cstdint>
using namespace std; typedef uint64_t u64;
struct G{unsigned char q[2][256];unsigned char h[2],t[2];int p;};
static inline int v(int c){return c;} // cards stored as penalties 0..4
static inline bool trick(G&g){unsigned char pl[256];int n=0,owe=0,last=-1,t=g.p;for(;;){if(g.h[t]==g.t[t])return false;int c=g.q[t][g.h[t]++];pl[n++]=c;if(c){last=t;owe=c;t^=1;}else if(last<0)t^=1;else if(--owe==0)break;}
 for(int i=0;i<n;i++)g.q[last][g.t[last]++]=pl[i];g.p=last;return true;}
static inline bool same(const G&a,const G&b){if(a.p!=b.p)return false;for(int k=0;k<2;k++){unsigned char l=a.t[k]-a.h[k];if(l!=(unsigned char)(b.t[k]-b.h[k]))return false;}
 for(int k=0;k<2;k++){unsigned char x=a.h[k],y=b.h[k];while(x!=a.t[k])if(a.q[k][x++]!=b.q[k][y++])return false;}return true;}
static u64 hs(const G&g){u64 h=1469598103934665603ull;for(int k=0;k<2;k++){int p=g.p^k;for(unsigned char x=g.h[p];x!=g.t[p];x++)h=(h^(g.q[p][x]+1))*1099511628211ull;h=(h^9)*1099511628211ull;}h^=h>>29;h*=0xbf58476d1ce4e5b9ull;return h^(h>>32);}
static void mk(G&g,const vector<unsigned char>&d,int s){g.h[0]=g.h[1]=0;g.p=0;for(int i=0;i<s;i++)g.q[0][i]=d[i];for(size_t i=s;i<d.size();i++)g.q[1][i-s]=d[i];g.t[0]=s;g.t[1]=d.size()-s;}
// infinite? Brent; returns cycle id or 0
static u64 inf(const vector<unsigned char>&d,int s){G a;mk(a,d,s);G b=a;long pw=1,l=0;for(long k=0;k<2000000;k++){if(!trick(a))return 0;l++;if(same(a,b)){u64 m=~0ull;for(long i=0;i<l;i++){u64 h=hs(a);if(h<m)m=h;trick(a);}return m;}if(l==pw){b=a;pw*=2;l=0;}}return 0;}
static string str(const vector<unsigned char>&d,int s){string r;for(size_t i=0;i<d.size();i++){if((int)i==s)r+='/';r+="-JQKA"[d[i]];}if((int)d.size()==s)r+='/';return r;}
int main(int c,char**a){int mode=atoi(a[3]);int MAXN=c>4?atoi(a[4]):100;omp_set_num_threads(getenv("THREADS")?atoi(getenv("THREADS")):5);vector<string>K;{FILE*f=fopen(a[1],"r");char L[400];while(fscanf(f,"%399s%*[^\n]",L)==1)K.push_back(L);}
 unordered_set<u64>S;mutex M;atomic<long>tst{0},nin{0};FILE*o=fopen(a[2],"w");
 auto load=[&](const string&k,vector<unsigned char>&d,int&s){d.clear();s=0;for(char x:k){if(x=='/'){s=d.size();continue;}d.push_back(x=='-'?0:x=='J'?1:x=='Q'?2:x=='K'?3:4);}};
 for(auto&k:K){vector<unsigned char>d;int s;load(k,d,s);u64 h=inf(d,s);if(h)S.insert(h);}
 // work items: key x phase
 struct It{vector<unsigned char>d;int s;};vector<It>W;for(auto&k:K){vector<unsigned char>d;int s;load(k,d,s);if(!inf(d,s))continue;G g;mk(g,d,s);G b=g;do{It it;it.s=0;for(int q=0;q<2;q++){int p=g.p^q;for(unsigned char x=g.h[p];x!=g.t[p];x++)it.d.push_back(g.q[p][x]);if(!q)it.s=it.d.size();}W.push_back(it);trick(g);}while(!same(g,b));}
 fprintf(stderr,"cycles %zu positions %zu\n",K.size(),W.size());atomic<long>dn{0};
 #pragma omp parallel for schedule(dynamic,1)
 for(size_t w=0;w<W.size();w++){unordered_set<u64>loc;auto test=[&](const vector<unsigned char>&d,int s){if(s<1||s>=(int)d.size()||(int)d.size()>MAXN)return;tst++;u64 h=inf(d,s);if(!h)return;nin++;if(!loc.insert(h).second)return;lock_guard<mutex>l(M);if(S.insert(h).second){fprintf(o,"%s\n",str(d,s).c_str());fflush(o);}};
  auto blanks=[&](const vector<unsigned char>&d,int s,bool mv){int n=d.size();vector<unsigned char>e;
    for(int i=0;i<=n;i++){if(i<n&&d[i]==0)continue; // insert a blank before a court or at an end: distinct results only
      e=d;e.insert(e.begin()+i,0);test(e,i<s?s+1:s);if(i==s)test(e,s+1);} 
    if(s>0&&d[s-1]==0){} // blank run at the end of hand one grows from its left side
    for(int i=0;i<n;i++){if(d[i])continue;if(i+1<n&&d[i+1]==0&&i+1!=s)continue;e=d;e.erase(e.begin()+i);int t=i<s?s-1:s;test(e,t);if(mv){int m=e.size();for(int j=0;j<=m;j++){if(j<m&&e[j]==0&&j!=t)continue;auto f=e;f.insert(f.begin()+j,0);test(f,j<t?t+1:t);if(j==t)test(f,t+1);}}}};
  auto&d=W[w].d;int s=W[w].s,n=d.size();vector<unsigned char>e;auto hit=[&](const vector<unsigned char>&x,int t){if(mode==1)test(x,t);else{test(x,t);blanks(x,t,false);}};
  blanks(d,s,true);
  for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)if(d[i]!=d[j]){e=d;swap(e[i],e[j]);hit(e,s);}
  for(int i=0;i<n;i++)if(d[i]){auto r=d;r.erase(r.begin()+i);int t=i<s?s-1:s;for(int j=0;j<n;j++){e=r;e.insert(e.begin()+j,d[i]);hit(e,j<t?t+1:t);if(j==t)hit(e,t+1);}}
  long q=++dn;if(q%2000==0)fprintf(stderr,"%ld/%zu tests %ld infinite %ld cycles %zu\n",q,W.size(),(long)tst,(long)nin,S.size());}
 fprintf(stderr,"done tests %ld infinite %ld distinct cycles %zu\n",(long)tst,(long)nin,S.size());}

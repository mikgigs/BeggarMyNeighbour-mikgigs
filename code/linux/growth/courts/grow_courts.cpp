// grow_courts SEED BEAM TRIES NLO NHI MAXOFF THREADS < cycles : adds one court at a time (with 0-2 random moves of cards) until 16 courts;
// keeps cycles whose largest smaller hand is within MAXOFF of half the pack. Output: cycle, largest smaller hand
#include <bits/stdc++.h>
#include <thread>
#include <mutex>
using namespace std;typedef unsigned char u8;
struct G{u8 q[2][256];u8 h[2];int n[2];};
static inline bool trick(G&g,int&lead){u8 pl[256];int np=0,pen=0,last=-1,t=lead;for(;;){if(!g.n[t])return false;u8 c=g.q[t][g.h[t]++];g.n[t]--;pl[np++]=c;if(c){pen=c;last=t;t^=1;}else if(pen){if(!--pen){u8 e=g.h[last]+g.n[last];for(int i=0;i<np;i++)g.q[last][(u8)(e+i)]=pl[i];g.n[last]+=np;lead=last;return true;}}else t^=1;}}
static string str(const G&g,int l){string s;s.reserve(g.n[0]+g.n[1]+1);for(int k=0;k<2;k++){int p=l^k;for(int i=0;i<g.n[p];i++)s+="-JQKA"[g.q[p][(u8)(g.h[p]+i)]];if(!k)s+='/';}return s;}
static bool par(const string&s,G&g){size_t x=s.find('/');memset(&g,0,sizeof g);for(size_t i=0;i<s.size();i++)if(i!=x){int p=i>x;g.q[p][g.n[p]++]=string("-JQKA").find(s[i]);}return true;}
static bool eq(const G&a,const G&b){for(int p=0;p<2;p++){if(a.n[p]!=b.n[p])return false;for(int i=0;i<a.n[p];i++)if(a.q[p][(u8)(a.h[p]+i)]!=b.q[p][(u8)(b.h[p]+i)])return false;}return true;}
// cycle from position; key, peak
static bool cyc(const string&s,string&key,int&pk){G g,t;par(s,g);if(!g.n[0]||!g.n[1])return false;int l=0,tl=0;long pw=1,lam=0;t=g;for(;;){if(!trick(g,l))return false;if(++lam,l==tl&&eq(g,t))break;if(lam==pw){t=g;tl=l;pw*=2;lam=0;if(pw>65536)return false;}}
 key=str(g,l);pk=0;for(long i=0;i<lam;i++){pk=max(pk,min(g.n[0],g.n[1]));trick(g,l);if(g.n[l]+0){string x=str(g,l);if(x<key)key=x;}}return true;}
struct E{string k;int pk;};
int main(int c,char**a){unsigned seed=atoi(a[1]);size_t B=atol(a[2]);int R=atoi(a[3]),LO=atoi(a[4]),HI=atoi(a[5]);double OFF=atof(a[6]);int T=atoi(a[7]);vector<E>cur;vector<vector<E>>sd(17);{vector<string>in;string s;while(cin>>s)in.push_back(s);vector<thread>th;mutex m;for(int q=0;q<T;q++)th.emplace_back([&,q]{for(size_t i=q;i<in.size();i+=T){string k;int pk;if(!cyc(in[i],k,pk))continue;int n=k.size()-1,cc=0;for(char x:k)cc+=x!='-'&&x!='/';if(n/2.0-pk>OFF||cc>16)continue;lock_guard<mutex>g(m);sd[cc].push_back({k,pk});}});for(auto&t:th)t.join();}
 mt19937 r0(seed);for(int k=0;k<17;k++){shuffle(sd[k].begin(),sd[k].end(),r0);fprintf(stderr,"%d:%zu ",k,sd[k].size());}fprintf(stderr,"seeds\n");int C0=1;while(sd[C0].empty())C0++;cur=sd[C0];if(cur.size()>B)cur.resize(B);
 for(int k=C0+1;k<=16;k++){unordered_map<string,int>nx;mutex m;atomic<size_t>id{0};atomic<long>tr{0},fi{0};vector<thread>th;
  for(int q=0;q<T;q++)th.emplace_back([&,q]{mt19937 r(seed*1000+k*50+q);unordered_map<string,int>loc;for(;;){size_t i=id++;if(i>=cur.size())break;vector<string>ph;{G g;par(cur[i].k,g);int l=0;string s0=str(g,l);for(int j=0;j<60;j++){ph.push_back(str(g,l));if(!trick(g,l))break;if(str(g,l)==s0)break;}}
   for(int z=0;z<R;z++){string x=ph[r()%ph.size()];int cn[5]={0},n0;for(char y:x)if(y!='/')cn[string("-JQKA").find(y)]++;n0=x.size()-1;int n=x.size()-1;vector<int>f;for(int j=1;j<5;j++)if(cn[j]<4)f.push_back(j);if(f.empty())break;char cc="-JQKA"[f[r()%f.size()]];
     for(int e=r()%3;e>0;e--){int w=r()%3;size_t p=r()%x.size();if(w==0){size_t q=r()%x.size();if(x[p]!='/'&&x[q]!='/')swap(x[p],x[q]);}else if(w==1){if(x[p]=='-'){x.erase(p,1);x.insert(x.begin()+r()%(x.size()+1),'-');}}else if(p+1<x.size())swap(x[p],x[p+1]);}
     int mv=r()%4;if(n>=HI)mv=mv==1?0:mv;
     auto blank=[&]{for(;;){size_t p=r()%x.size();if(x[p]=='-')return p;}};
     if(mv==1)x.insert(x.begin()+r()%(x.size()+1),cc);else x[blank()]=cc;
     if(mv==2&&n>LO){x.erase(blank(),1);if(r()%2&&n-1>LO)x.erase(blank(),1);}
     if(mv==3&&n<HI){x.insert(x.begin()+r()%(x.size()+1),'-');}
     tr++;string key;int pk;if(!cyc(x,key,pk))continue;fi++;int nn=key.size()-1;if(nn<LO||nn>HI||nn/2.0-pk>OFF)continue;loc[key]=pk;}}
   lock_guard<mutex>g(m);for(auto&e:loc)nx.insert(e);});
  for(auto&t:th)t.join();
  vector<E>v;for(auto&e:nx)v.push_back({e.first,e.second});mt19937 r(seed+k);shuffle(v.begin(),v.end(),r);
  map<int,int>H,O;for(auto&e:v){H[e.k.size()-1]++;}fprintf(stderr,"courts %d tries %ld infinite %ld kept distinct %zu |",k,(long)tr,(long)fi,v.size());for(auto&h:H)fprintf(stderr," %d:%d",h.first,h.second);fprintf(stderr,"\n");
  if(k==16){for(auto&e:v)printf("%s %d\n",e.k.c_str(),e.pk);break;}
  // even share for each size
  map<int,vector<E>>by;for(auto&e:v)by[e.k.size()-1].push_back(e);cur.clear();size_t each=B/max<size_t>(1,by.size());for(auto&b:by)for(size_t i=0;i<b.second.size()&&i<each;i++)cur.push_back(b.second[i]);for(size_t i=0;i<sd[k].size()&&i<B;i++)cur.push_back(sd[k][i]);if(cur.empty())break;}
}

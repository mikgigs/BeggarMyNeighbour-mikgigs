// splice HI THREADS MAXOUT < keys : graph of all cuts (vertex = periodic sequence of states over the laps, with phase) and pieces (edges);
// walks from S to shift(S) whose cards with the state make a full pack of at most HI cards -> positions "STATE TAPE"
#include <bits/stdc++.h>
#include <thread>
#include <mutex>
#include <atomic>
using namespace std;typedef unsigned long long u64;typedef array<signed char,5> V;static const char*R="JQKA-";
static int pen(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
static u64 hs(const string&s,u64 h=1469598103934665603ULL){for(unsigned char c:s){h^=c;h*=1099511628211ULL;h^=h>>29;}return h;}
static u64 mixh(u64 a,u64 b){a^=b+0x9e3779b97f4a7c15ULL+(a<<7)+(a>>3);a*=0xbf58476d1ce4e5b9ULL;return a^(a>>31);}
struct Ed{u64 a,b;string w;bool operator<(const Ed&o)const{return tie(a,b,w)<tie(o.a,o.b,o.w);}bool operator==(const Ed&o)const{return a==o.a&&b==o.b&&w==o.w;}};
struct Vx{u64 sh;string st;};
int main(int c,char**av){int HI=atoi(av[1]),T=atoi(av[2]);long MX=atol(av[3]);vector<string>K;{static char b[400];while(scanf("%399s",b)==1)if(strchr(b,'/'))K.push_back(b);}
 vector<vector<Ed>>E(T);vector<unordered_map<u64,Vx>>VV(T);vector<thread>th;atomic<size_t>nx{0};vector<size_t>lim(T,3000000);
 for(int q=0;q<T;q++)th.emplace_back([&,q]{for(size_t z;(z=nx++)<K.size();){const string&s=K[z];size_t p0=s.find('/');string h[2]={s.substr(0,p0),s.substr(p0+1)};size_t b[2]={0,0};int l=0;string x[2];vector<string>st[2];vector<int>hl[2];string a=h[0],d=h[1];bool ok=false;
   for(int k=0;k<300;k++){string p;int t=l,need=0;bool e=false;for(;;){if(b[t]==h[t].size()){e=true;break;}st[t].push_back(h[t^1].substr(b[t^1])+":"+p);hl[t].push_back(h[t].size()-b[t]);char y=h[t][b[t]++];x[t]+=y;p+=y;int w=pen(y);if(w){need=w;t^=1;}else if(need){if(!--need){t^=1;h[t]+=p;l=t;break;}}else t^=1;}
    if(e)break;if(l==0&&h[0].compare(b[0],string::npos,a)==0&&h[1].compare(b[1],string::npos,d)==0){ok=true;break;}}
   if(!ok)continue;
   for(int t=0;t<2;t++){int n=x[t].size();vector<int>vis(n,-1);vector<char>on(n,0);vector<u64>S(n);vector<int>im(n);for(int r=0;r<n;r++)im[r]=(r+hl[t][r])%n;
     for(int r=0;r<n;r++){int y=r;while(vis[y]<0){vis[y]=r;y=im[y];}if(vis[y]==r){vector<int>o;int w=y;do{o.push_back(w);w=im[w];}while(w!=y);int L=o.size();vector<u64>H(L);for(int i=0;i<L;i++)H[i]=hs(st[t][o[i]]);
        int P=L;for(int e=1;e<L;e++)if(L%e==0){bool g=true;for(int i=0;i<L&&g;i++)g=H[i]==H[(i+e)%L];if(g){P=e;break;}}
        for(int i=0;i<L;i++){u64 g=77;for(int e=0;e<P;e++)g=mixh(g,H[(i+e)%L]);S[o[i]]=g;on[o[i]]=1;}}}
     vector<int>v;for(int r=0;r<n;r++)if(on[r])v.push_back(r);for(size_t i=0;i<v.size();i++){int r=v[i],e=i+1<v.size()?v[i+1]:v[0]+n;string w;for(int y=r;y<e;y++)w+=x[t][y%n];E[q].push_back({S[r],S[e%n],w});VV[q].emplace(S[r],Vx{S[im[r]],st[t][r]});}}
   if(E[q].size()>lim[q]){sort(E[q].begin(),E[q].end());E[q].erase(unique(E[q].begin(),E[q].end()),E[q].end());lim[q]=max<size_t>(3000000,2*E[q].size());}}});
 for(auto&t:th)t.join();vector<Ed>A;for(auto&e:E){A.insert(A.end(),make_move_iterator(e.begin()),make_move_iterator(e.end()));vector<Ed>().swap(e);}sort(A.begin(),A.end());A.erase(unique(A.begin(),A.end()),A.end());unordered_map<u64,Vx>VX;for(auto&m:VV){VX.insert(m.begin(),m.end());m.clear();}
 unordered_map<u64,pair<int,int>>out;for(size_t i=0;i<A.size();){size_t j=i;while(j<A.size()&&A[j].a==A[i].a)j++;out[A[i].a]={(int)i,(int)j};i=j;}
 long br=0;for(auto&o:out)br+=o.second.second-o.second.first>1;fprintf(stderr,"cycles %zu cuts %zu pieces %zu cuts with a choice %ld\n",K.size(),out.size(),A.size(),br);
 vector<V>ct(A.size());auto cnt=[&](const string&s){V v{};for(char ch:s)for(int i=0;i<5;i++)v[i]+=ch==R[i];return v;};for(size_t i=0;i<A.size();i++)ct[i]=cnt(A[i].w);
 vector<u64>vs;for(auto&o:out)vs.push_back(o.first);sort(vs.begin(),vs.end());nx=0;th.clear();mutex mx;atomic<long>tot{0},cut{0};
 for(int q=0;q<T;q++)th.emplace_back([&]{string buf;for(size_t z;(z=nx++)<vs.size();){u64 v0=vs[z];const Vx&X=VX[v0];V s=cnt(X.st);int nd[5];bool ok=true;for(int i=0;i<4;i++){nd[i]=4-s[i];if(nd[i]<0)ok=false;}nd[4]=HI-16-s[4];if(!ok||nd[4]<0)continue;long m=0,steps=0;string t;bool sw=false;
    function<void(u64,bool)>go=[&](u64 v,bool s1){if(m>=MX||++steps>200000000/1000)return;if(v==X.sh&&!t.empty()&&!nd[0]&&!nd[1]&&!nd[2]&&!nd[3]&&s1){buf+=X.st+" "+t+"\n";m++;}
      auto it=out.find(v);if(it==out.end())return;int a=it->second.first,b=it->second.second;for(int i=a;i<b;i++){bool g=true;for(int r=0;r<5;r++)if(ct[i][r]>nd[r])g=false;if(!g)continue;for(int r=0;r<5;r++)nd[r]-=ct[i][r];t+=A[i].w;go(A[i].b,s1||b-a>1);t.resize(t.size()-A[i].w.size());for(int r=0;r<5;r++)nd[r]+=ct[i][r];}};
    go(v0,sw);tot+=m;if(m>=MX||steps>200000)cut++;if(buf.size()>1<<20){lock_guard<mutex>g(mx);fputs(buf.c_str(),stdout);buf.clear();}}
    lock_guard<mutex>g(mx);fputs(buf.c_str(),stdout);});
 for(auto&t:th)t.join();fprintf(stderr,"positions %ld, starts cut off %ld\n",tot.load(),cut.load());}

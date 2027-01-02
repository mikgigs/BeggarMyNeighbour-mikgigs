// sweep SEEDS KNOWN THREADS MAXPOS MODES [LIMIT] : changes every seed cycle at its positions (A exchange two courts, B move one blank to another gap, C one gap by +-1,2,3, L other leader), follows every game,
// and prints each infinite cycle reached that is not in KNOWN: "key cards tricks seedtricks mode"
#include <cstdio>
#include <cstring>
#include <cstdlib>
#include <cstdint>
#include <string>
#include <vector>
#include <thread>
#include <atomic>
#include <mutex>
#include <algorithm>
#include <unordered_set>
#include <map>
using namespace std;typedef string S;
static int P[256];static vector<uint64_t> K;static mutex mu;static unordered_set<uint64_t> fresh;static int LIM=3000,MAXPOS=24;static S MODES="ABCL";
static uint64_t hs(const S&s){uint64_t h=1469598103934665603ull;for(char c:s){h^=(unsigned char)c;h*=1099511628211ull;}h^=h>>29;h*=0xbf58476d1ce4e5b9ull;return h^(h>>32);}
struct G{char h[2][8192];int a[2],b[2],l;
 void set(const char*x,int n,const char*y,int m,int lead){memcpy(h[0],x,n);memcpy(h[1],y,m);a[0]=a[1]=0;b[0]=n;b[1]=m;l=lead;}
 bool trick(){int own=-1,d=0,x=l,np=0;char p[160];for(;;){if(a[x]==b[x])return false;char k=h[x][a[x]++];p[np++]=k;int q=P[(unsigned char)k];if(q){own=x;d=q;x^=1;}else if(own>=0){if(!--d)break;}else x^=1;}
  if(b[own]+np>8190){int n=b[own]-a[own];memmove(h[own],h[own]+a[own],n);a[own]=0;b[own]=n;}memcpy(h[own]+b[own],p,np);b[own]+=np;l=own;return true;}
 int n(int i)const{return b[i]-a[i];}
 S str()const{return S(h[l]+a[l],n(l))+"/"+S(h[l^1]+a[l^1],n(l^1));}};
struct St{long tests=0,inf=0,open=0,nw=0;};
static thread_local G g;static thread_local char ck[2][160];
static void test(const S&x,const S&y,int lead,int seedT,char mode,St&st,vector<S>&out){if(x.empty()||y.empty())return;st.tests++;g.set(x.data(),x.size(),y.data(),y.size(),lead);int c0=-1,c1=0,cl=0,next=1,lam=0;bool cyc=false;
 for(int t=0;t<LIM;t++){if(t==next||!t){c0=g.n(0);c1=g.n(1);cl=g.l;memcpy(ck[0],g.h[0]+g.a[0],c0);memcpy(ck[1],g.h[1]+g.a[1],c1);lam=0;if(t)next*=2;}
  if(!g.trick())return;lam++;if(g.l==cl&&g.n(0)==c0&&!memcmp(g.h[0]+g.a[0],ck[0],c0)&&!memcmp(g.h[1]+g.a[1],ck[1],c1)){cyc=true;break;}}
 if(!cyc){st.open++;return;}st.inf++;S k=g.str();int T=0;S f=k;do{g.trick();S q=g.str();T++;size_t i=q.find('/'),j=k.find('/');int c=q.compare(0,i,k,0,j);if(c<0||(!c&&q.compare(i+1,S::npos,k,j+1,S::npos)<0))k=q;if(q==f)break;}while(1);
 uint64_t h=hs(k);if(binary_search(K.begin(),K.end(),h))return;{lock_guard<mutex>_(mu);if(!fresh.insert(h).second)return;}st.nw++;char b[300];snprintf(b,300,"%s %d %d %d %c",k.c_str(),(int)k.size()-1,T,seedT,mode);out.push_back(b);}
static void seed(const S&s,St&st,vector<S>&out){size_t i=s.find('/');static thread_local G r;r.set(s.data(),i,s.data()+i+1,s.size()-i-1,0);vector<S>pos;S z=r.str();do{pos.push_back(z);if(!r.trick())return;z=r.str();}while(z!=s&&pos.size()<20000);int T=pos.size(),step=max(1,(T+MAXPOS-1)/MAXPOS);
 int off=hs(s)%step;for(int p=off;p<T;p+=step){const S&w=pos[p];size_t c=w.find('/');S h[2]={w.substr(0,c),w.substr(c+1)};
  for(char m:MODES){if(m=='L')test(h[0],h[1],1,T,m,st,out);
   if(m=='A'){for(size_t a=0;a<w.size();a++)if(P[(unsigned char)w[a]])for(size_t b=a+1;b<w.size();b++)if(P[(unsigned char)w[b]]&&w[a]!=w[b]){S v=w;swap(v[a],v[b]);test(v.substr(0,c),v.substr(c+1),0,T,m,st,out);}}
   if(m=='E'){ // DBL random double changes at this position: each step exchanges two courts of different rank or moves one blank to another place (size and pack are kept)
    static thread_local uint64_t z=0x9E3779B97F4A7C15ull;z^=hs(w);auto rnd=[&](int n){z^=z<<13;z^=z>>7;z^=z<<17;return (int)((z>>20)%n);};static const int DBL=getenv("DBL")?atoi(getenv("DBL")):400;int L=w.size();
    for(int u=0;u<DBL;u++){S v=w;for(int q=0;q<2;q++){if(rnd(2)){int a,b;do{a=rnd(L);}while(!P[(unsigned char)v[a]]);do{b=rnd(L);}while(!P[(unsigned char)v[b]]||v[a]==v[b]);swap(v[a],v[b]);}
      else{int a;do{a=rnd(L);}while(v[a]!='-');v.erase(a,1);v.insert(rnd(L),1,'-');}}
     size_t c2=v.find('/');test(v.substr(0,c2),v.substr(c2+1),0,T,m,st,out);}}
   if(m=='B'||m=='C'){vector<int>e,len;int q=0;for(size_t a=0;a<=w.size();a++){if(a==w.size()||w[a]!='-'){e.push_back(a);len.push_back(q);q=0;}else q++;}
    auto go=[&](int a,int da,int b,int db){S v;for(size_t u=0;u<e.size();u++){int n=len[u]+((int)u==a?da:0)+((int)u==b?db:0);if(n<0)return;v.append(n,'-');if(e[u]<(int)w.size())v+=w[e[u]];}if(v.size()>79)return;size_t c2=v.find('/');test(v.substr(0,c2),v.substr(c2+1),0,T,m,st,out);};
    if(m=='C'){for(size_t u=0;u<e.size();u++)for(int d=-3;d<=3;d++)if(d)go(u,d,-1,0);}
    else for(size_t u=0;u<e.size();u++)if(len[u])for(size_t v=0;v<e.size();v++)if(u!=v)go(u,-1,v,1);}}}}
int main(int c,char**v){P['J']=1;P['Q']=2;P['K']=3;P['A']=4;int th=atoi(v[3]);MAXPOS=atoi(v[4]);MODES=v[5];if(c>6)LIM=atoi(v[6]);char l[400],w[300];vector<S>Z;FILE*f=fopen(v[2],"r");while(fgets(l,400,f))if(sscanf(l,"%299s",w)==1)K.push_back(hs(w));fclose(f);sort(K.begin(),K.end());
 f=fopen(v[1],"r");while(fgets(l,400,f))if(sscanf(l,"%299s",w)==1)Z.push_back(w);fclose(f);atomic<size_t>ix(0);St tot;vector<thread>t;for(int i=0;i<th;i++)t.emplace_back([&]{St s;vector<S>o;size_t k;while((k=ix++)<Z.size()){seed(Z[k],s,o);if(!o.empty()){lock_guard<mutex>_(mu);for(auto&x:o)puts(x.c_str());o.clear();fflush(stdout);}if(k%2000==1999)fprintf(stderr,"%zu of %zu\n",k+1,Z.size());}lock_guard<mutex>_(mu);tot.tests+=s.tests;tot.inf+=s.inf;tot.open+=s.open;tot.nw+=s.nw;});
 for(auto&x:t)x.join();fprintf(stderr,"seeds %zu tests %ld infinite %ld open %ld new %ld\n",Z.size(),tot.tests,tot.inf,tot.open,tot.nw);}

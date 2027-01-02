// for each target size: known cycle + one run of e blanks at a random place of a random position of the cycle, or two runs; stop at the first that is on a cycle
#include <bits/stdc++.h>
#include <atomic>
using namespace std; typedef pair<string,string> Q;
int P(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
struct G{char h[2][1<<15];int a[2],b[2],l;void set(const string&x,const string&y){memcpy(h[0],x.data(),x.size());memcpy(h[1],y.data(),y.size());a[0]=a[1]=0;b[0]=x.size();b[1]=y.size();l=0;}
 bool trick(){char pile[400];int n=0,p=l,owe=0;for(;;){if(a[p]==b[p])return false;char x=h[p][a[p]++];pile[n++]=x;if(P(x)){owe=P(x);p^=1;}else if(owe){if(--owe==0){l=p^1;break;}}else p^=1;}
  if(b[l]+n>(1<<15)){memmove(h[l],h[l]+a[l],b[l]-a[l]);b[l]-=a[l];a[l]=0;}memcpy(h[l]+b[l],pile,n);b[l]+=n;return true;}
 bool same(const string&x,const string&y){return l==0&&b[0]-a[0]==(int)x.size()&&!memcmp(h[0]+a[0],x.data(),x.size())&&!memcmp(h[1]+a[1],y.data(),y.size());}
 string key(int w){return string(h[w]+a[w],b[w]-a[w]);}};
int main(int c,char**v){int id=atoi(v[1]);mt19937_64 r(id);map<int,vector<Q>>S;string k;int n;ifstream f("seeds.txt");while(f>>k>>n){size_t z=k.find('/');S[n].push_back({k.substr(0,z),k.substr(z+1)});}
 for(const char*d:{"c8/filled.txt","c30/filled.txt"}){ifstream g(d);while(g>>n>>k){size_t z=k.find('/');S[n].push_back({k.substr(0,z),k.substr(z+1)});}}
 static G g;auto T0=chrono::steady_clock::now();int nt=c-2;vector<double>used(nt);
 for(int i=2;i<c;i++){int t=atoi(v[i]);long tries=0;auto t1=chrono::steady_clock::now();bool ok=false;
  while(!ok){double s=chrono::duration<double>(chrono::steady_clock::now()-T0).count();if(s>50.0*(i-1)/nt)break;
   int e;const int E[]={6,12,18,24,30,36,42,48,54,60,90};if(r()%3)e=E[r()%11];else e=1+r()%40;int m=t-e;if(!S.count(m)||S[m].empty())continue;
   Q z=S[m][r()%S[m].size()];g.set(z.first,z.second);int st=r()%40;bool al=true;for(int j=0;j<st&&al;j++)al=g.trick();if(!al)continue;string x=g.key(g.l),y=g.key(g.l^1);
   for(int rep=0;rep<12&&!ok;rep++){string X=x,Y=y;int e1=r()%4?e:(int)(r()%(e+1));auto ins=[&](int q){if(!q)return;if(r()%3==0){X.insert(0,string(q,'-'));return;}string&w=r()%5?X:Y;w.insert(r()%(w.size()+1),string(q,'-'));};ins(e1);ins(e-e1);
    g.set(X,Y);tries++;string bx=X,by=Y;int pw=1,la=0,tot=0;bool lp=false;while(tot++<900){if(!g.trick())break;if(g.same(bx,by)){lp=true;break;}if(++la==pw){bx=g.key(g.l);by=g.key(g.l^1);int l=g.l;G*q=&g;(void)q;if(l){swap(g.h[0],g.h[1]);swap(g.a[0],g.a[1]);swap(g.b[0],g.b[1]);g.l=0;}pw*=2;la=0;}}
    if(lp){printf("%d %s/%s\n",t,bx.c_str(),by.c_str());fflush(stdout);ok=true;}}}
  if(!ok)fprintf(stderr,"%d none in %ld tries\n",t,tries);}}

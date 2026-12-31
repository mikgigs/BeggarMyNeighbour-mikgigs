// g HAND PILE CAP < "N|K piece" lines: all products (first piece N) with 16 courts, <=4 per rank, <=CAP cards; writes positions at a trick end
#include <bits/stdc++.h>
using namespace std;typedef array<int,5> V;
struct P{string w;V v;int b,c;bool nw;};vector<P> ps;string H,Q;int CAP;long out=0,cnt=0;bool countonly;
static int v(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:(c=='A'||c=='*')?4:0;}
int mb[17];
bool conv(const string&w){ if(getenv("DIRECT")){printf("%s-/J-\n",w.c_str());return true;} deque<char>a(w.begin(),w.end()),b(H.begin(),H.end());string pl=Q;int pen=0,last=-1,turn=0;
 for(char x:pl){int y=v(x);if(y){pen=y;last=1;}else if(pen)pen--;}
 for(int k=0;k<4000;k++){auto&h=turn?b:a;if(h.empty())return false;char c=h.front();h.pop_front();pl+=c;int y=v(c);if(y){pen=y;last=turn;turn^=1;}
  else if(pen){if(!--pen){auto&z=last?b:a;for(char x:pl)z.push_back(x);auto&L=last?b:a;auto&O=last?a:b;string s(L.begin(),L.end());s+='/';s.append(O.begin(),O.end());puts(s.c_str());return true;}}
  else turn^=1;}return false;}
void go(string&w,V&u,int c,int cards){ if(c==16){cnt++;if(!countonly)out+=conv(w);return;}
 for(auto&p:ps){if(c+p.c>16||cards+p.b+p.c+mb[16-c-p.c]>CAP)continue;bool ok=1;for(int i=0;i<4;i++)if(u[i]+p.v[i]>4)ok=0;if(!ok)continue;
  size_t L=w.size();w+=p.w;for(int i=0;i<5;i++)u[i]+=p.v[i];go(w,u,c+p.c,cards+p.b+p.c);w.resize(L);for(int i=0;i<5;i++)u[i]-=p.v[i];}}
V vec(const string&s){V r{};for(char c:s){size_t i=string("JQKA*").find(c);if(i<5)r[i]++;}return r;}
int main(int n,char**a){H=a[1];Q=a[2];CAP=atoi(a[3]);countonly=n>4;string t,w;while(cin>>t>>w){P p{w,vec(w),0,0,t=="N"};for(int x:p.v)p.c+=x;p.b=w.size()-p.c;if(p.c)ps.push_back(p);}
 mb[0]=0;for(int i=1;i<17;i++){mb[i]=999;for(auto&p:ps)if(p.c<=i)mb[i]=min(mb[i],mb[i-p.c]+p.b+p.c);}
 V z=vec(H+Q);int c0=0;for(int x:z)c0+=x;for(auto&p:ps)if(p.nw){V u=z;bool ok=1;for(int i=0;i<5;i++)u[i]+=p.v[i];for(int i=0;i<4;i++)if(u[i]>4)ok=0;int cards=H.size()+Q.size()+p.b+p.c;if(!ok||c0+p.c>16||cards+mb[16-c0-p.c]>CAP)continue;string w=p.w;go(w,u,c0+p.c,cards);}
 fprintf(stderr,"%s:%s cap %d products %ld written %ld\n",a[1],a[2],CAP,cnt,out);}

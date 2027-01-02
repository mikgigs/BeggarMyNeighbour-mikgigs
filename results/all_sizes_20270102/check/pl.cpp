// plays by the rules; Brent's cycle test; also checks courts and size
#include <bits/stdc++.h>
using namespace std; struct P{deque<char>h[2];int w;bool operator==(const P&o)const{return w==o.w&&h[0]==o.h[0]&&h[1]==o.h[1];}};
int pay(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
bool trick(P&p){vector<char>t;int who=p.w,debt=0;bool on=false;for(;;){if(p.h[who].empty())return false;char c=p.h[who].front();p.h[who].pop_front();t.push_back(c);if(pay(c)){debt=pay(c);on=true;who^=1;}else if(on){if(!--debt){int x=who^1;for(char d:t)p.h[x].push_back(d);p.w=x;return true;}}else who^=1;}}
int main(){int n;string s;long ok=0,bad=0;set<int>z;while(cin>>n>>s){size_t k=s.find('/');P a;a.w=0;a.h[0]=deque<char>(s.begin(),s.begin()+k);a.h[1]=deque<char>(s.begin()+k+1,s.end());bool good=(int)s.size()-1==n;for(char c:string("JQKA"))good&=count(s.begin(),s.end(),c)==4;P b=a;bool r=false;for(int i=0;i<2000000&&good;i++){if(!trick(b))break;if(b==a){r=true;break;}}if(r)ok++,z.insert(n);else{bad++;printf("bad %d\n",n);}}
printf("return to the start: %ld, not: %ld, sizes %d..%d, different %zu\n",ok,bad,*z.begin(),*z.rbegin(),z.size());}

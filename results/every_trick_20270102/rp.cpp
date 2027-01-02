// second replay program: rp < "key cards tricks ..." ; checks 4 of each court, size, and that the cycle returns first after the given tricks. Queue version, written apart from sweep.cpp
#include <iostream>
#include <deque>
#include <string>
#include <sstream>
using namespace std;
int main(){ios::sync_with_stdio(false);string l;long ok=0,bad=0;while(getline(cin,l)){istringstream z(l);string k;int n,T;z>>k>>n>>T;size_t s=k.find('/');deque<char>h[2];for(char c:k.substr(0,s))h[0].push_back(c);for(char c:k.substr(s+1))h[1].push_back(c);auto h0=h[0],h1=h[1];int c[128]={0};for(char x:k)c[(int)x]++;
 bool good=c['J']==4&&c['Q']==4&&c['K']==4&&c['A']==4&&c['-']==n-16;int lead=0,t=0;while(good){int p=lead;deque<char>pile;bool end=false;
  for(;;){if(h[p].empty()){end=true;break;}char x=h[p].front();h[p].pop_front();pile.push_back(x);if(x=='-'){p=1-p;continue;}
   int w=p;for(;;){int need=x=='A'?4:x=='K'?3:x=='Q'?2:1;p=1-w;bool court=false;while(need--){if(h[p].empty()){end=true;break;}x=h[p].front();h[p].pop_front();pile.push_back(x);if(x!='-'){court=true;break;}}if(end||!court)break;w=p;}
   if(!end){for(char y:pile)h[w].push_back(y);lead=w;}break;}
  if(end){good=false;break;}t++;if(lead==0&&h[0]==h0&&h[1]==h1)break;if(t>T)good=false;}
 if(good&&t==T)ok++;else{bad++;if(bad<5)cerr<<l<<"\n";}}cout<<"ok "<<ok<<" bad "<<bad<<"\n";}

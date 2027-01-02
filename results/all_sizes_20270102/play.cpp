// plays every position card by card: pack 4J 4Q 4K 4A + blanks? infinite (position returns)?
#include <bits/stdc++.h>
using namespace std;
int P(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
int main(){string n,k;long ok=0,bad=0,mx=0;while(cin>>n>>k){size_t z=k.find('/');deque<char>h[2]={deque<char>(k.begin(),k.begin()+z),deque<char>(k.begin()+z+1,k.end())};
 map<char,int>c;for(char x:k)c[x]++;bool g=c['J']==4&&c['Q']==4&&c['K']==4&&c['A']==4&&(long)k.size()-1==stol(n);
 auto a=h[0],b=h[1];int l=0;long T=0;bool ret=false;while(g&&T<100000){int p=l,owe=0;vector<char>pile;for(;;){if(h[p].empty()){g=false;break;}char x=h[p].front();h[p].pop_front();pile.push_back(x);if(P(x)){owe=P(x);p^=1;}else if(owe){if(--owe==0){l=p^1;break;}}else p^=1;}
  if(!g)break;h[l].insert(h[l].end(),pile.begin(),pile.end());T++;if(l==0&&h[0]==a&&h[1]==b){ret=true;break;}}
 if(g&&ret)ok++,mx=max(mx,T);else{bad++;if(bad<5)cout<<"BAD "<<n<<" "<<k.substr(0,200)<<"\n";}}
 cout<<"infinite "<<ok<<" wrong "<<bad<<" longest cycle "<<mx<<" tricks\n";}

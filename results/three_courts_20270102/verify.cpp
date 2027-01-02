// independent check by plain play, card by card: n0 + t*D cards, t = 0, 1, 2, 7, up to 400,000 cards
#include <bits/stdc++.h>
using namespace std; static int pen(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
int main(){string l;long ok=0,bad=0,plays=0,full=0;while(getline(cin,l)){stringstream ss(l);long n,D,T;string k;ss>>n>>D>>T>>k;vector<long>v;long x;while(ss>>x)v.push_back(x);bool g=true;int c=0;
 for(long t:{0L,1L,2L,7L}){if(n+t*D>400000)continue;c++;string s;size_t j=0;for(char ch:k+"|"){if(ch=='-'){s+=ch;continue;}s+=string(t*v[j++],'-');s+=ch;}s.pop_back();size_t z=s.find('/');deque<char>A(s.begin(),s.begin()+z),B(s.begin()+z+1,s.end()),A0=A,B0=B;deque<char>*h[2]={&A,&B};if((long)(A.size()+B.size())!=n+t*D||j!=v.size()){g=false;break;}int lead=0;
  for(long q=0;q<T&&g;q++){int p=lead,o=0;deque<char>pile;for(;;){if(h[p]->empty()){g=false;break;}char ch=h[p]->front();h[p]->pop_front();pile.push_back(ch);int w=pen(ch);if(w){o=w;p^=1;}else if(o){if(!--o){lead=p^1;h[lead]->insert(h[lead]->end(),pile.begin(),pile.end());break;}}else p^=1;}}
  plays++;if(!g||*h[lead]!=A0||*h[lead^1]!=B0){g=false;break;}}
 (g&&c?ok:bad)++;full+=c==4;if(!g)cerr<<"BAD "<<l<<"\n";}
 printf("series right %ld, wrong or not checked %ld, games played %ld, all four sizes played for %ld\n",ok,bad,plays,full);}

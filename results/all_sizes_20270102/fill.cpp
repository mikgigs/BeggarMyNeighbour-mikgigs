// full-pack cycles of larger sizes: blanks in front of the leading hand, at every position of a cycle; each result played until it returns
#include <bits/stdc++.h>
using namespace std; typedef pair<string,string> Q; // leader first
int P(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
bool trick(Q&z){string*h[2]={&z.first,&z.second};size_t i[2]={0,0};int p=0,owe=0,w;string pile;for(;;){if(i[p]>=h[p]->size())return false;char x=(*h[p])[i[p]++];pile+=x;if(P(x)){owe=P(x);p^=1;}else if(owe){if(--owe==0){w=p^1;break;}}else p^=1;}
 Q y(h[w]->substr(i[w])+pile,h[w^1]->substr(i[w^1]));z=y;return true;}
bool cyc(const Q&a,vector<Q>*path,int lim){Q z=a;for(int t=0;t<lim;t++){if(path)path->push_back(z);if(!trick(z))return false;if(z==a)return true;}return false;}
int main(int c,char**v){int HI=170;map<int,vector<Q>>S;string k;int n;ifstream f("seeds.txt");while(f>>k>>n){size_t z=k.find('/');S[n].push_back({k.substr(0,z),k.substr(z+1)});}
 map<int,int>from;for(auto&x:S)from[x.first]=0;const size_t CAP=atoi(v[1]);
 for(int m=16;m<=HI;m++){if(!S.count(m))continue;auto L=S[m];size_t step=max<size_t>(1,L.size()/CAP);set<Q>seen;
  for(size_t i=0;i<L.size();i+=step){vector<Q>p;Q a=L[i];if(!cyc(a,&p,700)){ a=Q(L[i].second,L[i].first);p.clear();if(!cyc(a,&p,700))continue;}
   for(auto&z:p)for(int e:{6,18,42,90}){int q=m+e;if(q>HI||S[q].size()>=3*CAP)continue;Q y(string(e,'-')+z.first,z.second);if(cyc(y,nullptr,1500)){S[q].push_back(y);if(!from.count(q))from[q]=m;}}}}
 ofstream o("filled.txt");vector<int>miss;for(int m=16;m<=HI;m++){if(S[m].empty())miss.push_back(m);else o<<m<<" "<<S[m][0].first<<"/"<<S[m][0].second<<"\n";}
 cout<<"none: ";for(int x:miss)cout<<x<<" ";cout<<"\nsizes filled by adding blanks: ";for(auto&x:from)if(x.second)cout<<x.first<<"("<<x.second<<") ";cout<<"\n";}

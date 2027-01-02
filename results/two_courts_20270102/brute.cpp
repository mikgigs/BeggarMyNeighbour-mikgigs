// every position of a pack with courts X,Y and n-2 blanks, no assumption: number of positions on cycles
#include <bits/stdc++.h>
using namespace std; typedef pair<string,string> Q; static int pen(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
static bool trick(Q&s){const string h[2]={s.first,s.second};size_t i[2]={0,0};string pile;int t=0,o=0;for(;;){if(i[t]>=h[t].size())return false;char c=h[t][i[t]++];pile+=c;int v=pen(c);if(v){o=v;t^=1;}else if(o){if(!--o){int w=t^1;s={h[w].substr(i[w])+pile,h[t].substr(i[t])};return true;}}else t^=1;}}
int main(int c,char**v){string X=v[1];for(int n=2;n<=atoi(v[2]);n++){set<Q> on;for(int i=0;i<n;i++)for(int j=0;j<n;j++)if(i!=j)for(int k=0;k<=n;k++){string s(n,'-');s[i]=X[0];s[j]=X[1];Q a={s.substr(0,k),s.substr(k)},z=a;for(int t=0;t<4*n*n&&trick(z);t++)if(z==a){on.insert(a);break;}}printf("%s %d %zu\n",v[1],n,on.size());}}

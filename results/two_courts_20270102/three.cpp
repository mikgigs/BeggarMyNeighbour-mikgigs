// three courts: all cycles of every size. ./three XYZ N0 N1 ; form: hands end with court + penalty blanks, both hold a court
#include <bits/stdc++.h>
using namespace std; typedef pair<string,string> Q; static int pen(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
static int mixed; static bool trick(Q&s){const string h[2]={s.first,s.second};size_t i[2]={0,0};string pile;int t=0,o=0,nc=0;for(;;){if(i[t]>=h[t].size())return false;char c=h[t][i[t]++];pile+=c;int v=pen(c);if(v){nc++;o=v;t^=1;}else if(o){if(!--o){int w=t^1;s={h[w].substr(i[w])+pile,h[t].substr(i[t])};mixed=nc;return true;}}else t^=1;}}
int main(int c,char**v){string X=v[1];sort(X.begin(),X.end());for(int n=atoi(v[2]);n<=atoi(v[3]);n++){unordered_set<string> seen;map<array<int,3>,int> L;string ex;long pos=0;string P=X;
 do for(int two=0;two<2;two++){int p=pen(P[1]),q=pen(P[2]);int s=n-3-p-q;for(int a=0;a<=s;a++)for(int d=0;a+d<=s;d++){string A=string(a,'-')+P[0]+string(d,'-')+P[1]+string(p,'-'),B=string(s-a-d,'-')+P[2]+string(q,'-');Q z=two?Q{B,A}:Q{A,B};Q o=z;string k=z.first+"/"+z.second;if(seen.count(k))continue;
   // follow; cycle detection by Brent
   Q t=z;long pw=1,la=0;bool on=false;for(;;){if(!trick(t))break;if(t==o){on=true;break;}if(t==z)break;if(++la==pw){z=t;pw*=2;la=0;}}
   if(on){int len=0,m2=0,sw=0;Q u=o;do{seen.insert(u.first+"/"+u.second);int f=count_if(u.first.begin(),u.first.end(),pen);trick(u);if(mixed>1)m2++;len++;pos++;}while(u!=o);L[{len,m2,0}]++;if(ex.empty())ex=k;}}}
 while(next_permutation(P.begin(),P.end()));
 printf("%s %d positions %ld |",v[1],n,pos);int k=0;for(auto&[x,y]:L)if(k++<9)printf(" %d%s%s x%d",x[0],x[1]?"m":"",x[1]?to_string(x[1]).c_str():"",y);printf(" | %s\n",ex.c_str());fflush(stdout);}}

// stdin: positions P/Q on cycles. Complete backward tree (cap CAP states). Output: key n peak(min hand on cycle, max) treemax states depth complete equal
#include <bits/stdc++.h>
#include <omp.h>
using namespace std;typedef string S;static int pen(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
static bool fwd(S&a,S&b){S h[2]={a,b};size_t i[2]={0,0};S pl;int t=0,la=-1,ow=0;for(;;){if(i[t]==h[t].size())return 0;char c=h[t][i[t]++];pl+=c;int v=pen(c);if(v){la=t;ow=v;t^=1;}else if(la<0)t^=1;else if(--ow==0)break;}
 a=h[la].substr(i[la])+pl;b=h[1-la].substr(i[1-la]);return 1;}
int main(int c,char**v){size_t CAP=c>1?atol(v[1]):200000;vector<S>L;S l;while(getline(cin,l))if(l.size())L.push_back(l.substr(0,l.find(' ')));
#pragma omp parallel for schedule(dynamic,1)
for(size_t z=0;z<L.size();z++){size_t sl=L[z].find('/');S a=L[z].substr(0,sl),b=L[z].substr(sl+1);int n=a.size()+b.size();unordered_set<S>seen;vector<pair<S,int>>q;S k0=a+"/"+b;int pk=0;bool ok=1;
 for(int g=0;g<100000;g++){S k=a+"/"+b;if(!seen.insert(k).second)break;q.push_back({k,0});pk=max(pk,(int)min(a.size(),b.size()));if(!fwd(a,b)){ok=0;break;}}
 if(!ok||a+"/"+b!=k0){
#pragma omp critical
  printf("%s NOTCYCLE\n",L[z].c_str());continue;}
 size_t cy=q.size();int tm=pk,dep=0;long eq=0;S ds;bool full=1;
 for(size_t i=0;i<q.size();i++){S k=q[i].first;int d=q[i].second;size_t p=k.find('/');S w=k.substr(0,p),o=k.substr(p+1);
  int e=w.size(),r=0;while(r<e&&w[e-1-r]=='-')r++;if(r==e||r!=pen(w[e-1-r]))continue;
  for(int m=r+1;m<=e;m++){/* suffix of length m as a trick */ int t=0,la=-1,ow=0;bool good=1;S A,B;for(int j=e-m;j<e;j++){char ch=w[j];(t?B:A)+=ch;int x=pen(ch);if(x){la=t;ow=x;t^=1;}else if(la<0)t^=1;else if(--ow==0&&j<e-1){good=0;break;}}
   if(!good)break;S rest=w.substr(0,e-m);S P,Q;/* leader hand, other hand */ if(la==0){P=A+rest;Q=B+o;}else{P=A+o;Q=B+rest;}
   S kk=P+"/"+Q;if(seen.insert(kk).second){q.push_back({kk,d+1});dep=max(dep,d+1);int mn=min(P.size(),Q.size());tm=max(tm,mn);if(P.size()==Q.size()){eq++;ds+=kk;ds+='\n';}}}
  if(q.size()>CAP){full=0;break;}}
#pragma omp critical
 if(eq)printf("# cycle %s %ld deals\n%s\n",L[z].c_str(),eq,ds.c_str());}
}

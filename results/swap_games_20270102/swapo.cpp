// swapo REG WORDFILE BMAX THREADS: the same with a fixed order of the courts of W, one word per line (letters J Q K A); all distributions of at most BMAX blanks.
// swap REG C BMAX [JT]: long hands W (C high courts, JT Jacks, at most BMAX blanks) against the short hand REG, long hand to lead, for which the
// play reaches, after one pass over W, the position with the players exchanged: the first player holds REG and the other, to lead, all the rest.
// Ranks of Q/K/A are fixed only when the play asks. Each candidate is played with every allowed choice of ranks; prints infinite games: "cards W/REG".
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#include <thread>
#include <atomic>
#include <mutex>
using namespace std;
static thread_local string WD;static string R;static int C,BM,JT,RL;static int CQ=4,CK=4,CA=4;static mutex mu;static atomic<long> nodes(0),cand(0),inf(0);
static inline int pn(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
// plain play with cycle detection (Brent); 1 infinite, 0 ends, -1 open
static int play(const string&x,const string&y){static thread_local char h[2][1<<16];int a[2]={0,0},b[2]={(int)x.size(),(int)y.size()};memcpy(h[0],x.data(),b[0]);memcpy(h[1],y.data(),b[1]);int l=0;string c0,c1;int cl=0,nx=1;
 for(int t=0;t<20000;t++){if(t==nx||!t){c0.assign(h[0]+a[0],b[0]-a[0]);c1.assign(h[1]+a[1],b[1]-a[1]);cl=l;if(t)nx*=2;}
  char p[160];int np=0,own=-1,d=0,q=l;for(;;){if(a[q]==b[q])return 0;char k=h[q][a[q]++];p[np++]=k;int v=pn(k);if(v){own=q;d=v;q^=1;}else if(own>=0){if(!--d)break;}else q^=1;}
  if(b[own]+np>65000){int n=b[own]-a[own];memmove(h[own],h[own]+a[own],n);a[own]=0;b[own]=n;}memcpy(h[own]+b[own],p,np);b[own]+=np;l=own;
  if(l==cl&&b[0]-a[0]==(int)c0.size()&&!memcmp(h[0]+a[0],c0.data(),c0.size())&&!memcmp(h[1]+a[1],c1.data(),c1.size()))return 1;}
 return -1;}
struct S{unsigned char reg[200],won[100],pile[100];int rh,rn,wn,np,need,paid,cur,last,turn;char v[170];unsigned char lb[170];int tl,nb,nj,nh,q,k,a;}; // ids 0..127 tape, 128.. REG
struct W{long n=0;vector<string> out;};
static bool feas(const S&s){int o4=0,o3=0,o2=0;for(int i=0;i<s.tl;i++)if(s.v[i]=='H'){if(s.lb[i]>=4)o4++;else if(s.lb[i]==3)o3++;else o2++;}int fa=CA-s.a,fk=CK-s.k,fq=CQ-s.q;return fa>=0&&fk>=0&&fq>=0&&o4<=fa&&o4+o3<=fa+fk&&o4+o3+o2<=fa+fk+fq;}
static void fill(string&w,const S&s,int i,int q,int k,int a){for(;i<s.tl;i++)if(w[i]=='H')break;if(i>=s.tl){if(play(w,R)==1){inf++;lock_guard<mutex>_(mu);printf("%d %s/%s\n",(int)w.size()+RL,w.c_str(),R.c_str());}return;}
 int l=s.lb[i];if(l<=2&&q<CQ){w[i]='Q';fill(w,s,i+1,q+1,k,a);}if(l<=3&&k<CK){w[i]='K';fill(w,s,i+1,q,k+1,a);}if(a<CA){w[i]='A';fill(w,s,i+1,q,k,a+1);}w[i]='H';}
static int STOP=0;static thread_local vector<S>*col;
static void dfs(S&s,W&w);
static void done(S&s,int who,W&w){if(who==1){for(int i=0;i<s.np;i++)s.reg[s.rh+s.rn++]=s.pile[i];if(s.rh>60){memmove(s.reg,s.reg+s.rh,s.rn);s.rh=0;}}else for(int i=0;i<s.np;i++)s.won[s.wn++]=s.pile[i];
 s.np=0;s.need=0;s.paid=0;s.cur=-1;s.last=-1;s.turn=who;
 if(s.wn>RL)return; // the first player would have to keep more than REG
 // won must be able to be the end of REG
 for(int i=0;i<s.wn;i++){char x=s.v[s.won[i]],y=R[RL-s.wn+i];if(x!=y&&!(x=='H'&&pn(y)>=2&&s.lb[s.won[i]]<=pn(y)))return;}
 if(who==1&&s.tl>0){string u;bool ok=true;int nb=s.nb,nj=s.nj,nh=s.nh;for(int i=0;i<RL-s.wn;i++){char c=R[i];if(c=='-')nb++;else if(c=='J')nj++;else nh++;}
  int wi=s.nj+s.nh;for(int i=0;i<RL-s.wn&&ok;i++)if(R[i]!='-'){ok=wi<(int)WD.size()&&WD[wi]==R[i];wi++;}
  if(ok&&wi==(int)WD.size()&&nb<=BM){cand++;S t=s;for(int i=0;i<RL-s.wn;i++){char c=R[i];t.v[t.tl]=c;t.lb[t.tl++]=0;if(c=='Q')t.q++;else if(c=='K')t.k++;else if(c=='A')t.a++;}string z(t.v,t.v+t.tl);if(feas(t))fill(z,t,0,t.q,t.k,t.a);}}
 if(STOP&&s.tl>=STOP){col->push_back(s);return;}
 dfs(s,w);}
static void put(S&s,int id,int who,W&w){s.pile[s.np++]=id;char c=s.v[id];if(c!='-'){s.last=who;s.turn=who^1;s.paid=0;s.cur=id;s.need=c=='H'?0:pn(c);dfs(s,w);return;}
 if(s.last>=0){s.turn=who;s.paid++;if(s.v[s.cur]=='H'){int k=s.cur;if(s.paid==s.lb[k]){if(s.lb[k]<4){S t=s;t.lb[k]++;if(feas(t))dfs(t,w);}S t=s;char r=" .QKA"[s.lb[k]];t.v[k]=r=='.'?'Q':r;if(s.lb[k]==2){t.v[k]='Q';t.q++;}else if(s.lb[k]==3){t.v[k]='K';t.k++;}else{t.v[k]='A';t.a++;}if(feas(t))done(t,t.last,w);return;}dfs(s,w);return;}
  if(s.paid==s.need){done(s,s.last,w);return;}dfs(s,w);return;}
 s.turn=who^1;dfs(s,w);}
static void dfs(S&s,W&w){w.n++;if(s.turn==1){if(!s.rn)return;S t=s;int id=t.reg[t.rh++];t.rn--;put(t,id,1,w);return;}
 if(s.nb<BM){S t=s;int id=t.tl++;t.v[id]='-';t.nb++;put(t,id,0,w);}
 int wi=s.nj+s.nh;if(wi<(int)WD.size()){S t=s;int id=t.tl++;char x=WD[wi];t.v[id]=x;if(x=='J')t.nj++;else{t.nh++;if(x=='Q')t.q++;else if(x=='K')t.k++;else t.a++;}put(t,id,0,w);}}
int main(int c,char**v){R=v[1];RL=R.size();BM=atoi(v[3]);int th=atoi(v[4]);CQ=CK=CA=99;vector<string> L;FILE*f=fopen(v[2],"r");char b[200];while(fscanf(f,"%199s",b)==1)L.push_back(b);
 S s;memset(&s,0,sizeof s);for(int i=0;i<RL;i++){s.v[128+i]=R[i];s.reg[i]=128+i;}s.rn=RL;s.cur=s.last=-1;atomic<size_t> ix(0);vector<thread> T;
 for(int i=0;i<th;i++)T.emplace_back([&]{size_t k;while((k=ix++)<L.size()){WD=L[k];W u;long c0=cand;S t=s;dfs(t,u);nodes+=u.n;lock_guard<mutex>_(mu);fprintf(stderr,"%s %d nodes %ld\n",L[k].c_str(),BM,u.n);fflush(stdout);}});for(auto&x:T)x.join();
 fprintf(stderr,"%s words %zu blanks<=%d: nodes %ld candidates %ld infinite %ld\n",R.c_str(),L.size(),BM,(long)nodes,(long)cand,(long)inf);}

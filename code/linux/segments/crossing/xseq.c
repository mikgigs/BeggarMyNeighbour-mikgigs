/* xseq: crossing sequences of a cycle. stdin: cycle keys (first field P/Q, P to move).
   Tape = hand h (0 = P, 1 = Q). Event i = just before h plays its i-th card; state = (other hand, pile, debt).
   phi(i) = i + n_h(i) = the same boundary one lap later. Periodic boundaries carry a periodic crossing sequence.
   mode default: per cycle and hand: key h R nper q d mult | window of pieces cut at the most repeated sequence
   mode "nodes": per periodic boundary: id idnext key h i  word-of-hand-at-i state */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
#define MAXN 128
#define MAXR 60000
typedef unsigned long long u64;
typedef struct { char c[2][MAXN]; int n[2]; int p; char pile[MAXN]; int np, battle, to; unsigned char ci[2][MAXN], pi[MAXN]; int win; } G;
static int FREE=0; static __thread char lab[MAXN];
static int pen(int c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
static int play(G*g){ /* one card; returns 0 if over */
  int p=g->p; if(!g->n[p]) return 0; char c=g->c[p][0]; unsigned char id=g->ci[p][0]; memmove(g->c[p],g->c[p]+1,--g->n[p]); memmove(g->ci[p],g->ci[p]+1,g->n[p]); g->pi[g->np]=id; g->pile[g->np++]=c; g->win=-1;
  if(c=='-'){ if(!g->battle) g->p^=1; else if(--g->to==0){ int w=p^1; for(int i=g->np-1;i>=0;i--) if(g->pile[i]!='-'){g->win=g->pi[i];break;} memcpy(g->ci[w]+g->n[w],g->pi,g->np); memcpy(g->c[w]+g->n[w],g->pile,g->np); g->n[w]+=g->np; g->np=0; g->battle=0; g->p=w; } }
  else { g->battle=1; g->to=pen(c); g->p^=1; }
  return 1; }
static u64 mix(u64 h,u64 x){h^=x+0x9e3779b97f4a7c15ULL+(h<<6)+(h>>2);h*=0xff51afd7ed558ccdULL;h^=h>>32;return h;}
static u64 sth(const G*g,int h){u64 x=77; int o=h^1; for(int i=0;i<g->n[o];i++)x=mix(x,lab[g->ci[o][i]]); x=mix(x,1000); for(int i=0;i<g->np;i++)x=mix(x,lab[g->pi[i]]); int k=g->np-1; while(k>=0&&g->pile[k]=='-')k--; return mix(x,2000+(g->battle&&k>=0&&lab[g->pi[k]]=='*'?99:g->to));}
typedef struct { u64 s[MAXR],id[MAXR]; int n[MAXR],f[MAXR],per[MAXR]; char c[MAXR]; char st[MAXR]; } W;
static int samestate(const G*a,const G*b){return a->p==b->p&&a->np==b->np&&a->n[0]==b->n[0]&&!memcmp(a->c[0],b->c[0],a->n[0])&&!memcmp(a->c[1],b->c[1],a->n[1])&&!memcmp(a->pile,b->pile,a->np);}
static int parse(const char*d,G*g){memset(g,0,sizeof*g);const char*s=strchr(d,'/');if(!s)return 0;g->n[0]=s-d;memcpy(g->c[0],d,g->n[0]);g->n[1]=strlen(s+1);memcpy(g->c[1],s+1,g->n[1]); for(int i=0;i<g->n[0];i++)g->ci[0][i]=i; for(int i=0;i<g->n[1];i++)g->ci[1][i]=g->n[0]+i; return g->n[0]+g->n[1]<MAXN;}
static int labels(const char*d){ G g,g0; if(!parse(d,&g))return 0; g0=g; int N=g.n[0]+g.n[1]; char all[MAXN],won[MAXN]={0}; int perm[MAXN];
  memcpy(all,g.c[0],g.n[0]); memcpy(all+g.n[0],g.c[1],g.n[1]); long guard=0;
  do{ if(!play(&g)||++guard>10000000)return 0; if(g.win>=0&&g.np==0)won[g.win]=1; }while(!(g.np==0&&samestate(&g,&g0)));
  for(int i=0;i<N;i++){ int id=i<g.n[0]?g.ci[0][i]:g.ci[1][i-g.n[0]]; perm[id]=i; }
  for(int i=0;i<N;i++){ int w=0,k=i; do{w|=won[k];k=perm[k];}while(k!=i); lab[i]=(all[i]=='-'||w||!FREE)?all[i]:'*'; } return 1; }
int main(int ac,char**av){ int nodes=ac>1&&!strcmp(av[1],"nodes"),orb=ac>1&&!strcmp(av[1],"orb"); for(int i=1;i<ac;i++) if(!strcmp(av[i],"free"))FREE=1; int skel=ac>1&&!strcmp(av[1],"skel"); static char line[600]; int B=1<<14; char**buf=malloc(B*sizeof*buf),**out=malloc(B*sizeof*out);
 for(;;){ int nb=0; while(nb<B&&fgets(line,sizeof line,stdin)){char k[400]; if(sscanf(line,"%399s",k)==1&&strchr(k,'/'))buf[nb++]=strdup(k);} if(!nb)break;
 #pragma omp parallel
 { W*w=malloc(sizeof*w); char*stamp=malloc(MAXR); int*vis=malloc(MAXR*sizeof(int));
 #pragma omp for schedule(dynamic,32)
 for(int b=0;b<nb;b++){ size_t cap=1<<16; char*o=malloc(cap); size_t L=0; o[0]=0; labels(buf[b]);
  if(skel){ G g,g0; parse(buf[b],&g); g0=g; char bst[300]="~",t[300]; do{ if(g.np==0){ int l=0,m=g.p; for(int i=0;i<g.n[m];i++)t[l++]=lab[g.ci[m][i]]; t[l++]='/'; for(int i=0;i<g.n[m^1];i++)t[l++]=lab[g.ci[m^1][i]]; t[l]=0; if(strcmp(t,bst)<0)strcpy(bst,t);} play(&g);}while(!(g.np==0&&samestate(&g,&g0))); sprintf(o,"%s %s\n",bst,buf[b]); out[b]=o; continue; }
  for(int h=0;h<2;h++){ G g,g0; parse(buf[b],&g); g0=g; int R=0,ok=1; 
   do{ if(g.p==h){ if(R>=MAXR){ok=0;break;} w->s[R]=sth(&g,h); w->n[R]=g.n[h]; w->c[R]=lab[g.ci[h][0]]; R++; } if(!play(&g)){ok=0;break;} }while(!(g.np==0&&samestate(&g,&g0)));
   if(!ok||!R){L+=sprintf(o+L,"%s %d FAIL\n",buf[b],h);continue;}
   for(int i=0;i<R;i++){w->f[i]=(i+w->n[i])%R;w->per[i]=0;vis[i]=0;}
   int q=0,dmin=1<<30,dmax=0,np=0;
   for(int i=0;i<R;i++) if(!vis[i]){ int j=i; while(!vis[j]){vis[j]=i+1;j=w->f[j];} if(vis[j]==i+1){ int len=0,k=j; do{len++;k=w->f[k];}while(k!=j);
      u64*sq=malloc(len*sizeof(u64)); int*nd=malloc(len*sizeof(int)); k=j; for(int t=0;t<len;t++){nd[t]=k;sq[t]=w->s[k];k=w->f[k];}
      int d; for(d=1;d<=len;d++) if(len%d==0){int e=1;for(int t=0;t<len&&e;t++) if(sq[t]!=sq[(t+d)%len])e=0; if(e)break;}
      for(int t=0;t<len;t++){u64 x=5;for(int u=0;u<d;u++)x=mix(x,sq[(t+u)%len]); w->id[nd[t]]=x; w->per[nd[t]]=d;} 
      q=len; if(d<dmin)dmin=d; if(d>dmax)dmax=d; np+=len; free(sq);free(nd);} }
   /* window multiplicity */
   int best=0,bi=-1; 
   for(int i=0;i<R;i++) if(w->per[i]){ int m=0; for(int j=i;j<i+w->n[i];j++) if(w->per[j%R]&&w->id[j%R]==w->id[i])m++; if(m>best||(m==best&&w->per[i]<w->per[bi])){best=m;bi=i;} }
   if(nodes){ for(int i=0;i<R;i++) if(w->per[i]){ if(L+1000>cap){cap*=2;o=realloc(o,cap);} L+=sprintf(o+L,"%016llx %016llx %d %d %d ",w->id[i],w->id[w->f[i]],b,h,i); for(int j=i;j<i+w->n[i];j++)o[L++]=w->c[j%R]; o[L++]='\n';o[L]=0;} }
   else if(orb){ for(int i=0;i<R;i++) vis[i]=0; for(int i=0;i<R;i++) if(w->per[i]&&!vis[i]){ u64 mn=~0ULL; int k=i,at=i; do{vis[k]=1; if(w->id[k]<mn){mn=w->id[k];at=k;} k=w->f[k];}while(k!=i);
       if(L+400>cap){cap*=2;o=realloc(o,cap);} L+=sprintf(o+L,"%016llx %s %d %d %d %d\n",mn,buf[b],h,at,w->per[i],R); } }
   else { L+=sprintf(o+L,"%s %d R%d np%d q%d d%d-%d m%d d%d ",buf[b],h,R,np,q,dmin,dmax,best,w->per[bi]);
     for(int j=bi;j<bi+w->n[bi];j++){ if(j>bi&&w->per[j%R]&&w->id[j%R]==w->id[bi])o[L++]='|'; o[L++]=w->c[j%R]; }
     G g2; parse(buf[b],&g2); int r=0; while(1){ if(g2.p==h){ if(r==bi)break; r++; } play(&g2);} 
     L+=sprintf(o+L," other=%.*s pile=%.*s to=%d\n",g2.n[h^1],g2.c[h^1],g2.np,g2.pile,g2.to); }
  } out[b]=o; }
 free(w);free(stamp);free(vis);} 
 for(int b=0;b<nb;b++){fputs(out[b],stdout);free(out[b]);free(buf[b]);} }
 return 0; }

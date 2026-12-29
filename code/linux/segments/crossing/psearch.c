/* psearch: direct search of loop pieces at a constant crossing state sigma = (other hand, pile, tape to play).
   stdin lines: OTHER PILE  ('.' = empty; cards - * J Q K A; the last court of the pile was played by the other hand).
   args: B (max blanks) C (max courts) [NODECAP per sigma] [q = counts only].
   Courts of the piece stay open; a rank is fixed only when the court wins a trick. '*' = never wins; need = lowest rank allowed.
   out: P other pile word needs period    S other pile pieces nodes capped lapcap */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
#define M 72
enum {BL=0,OP=5};
typedef unsigned char u8;
typedef struct { u8 lab[M],need[M],nev[M]; int nid;            /* cards */
  u8 o[M],pl[M],out[M]; int no,np,nout; int to,att,tk;          /* other hand, pile, output, attacker, blanks taken */
  int turn;                                                     /* 0 tape, 1 other */
  u8 w0[M],w[M]; int nw0,rd,nw; int lap; int bl,co; } S;
typedef struct { int no,np; char o[M],p[M]; int to0,att0,tk0,turn0; } SG;
typedef struct { const SG*g; int B,C; long nodes,cap,found,lapcap; int quiet; char*buf; size_t bl,bc; } X;
static int rk(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
static const char*LC="-JQKA*";
static int pack(const S*s){ int f[6]={0},n2=0,n3=0,n4=0,t=0; for(int i=0;i<s->nid;i++){int l=s->lab[i]; if(!l)continue; t++; f[l]++; if(l==OP){n2+=s->need[i]>=2;n3+=s->need[i]>=3;n4+=s->need[i]>=4;}}
  if(t>16||f[1]>4||f[2]>4||f[3]>4||f[4]>4)return 0; return n4<=4-f[4]&&n3<=8-f[3]-f[4]&&n2<=12-f[2]-f[3]-f[4]; }
static void go(X*x,S*s);
static void win(S*s,int by){ if(by){memcpy(s->o+s->no,s->pl,s->np);s->no+=s->np;} else {memcpy(s->out+s->nout,s->pl,s->np);s->nout+=s->np;} s->np=0;s->att=-1;s->tk=0;s->turn=by; }
/* a blank paid / card c played by the side to move; continues the search. 'by' = side that plays id */
static void playc(X*x,S*s,int id){ int by=s->turn; s->pl[s->np++]=id;
  if(s->lab[id]!=BL){ s->att=id;s->tk=0;s->turn=by^1; go(x,s); return; }
  if(s->att<0){ s->turn=by^1; go(x,s); return; }
  s->tk++; int a=s->att,l=s->lab[a];
  if(l!=OP){ if(s->tk==l)win(s,by^1); go(x,s); return; }
  if(!s->nev[a]&&s->tk>=s->need[a]){ S t=*s; t.lab[a]=t.tk; if(pack(&t)){ win(&t,by^1); go(x,&t);} }
  if(s->tk+1>4)return; if(s->need[a]<s->tk+1){ s->need[a]=s->tk+1; if(!pack(s))return; } go(x,s); }
/* state equals sigma? may fix an open card that lands on a fixed place */
static int match(const SG*g,S*s){ if(s->no!=g->no||s->np!=g->np)return 0; int ch=0;
  for(int i=0;i<g->no+g->np;i++){ int id=i<g->no?s->o[i]:s->pl[i-g->no]; char c=i<g->no?g->o[i]:g->p[i-g->no]; int l=s->lab[id];
    if(c=='-'){ if(l)return 0; } else if(!l)return 0; else if(c=='*'){ if(l!=OP)return 0; s->nev[id]=1; }
    else { int r=rk(c); if(l==OP){ if(s->nev[id]||s->need[id]>r||(s->att==id&&s->tk>=r))return 0; s->lab[id]=r;ch=1; } else if(l!=r)return 0; } }
  return !ch||pack(s); }
/* after one period the cards are permuted: every card must meet the needs of all cards on its orbit */
static int orbitneed(X*x,S*s){ int par[M]; const SG*g=x->g; for(int i=0;i<s->nid;i++)par[i]=i;
  #define FI(a) ({int _a=(a); while(par[_a]!=_a)_a=par[_a]; _a;})
  for(int i=0;i<s->nw0;i++){int a=FI(s->w0[i]),b=FI(s->out[i]); par[a]=b;}
  for(int i=0;i<g->no+g->np;i++){int a=FI(i),b=FI(i<g->no?s->o[i]:s->pl[i-g->no]); par[a]=b;}
  u8 mx[M]={0}; for(int i=0;i<s->nid;i++)if(s->lab[i]==OP){int r=FI(i); if(s->need[i]>mx[r])mx[r]=s->need[i];}
  for(int i=0;i<s->nid;i++)if(s->lab[i]==OP)s->need[i]=mx[FI(i)]; return pack(s); }
static void found(X*x,S*s){ if(!orbitneed(x,s))return; x->found++; if(x->quiet)return; if(x->bl+400>x->bc){x->bc=x->bc?2*x->bc:1<<16;x->buf=realloc(x->buf,x->bc);} char*b=x->buf+x->bl; int k=sprintf(b,"P %s %s ",x->g->no?x->g->o:".",x->g->np?x->g->p:".");
  for(int i=0;i<s->nw0;i++)b[k++]=LC[s->lab[s->w0[i]]]; b[k++]=' '; for(int i=0;i<s->nw0;i++)b[k++]=s->lab[s->w0[i]]==OP?'0'+s->need[s->w0[i]]:'.'; k+=sprintf(b+k," %d\n",s->lap); x->bl+=k; }
static void endlap(X*x,S*s){ /* state already matched; tape word fully read */
  if(s->lap==0){ memcpy(s->w0,s->w,s->nw); s->nw0=s->nw; }
  s->lap++; if(s->nout!=s->nw)return; int eq=1; for(int i=0;i<s->nw;i++) if(s->lab[s->out[i]]!=s->lab[s->w0[i]]){eq=0;break;}
  if(eq){found(x,s);return;} if(s->lap>=400){x->lapcap++;return;}
  memcpy(s->w,s->out,s->nout); s->nw=s->nout;s->rd=0;s->nout=0; go(x,s); }
static void go(X*x,S*s){ if(x->nodes>=x->cap)return; x->nodes++;
  if(s->turn==1){ if(!s->no)return; int id=s->o[0]; memmove(s->o,s->o+1,--s->no); playc(x,s,id); return; }
  if(s->lap>0){ if(s->rd<s->nw){ playc(x,s,s->w[s->rd++]); return; } if(match(x->g,s))endlap(x,s); return; }
  if(s->rd>0){ S t=*s; if(match(x->g,&t))endlap(x,&t); }
  if(s->nid>=M-1)return;
  if(s->bl<x->B){ S t=*s; int id=t.nid++; t.lab[id]=BL;t.need[id]=0;t.nev[id]=0; t.bl++; t.w[t.nw++]=id;t.rd++; playc(x,&t,id); }
  if(s->co<x->C){ S t=*s; int id=t.nid++; t.lab[id]=OP;t.need[id]=1;t.nev[id]=0; t.co++; t.w[t.nw++]=id;t.rd++; if(pack(&t))playc(x,&t,id); } }
int main(int ac,char**av){ int B=atoi(av[1]),C=atoi(av[2]); long cap=ac>3?atol(av[3]):1L<<60; int quiet=ac>4; SG*g=NULL; int n=0,cg=0; char a[200],b[200];
  while(scanf("%199s %199s",a,b)==2){ if(n==cg){cg=cg?2*cg:1024;g=realloc(g,cg*sizeof*g);} SG*q=&g[n++]; memset(q,0,sizeof*q); if(strcmp(a,"."))strcpy(q->o,a); if(strcmp(b,"."))strcpy(q->p,b); q->no=strlen(q->o);q->np=strlen(q->p); }
  long tn=0,tf=0,tc=0,hit=0; double t0=omp_get_wtime(),last=t0; int done=0;
  #pragma omp parallel for schedule(dynamic,1) reduction(+:tn,tf,tc,hit)
  for(int i=0;i<n;i++){ X x={&g[i],B,C,0,cap,0,0,quiet,NULL,0,0}; S s; memset(&s,0,sizeof s); s.att=-1;
    for(int j=0;j<g[i].no+g[i].np;j++){ char c=j<g[i].no?g[i].o[j]:g[i].p[j-g[i].no]; int id=s.nid++; s.lab[id]=c=='*'?OP:rk(c); s.need[id]=c=='*'; s.nev[id]=c=='*'; if(j<g[i].no)s.o[s.no++]=id; else { s.pl[s.np++]=id; if(c!='-'){s.att=id;s.tk=0;} else if(s.att>=0)s.tk++; } }
    if(s.att>=0&&s.lab[s.att]==OP)s.need[s.att]=s.tk+1;
    if(pack(&s))go(&x,&s);
    tn+=x.nodes;tf+=x.found;tc+=x.nodes>=cap;hit+=x.found>0;
    #pragma omp critical
    { if(x.bl)fwrite(x.buf,1,x.bl,stdout); if(x.found||x.nodes>=cap||x.lapcap)printf("S %s %s %ld %ld %d %ld\n",g[i].no?g[i].o:".",g[i].np?g[i].p:".",x.found,x.nodes,x.nodes>=cap,x.lapcap); done++;
      double t=omp_get_wtime(); if(t-last>10){last=t;fprintf(stderr,"%d/%d (%.1f%%) %.0f s, ETA %.0f s\n",done,n,100.*done/n,t-t0,(t-t0)*(n-done)/done);fflush(stdout);} }
    free(x.buf); }
  fprintf(stderr,"TOTAL sigma %d with pieces %ld pieces %ld nodes %ld capped %ld %.1f s\n",n,hit,tf,tn,tc,omp_get_wtime()-t0); return 0; }

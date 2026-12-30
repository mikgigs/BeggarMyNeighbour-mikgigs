
#define TS (1<<21)
typedef struct{u a,b;int f,n;}L;static L T[TS];static char*W[3000000];static int nw;static long made;
static L*get(u a,u b,int add){u h=(a*0x9E3779B97F4A7C15ULL^b)*0xff51afd7ed558ccdULL>>43;for(;;h=(h+1)&(TS-1)){if(T[h].n==0){if(!add)return 0;T[h].a=a;T[h].b=b;T[h].f=nw;return T+h;}if(T[h].a==a&&T[h].b==b)return T+h;}}
static void load(char*fn){FILE*f=fopen(fn,"r");u a,b,c;int d;static char w[4096];while(fscanf(f,"%llx %llx %llx %d %4095s",&a,&b,&c,&d,w)==5){L*l=get(a,b,1);if(l->f+l->n!=nw)exit(9);W[nw++]=strdup(w);l->n++;}fclose(f);}
static int vv(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:c=='*'?5:0;}
static int MAXN=78,LO=2,HI=1000;
#define CS (1<<27)
static u*CT;static int seen(u h){if(!CT)CT=calloc(CS,8);if(!h)h=1;for(u q=h>>37;;q=(q+1)&(CS-1)){if(!CT[q]){CT[q]=h;return 0;}if(CT[q]==h)return 1;}}

static void swap(int p,int i,int j,u x,u y){ L*l=get(x,y,0);if(!l||l->n<LO||l->n>HI)return; int o=1-p,len=ln[p][i]; if(j-i>len)return; {u h=(x*0x9E3779B97F4A7C15ULL^y)*0xff51afd7ed558ccdULL+len-(j-i);for(int z=j;z<i+len;z++)h=(h^(S[p][z]+1))*0x100000001b3ULL;h^=h>>29;h*=0xc4ceb9fe1a85ec53ULL;h^=h>>32;if(seen(h))return;}
 for(int q=l->f;q<l->f+l->n;q++){ char*w=W[q];int wl=strlen(w); if(wl==j-i){int e=1;for(int z=0;z<wl&&e;z++)if(vv(w[z])!=S[p][i+z])e=0;if(e)continue;}
  static unsigned char D[2][1<<14];int A[2]={0,0},E[2]={0,0};unsigned char P[1024];int np=0;int cc[6]={0};
  for(int z=0;z<wl;z++)D[p][E[p]++]=vv(w[z]); for(int z=j;z<i+len;z++)D[p][E[p]++]=S[p][z];
  for(int z=ao[p][i];z<bo[p][i];z++)D[o][E[o]++]=S[o][z];
  int pen=0,last=-1; /* pile: who played what does not matter, only penalty and last court owner: p is to play */
  for(int z=ts[p][i];z<tn[p][i];z++){int c=LG[z];P[np++]=c;if(c)pen=c>4?4:c;else if(pen)pen--;}
  if(pen)last=o; int n=np+E[0]+E[1]; if(n>MAXN)continue; for(int s=0;s<2;s++)for(int z=0;z<E[s];z++)cc[D[s][z]]++;for(int z=0;z<np;z++)cc[P[z]]++;
  if(cc[1]>4||cc[2]>4||cc[3]>4||cc[4]>4||cc[1]+cc[2]+cc[3]+cc[4]+cc[5]>16)continue;
  int t=p,bad=0; while(1){ if(A[t]>=E[t]){bad=1;break;} int c=D[t][A[t]++];P[np++]=c;if(np>1000){bad=1;break;} if(c){pen=c>4?4:c;last=t;t=1-t;}else if(pen){if(--pen==0)break;}else t=1-t; }
  if(bad){fprintf(stderr,"END\n");continue;}
  for(int z=0;z<np;z++)D[last][E[last]++]=P[z];
  for(int s=0;s<2;s++){int h=s?1-last:last;for(int z=A[h];z<E[h];z++)putchar("-JQKA*"[D[h][z]]);putchar(s?'\n':'/');} made++; } }

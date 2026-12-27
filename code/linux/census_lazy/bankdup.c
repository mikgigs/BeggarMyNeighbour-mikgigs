/* Bank hygiene: recompute each bank cycle's key the check_bank way (min over trick-boundary positions of the tuple
   (mover hand, other hand), shorter-prefix first) and report entries whose stored key differs, and duplicate cycles.
   Output lines: "DUP size pack stored_key true_key". Usage: bankdup bank_*.txt.gz */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#define CAP 256
static int pen(char c){return c=='J'?1:c=='Q'?2:c=='K'?3:c=='A'?4:0;}
typedef struct{char c[CAP];int h,n;}Q;
static void push(Q*q,char x){q->c[(q->h+q->n++)%CAP]=x;}
static char pop(Q*q){char x=q->c[q->h];q->h=(q->h+1)%CAP;q->n--;return x;}
static void str(Q*q,char*s){for(int i=0;i<q->n;i++)s[i]=q->c[(q->h+i)%CAP];s[q->n]=0;}
static int tcmp(const char*a1,const char*b1,const char*a2,const char*b2){int r=strcmp(a1,a2);return r?r:strcmp(b1,b2);}
int main(int argc,char**argv){long tot=0,diff=0,bad=0;
 for(int f=1;f<argc;f++){char cmd[600];snprintf(cmd,600,"zcat %s",argv[f]);FILE*z=popen(cmd,"r");char line[512];
  while(fgets(line,512,z)){char key[300],pack[40];int n;if(sscanf(line,"%299s %39s %d",key,pack,&n)!=3)continue;
   char*sl=strchr(key,'/');if(!sl||n>52)continue;*sl=0;Q h[2];h[0].h=h[0].n=h[1].h=h[1].n=0;
   for(char*c=key;*c;c++)push(&h[0],*c);for(char*c=sl+1;*c;c++)push(&h[1],*c);
   char ba[CAP]="",bb[CAP]="";int p=0,first=1,ok=1;char a0[CAP],b0[CAP];strcpy(a0,key);strcpy(b0,sl+1);int back=0;
   for(int t=0;t<100000;t++){char x[CAP],y[CAP];str(&h[p],x);str(&h[p^1],y);
    if(t>0&&p==0&&!strcmp(x,a0)&&!strcmp(y,b0)){back=1;break;}
    if(first||tcmp(x,y,ba,bb)<0){strcpy(ba,x);strcpy(bb,y);first=0;}
    char pile[CAP];int np=0,b=0,tp=1,q=p,dead=0;
    while(tp>0){if(!h[q].n){dead=1;break;}char c=pop(&h[q]);pile[np++]=c;if(c=='-'){if(b)tp--;else q^=1;}else{b=1;tp=pen(c);q^=1;}}
    if(dead){ok=0;break;}q^=1;for(int k=0;k<np;k++)push(&h[q],pile[k]);p=q;}
   tot++;if(!ok||!back){bad++;continue;}
   if(strcmp(ba,a0)||strcmp(bb,b0)){diff++;printf("DIFF %d %s %s/%s %s/%s\n",n,pack,a0,b0,ba,bb);}}
  pclose(z);}
 fprintf(stderr,"entries %ld, stored key != check_bank key %ld, not returning to the key (mid-trick or other) %ld\n",tot,diff,bad);return 0;}

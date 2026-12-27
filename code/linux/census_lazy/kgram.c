/* k-grams over {-, J, C} (C = Q/K/A or an open court) of the canonical long hand's hidden part.
   Alive: census cycle lines "C word/other" from the files given after "--alive" (all sizes); dead: "D line t word" from
   stdin, lines with line number in LINES (comma list). For k = 5..9: k-grams in no alive word, ranked by the share of
   dead words that contain them. Also a greedy cover: how many dead words a set of the top absent k-grams kills. */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
static int code(char c){return c=='-'?0:c=='J'?1:2;}
static unsigned char *AL[10]; static long *DC[10];
static int mapc(int c){return c=='-'?'-':c=='J'?'J':'C';}
int main(int argc,char**argv){
 const char*LINES=argv[1]; int pw[11]={1};for(int i=1;i<11;i++)pw[i]=pw[i-1]*3;
 for(int k=5;k<=9;k++){AL[k]=calloc(pw[k],1);DC[k]=calloc(pw[k],sizeof(long));}
 long nal=0;
 for(int f=2;f<argc;f++){FILE*z=fopen(argv[f],"r");char line[256];
  while(fgets(line,256,z)){if(line[0]!='C'||line[1]!=' ')continue;char*w=line+2;char*sl=strchr(w,'/');if(!sl)continue;int L=sl-w-2;nal++;
   char s[80];for(int i=0;i<L;i++)s[i]=mapc(w[i]);
   for(int k=5;k<=9;k++)for(int i=0;i+k<=L;i++){int c=0;for(int t=0;t<k;t++)c=c*3+code(s[i+t]);AL[k][c]=1;}}
  fclose(z);}
 static char words[6000000][48];long nd=0;char line[256];
 while(fgets(line,256,stdin)){int ln;long t;char w[80];if(sscanf(line,"D %d %ld %79s",&ln,&t,w)!=3)continue;
  char key[16];snprintf(key,16,",%d,",ln);char lst[200];snprintf(lst,200,",%s,",LINES);if(!strstr(lst,key))continue;
  int L=strlen(w);if(nd>=6000000)break;for(int i=0;i<L&&i<47;i++)words[nd][i]=mapc(w[i]);words[nd][L<47?L:47]=0;nd++;}
 printf("alive words %ld, dead words %ld\n",nal,nd);
 for(int k=5;k<=9;k++){
  static unsigned char seen[20000];
  for(long d=0;d<nd;d++){int L=strlen(words[d]);memset(seen,0,pw[k]);for(int i=0;i+k<=L;i++){int c=0;for(int t=0;t<k;t++)c=c*3+code(words[d][i+t]);if(!AL[k][c]&&!seen[c]){seen[c]=1;DC[k][c]++;}}}
  long any=0;for(long d=0;d<nd;d++){int L=strlen(words[d]),hit=0;for(int i=0;i+k<=L&&!hit;i++){int c=0;for(int t=0;t<k;t++)c=c*3+code(words[d][i+t]);if(!AL[k][c])hit=1;}any+=hit;}
  int nabs=0;for(int c=0;c<pw[k];c++)if(!AL[k][c])nabs++;
  printf("k=%d: %d of %d k-grams never in a cycle; dead words containing one: %ld (%.1f%%). top:",k,nabs,pw[k],any,100.0*any/nd);
  for(int r=0;r<8;r++){long b=0;int bc=-1;for(int c=0;c<pw[k];c++)if(DC[k][c]>b){b=DC[k][c];bc=c;}if(bc<0)break;char g[12];int c=bc;for(int t=k-1;t>=0;t--){g[t]="-JC"[c%3];c/=3;}g[k]=0;printf(" %s:%.1f%%",g,100.0*b/nd);DC[k][bc]=-DC[k][bc];}
  for(int c=0;c<pw[k];c++)if(DC[k][c]<0)DC[k][c]=-DC[k][c];
  printf("\n");}
 return 0;}

/* stdin: skeleton left ... ; stdout: all distinct fillings */
#include <stdio.h>
#include <string.h>
static char s[256],l[256],o[256];static int pos[64],np,cnt[5];static const char*R="JQKA";
static void go(int i){if(i==np){puts(o);return;}for(int r=0;r<4;r++)if(cnt[r]){cnt[r]--;o[pos[i]]=R[r];go(i+1);cnt[r]++;}}
int main(){static char b[1024];while(fgets(b,1024,stdin)){if(sscanf(b,"%255s %255s",s,l)<2)continue;strcpy(o,s);np=0;memset(cnt,0,sizeof cnt);for(int i=0;s[i];i++)if(s[i]=='*')pos[np++]=i;if(l[0]!='.')for(int i=0;l[i];i++)cnt[strchr(R,l[i])-R]++;go(0);}}

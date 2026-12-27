#define main cyckeys_main
#include "./code/linux/cyckeys.c"
#undef main
int main(void) { char l[512]; while (fgets(l, sizeof l, stdin)) { char d[300]; if (sscanf(l, "%299s", d) != 1) continue; char k[2 * MAXN]; int T; if (cyc_key(d, k, &T)) printf("%s %s\n", d, k); else printf("%s FINITE\n", d); } }

// Which learned cuts does each known cycle break? Rules as in lcbal.c, applied to the cycle itself (any size up to 160 cards).
// stdin: "P/Q ..." per line. stdout: size m0 J0 J0LEAD JSEQ JRUN JCC CC2 tricks start   (1 = the cut loses the cycle)
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#define M 512
static int pen(char c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
static int ct(char c) { return c != '-' && c; }
typedef struct { char c[M]; int n; } H;
static int tailok(const H *h) { int i = h->n - 1; while (i >= 0 && h->c[i] == '-') i--; return i >= 0 && h->n - 1 - i == pen(h->c[i]); }
static int pat(const char *s, int n, int from) { for (int i = from < 0 ? 0 : from; i + 7 <= n; i++) if (!ct(s[i]) && !ct(s[i+1]) && ct(s[i+2]) && ct(s[i+3]) && !ct(s[i+4]) && ct(s[i+5]) && ct(s[i+6])) return 1; return 0; }
int main(void) { static char ln[4096]; while (fgets(ln, sizeof ln, stdin)) { char *e = strpbrk(ln, " \n\t"); if (e) *e = 0; char *sl = strchr(ln, '/'); if (!sl) continue; *sl = 0;
    H h[2]; strcpy(h[0].c, ln); h[0].n = strlen(ln); strcpy(h[1].c, sl + 1); h[1].n = strlen(sl + 1); int N = h[0].n + h[1].n; if (N > 200) continue; H s0 = h[0], s1 = h[1]; int p = 0, T = 0, m0 = 999, j0 = 0, jl = 0, cc = 0, bad = 0; char best[M * 2] = "", cur[M * 2]; int bm = 999;
    do { int m = h[0].n < h[1].n ? h[0].n : h[1].n; if (m < m0) m0 = m;
        if (h[p^1].n == m && h[p].n > m && m <= bm && tailok(&h[p]) && tailok(&h[p^1])) { sprintf(cur, "%s/%s", h[p].c, h[p^1].c); if (m < bm || strcmp(cur, best) < 0) strcpy(best, cur); bm = m; }
        char pile[M]; int np = 0, q = p, need = 0, last = -1, i[2] = {0, 0}, courts = 0; char lc = 0; int paid = 0;
        while (1) { if (i[q] >= h[q].n) { bad = 1; break; } char c = h[q].c[i[q]++]; pile[np++] = c;
            if (c != '-') { if (last >= 0 && paid == 0 && lc == 'J') { j0 = 1; if (courts == 1) jl = 1; } courts++; lc = c; paid = 0; need = pen(c); last = q; q ^= 1; }
            else if (last >= 0) { paid++; if (--need == 0) break; } else q ^= 1; }
        if (bad) break; int w = last; for (int x = 0; x < 2; x++) { memmove(h[x].c, h[x].c + i[x], h[x].n - i[x]); h[x].n -= i[x]; }
        int n0 = h[w].n; memcpy(h[w].c + n0, pile, np); h[w].n += np; h[0].c[h[0].n] = h[1].c[h[1].n] = 0; if (pat(h[w].c, h[w].n, n0 - 6)) cc = 1; p = w; T++;
    } while (T < 100000 && !(p == 0 ? !strcmp(h[0].c, s0.c) && !strcmp(h[1].c, s1.c) : !strcmp(h[1].c, s0.c) && !strcmp(h[0].c, s1.c)));
    if (bad || T >= 100000) { printf("BAD %s/%s\n", s0.c, s1.c); continue; }
    if (bm != m0) { printf("%d %d NOSTART %s/%s\n", N, m0, s0.c, s1.c); continue; }
    char *b = strchr(best, '/'); int L = b - best, js = 0, jr = 0, jc = 0; for (int k = 0; best[k]; k++) if (best[k] == 'J' && ct(best[k+1]) && best[k+1] != '/') js = 1;
    int a = L - 1; while (best[a] == '-') a--; for (int k = 0; k < a; k++) if (best[k] == 'J') { int r = 0; while (k + 1 + r < a && best[k+1+r] == '-') r++; if (r % 3 != 2) jr = 1; if (r == 2 && k + 4 < L && ct(best[k+3]) && ct(best[k+4])) jc = 1; }
    if (pat(best, L, 0)) cc = 1; printf("%d %d %d %d %d %d %d %d %d %s\n", N, m0, j0, jl, js, jr, jc, cc, T, best); } }

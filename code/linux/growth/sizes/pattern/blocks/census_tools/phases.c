/* Phase study: for every full-pack cycle of one bank file, play one period from its key, find the free courts (never
   win a trick in the period), and at every trick boundary write the court word (leader's hand / other hand, free = '*').
   Print "n key canon_index | indices of the known patterns seen as phase words" for cycles whose phases show >= 1 known
   pattern; stderr: totals. Usage: phases PATTERNS.txt BANKFILE.gz > out */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define CAP 256
#define MAXP 400
static char pat[MAXP][40]; static int np;
static int cmpstr(const void *a, const void *b) { return strcmp((const char *)a, (const char *)b); }
static int find(const char *w) { char (*r)[40] = bsearch(w, pat, np, 40, cmpstr); return r ? (int)(r - pat) : -1; }
static inline int pen(char c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
typedef struct { unsigned char c[CAP]; int h, n; } Q;           /* card ids */
static char rk[CAP];
static void push(Q *q, unsigned char x) { q->c[(q->h + q->n++) % CAP] = x; }
static unsigned char pop(Q *q) { unsigned char x = q->c[q->h]; q->h = (q->h + 1) % CAP; q->n--; return x; }
static int trick(Q h[2], int *p, int *win) {   /* returns 0 ok, 1 game ended; *win = id of the winning court or -1 */
    unsigned char pile[CAP]; int n = 0, battle = 0, tp = 1, q = *p, last = -1;
    while (tp > 0) {
        if (!h[q].n) return 1;
        unsigned char c = pop(&h[q]); pile[n++] = c;
        if (rk[c] == '-') { if (battle) tp--; else q ^= 1; }
        else { battle = 1; tp = pen(rk[c]); last = c; q ^= 1; }
    }
    q ^= 1; for (int k = 0; k < n; k++) push(&h[q], pile[k]); *p = q; *win = last; return 0;
}
static int same(Q a[2], Q b[2]) {
    for (int s = 0; s < 2; s++) { if (a[s].n != b[s].n) return 0;
        for (int i = 0; i < a[s].n; i++) if (a[s].c[(a[s].h + i) % CAP] != b[s].c[(b[s].h + i) % CAP]) return 0; }
    return 1;
}
int main(int argc, char **argv) {
    FILE *f = fopen(argv[1], "r"); char line[512];
    while (fgets(line, sizeof line, f)) { if (line[0] == '#') continue; line[strcspn(line, "\t\r\n ")] = 0; if (*line) strcpy(pat[np++], line); }
    qsort(pat, np, 40, cmpstr);
    char cmd[600]; snprintf(cmd, sizeof cmd, "zcat %s", argv[2]); FILE *z = popen(cmd, "r");
    long cyc = 0, withp = 0, multi = 0, bad = 0;
    while (fgets(line, sizeof line, z)) {
        char key[200], pack[40]; int n; if (sscanf(line, "%199s %39s %d", key, pack, &n) != 3) continue;
        if (strcmp(pack, "AAAAJJJJKKKKQQQQ") || n > 52) continue;
        cyc++;
        char *sl = strchr(key, '/'); int la = sl - key, lb = strlen(sl + 1);
        Q h0[2]; h0[0].h = h0[0].n = h0[1].h = h0[1].n = 0;
        for (int i = 0; i < la; i++) { rk[i] = key[i]; push(&h0[0], i); }
        for (int i = 0; i < lb; i++) { rk[la + i] = sl[1 + i]; push(&h0[1], la + i); }
        /* pass 1: period and winners; key position = player 0 to move */
        Q h[2] = {h0[0], h0[1]}; int p = 0, won[CAP] = {0}, T = 0, ok = 0;
        while (T < 200000) { int w; if (trick(h, &p, &w)) break; T++; if (w >= 0) won[w] = 1;
            if (p == 0 && same(h, h0)) { ok = 1; break; } }
        if (!ok) { bad++; continue; }
        /* pass 2: words at every boundary */
        h[0] = h0[0]; h[1] = h0[1]; p = 0; int seen[MAXP] = {0}, ns = 0, canon = -1; char best[200] = "";
        for (int t = 0; t < T; t++) {
            char w[80]; int k = 0;
            for (int s = 0; s < 2; s++) { Q *q = &h[s ? p ^ 1 : p];
                for (int i = 0; i < q->n; i++) { unsigned char c = q->c[(q->h + i) % CAP]; if (rk[c] != '-') w[k++] = won[c] ? rk[c] : '*'; }
                if (!s) w[k++] = '/'; }
            w[k] = 0;
            /* canonical word = word of the smallest full skeleton (as fill_new.skel_of) */
            char sk[200]; int m = 0;
            for (int s = 0; s < 2; s++) { Q *q = &h[s ? p ^ 1 : p];
                for (int i = 0; i < q->n; i++) { unsigned char c = q->c[(q->h + i) % CAP]; sk[m++] = rk[c] == '-' ? '-' : won[c] ? rk[c] : '*'; }
                if (!s) sk[m++] = '/'; }
            sk[m] = 0;
            int id = find(w);
            if (!best[0] || strcmp(sk, best) < 0) { strcpy(best, sk); canon = id; }
            if (id >= 0 && !seen[id]) { seen[id] = 1; ns++; }
            int ww; trick(h, &p, &ww);
        }
        if (ns) { withp++; if (ns > 1) multi++;
            printf("%d %s %d |", n, key, canon); for (int i = 0; i < np; i++) if (seen[i]) printf(" %d", i); putchar('\n'); }
    }
    fprintf(stderr, "%s: full-pack cycles %ld, period not found %ld, with a known phase word %ld, with 2+ known words %ld\n", argv[2], cyc, bad, withp, multi);
    printf("#PATS"); for (int i = 0; i < np; i++) printf(" %s", pat[i]); putchar('\n');
    return 0;
}

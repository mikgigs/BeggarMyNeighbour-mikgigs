/* lap: segment map g. lap(s): register "J-", tape hand = s + sentinel, tape leads; play tricks until the register is
   exactly "J-" with the tape to lead. Valid iff the tape read exactly s (all of it, nothing beyond) and no hand ran out.
   g(s) = "-" + (piles won by the tape, concatenated) minus its last "-".
   Mode 1: check against lap_rules (chunk -> g) of the bank. Mode 2: random segments of a composition: validity, orbits. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int pen(int c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
typedef struct { char c[256]; int h, n; } Q;
static int pop(Q *q) { if (!q->n) return 0; int x = q->c[q->h]; q->h = (q->h + 1) & 255; q->n--; return x; }
static void push(Q *q, int x) { q->c[(q->h + q->n) & 255] = x; q->n++; }
/* returns length of g written into out, -1 invalid */
static int lap(const char *s, char *out) {
    int L = strlen(s); Q R = {0}, T = {0}; push(&R, 'J'); push(&R, '-'); for (int i = 0; i < L; i++) push(&T, s[i]); push(&T, 'X');   /* X sentinel */
    int p = 1, read = 0, ol = 0, tricks = 0; char wr[512]; int wl = 0;   /* p: 0 register, 1 tape */
    for (;;) { char pile[256]; int np = 0, battle = 0, to = 1;
        while (to > 0) { Q *h = p ? &T : &R; if (!h->n) return -1; int c = pop(h); if (c == 'X') return -1; if (p) read++; pile[np++] = c;
            if (c == '-') { if (battle) to--; else p ^= 1; } else { battle = 1; to = pen(c); p ^= 1; } }
        int w = p ^ 1; Q *wh = w ? &T : &R; for (int i = 0; i < np; i++) push(wh, pile[i]); if (w == 1) { memcpy(wr + wl, pile, np); wl += np; }
        p = w; tricks++; if (tricks > 10000) return -1;
        if (p == 1 && R.n == 2 && R.c[R.h] == 'J' && R.c[(R.h + 1) & 255] == '-') break; }
    if (read != L) return -1;
    if (wl < 2 || wr[wl - 1] != '-') return -1;
    out[0] = '-'; memcpy(out + 1, wr, wl - 1); out[wl] = 0; return wl; }
int main(int argc, char **argv) {
    if (!strcmp(argv[1], "check")) { FILE *f = fopen(argv[2], "r"); char line[1024]; long n = 0, ok = 0, bad = 0;
        while (fgets(line, 1024, f)) { char a[512], b[512]; if (sscanf(line, "%511s %511s", a, b) != 2) continue; char o[512], g2[512]; int k = 0;
            for (char *x = b; *x; x++) if (*x != '+') g2[k++] = *x; g2[k] = 0; char gg[512]; gg[0] = '-'; memcpy(gg + 1, g2, k - 1); gg[k] = 0;
            n++; if (lap(a, o) > 0 && !strcmp(o, gg)) ok++; else bad++; }
        printf("rules %ld: lap simulator agrees %ld, differs %ld\n", n, ok, bad); return 0; }
    /* random: argv[2..5] = blanks Q K A, argv[6] = samples */
    int b = atoi(argv[2]), q = atoi(argv[3]), k = atoi(argv[4]), a = atoi(argv[5]); long S = atol(argv[6]); unsigned long long r = 12345;
    long valid = 0, periodic = 0; long plen[8] = {0};
    for (long t = 0; t < S; t++) { char s[256]; int L = 0; for (int i = 0; i < b; i++) s[L++] = '-'; for (int i = 0; i < q; i++) s[L++] = 'Q'; for (int i = 0; i < k; i++) s[L++] = 'K'; for (int i = 0; i < a; i++) s[L++] = 'A';
        for (int i = L - 1; i > 0; i--) { r ^= r << 13; r ^= r >> 7; r ^= r << 17; int j = r % (i + 1); char x = s[i]; s[i] = s[j]; s[j] = x; } s[L++] = 'J'; s[L] = 0;
        char x[256], y[256]; if (lap(s, x) < 0) continue; valid++;
        int per = 0; strcpy(y, x); for (int it = 1; it <= 1000; it++) { if (!strcmp(y, s)) { per = it; break; } char z[256]; if (lap(y, z) < 0) break; strcpy(y, z); }
        if (per) { periodic++; plen[per <= 6 ? per : 7]++; } }
    printf("composition -%d Q%d K%d A%d: samples %ld, valid %ld (%.2f%%), periodic %ld (%.4f%%) | period 1..6,7+:", b, q, k, a, S, valid, 100.0 * valid / S, periodic, 100.0 * periodic / S);
    for (int i = 1; i < 8; i++) printf(" %ld", plen[i]); printf("\n"); return 0; }

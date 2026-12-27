/* lazyshape: periodic segments without enumerating shapes.
   Phase 1 (lazyshape find N PMAX): for p = 1..PMAX, all shapes (cards '-', 'C' = Q/K/A, 'J'; blanks <= N-18, courts <= 12,
     then J) with a closed walk of exactly p laps in the shape graph. p symbolic laps run chained (lap i reads lap i-1's
     output, lap 1 reads the shape, revealed lazily; lap p's output must equal the shape: forced where it runs ahead,
     pruned on mismatch). Rank branches: a court paid with k >= 2 blanks ends the trick iff pen = k; both outcomes are
     followed when its allowed ranks permit (conditions per lap). Prints "p shape" (duplicates possible).
     Any periodic segment's shape lies on such a walk with p = its shape period.
   Phase 2 (lazyshape fill N LMAX < shapes): every filling (Q/K/A <= 4 each) of each shape: play real laps (lapcore.h)
     up to LMAX laps; prints "P segment" for each segment that returns (P = its period). */
#include "lapcore.h"
#include <time.h>
/* 2026-12-10: live progress: per period count a cheap pre-pass counts the work units (tree down to SPLITD,
   every unit skipped), then the real pass prints a timestamped line to stderr every 60 s: unit index / total, leaves, walks. */
#define MK 8
#define SL 96
typedef struct { char c; unsigned char o; } Cd;          /* o = input position (courts), 254 register J, 255 register blank */
typedef struct { Cd c[128]; unsigned char h, n; } Qu;
typedef struct { Qu R; char p, battle, done, jread, pend; signed char co; char k, to; Cd pile[SL]; unsigned char np, inpos; char out[SL]; unsigned char outlen; short tricks; unsigned char m[SL]; } Lap;
typedef struct { Lap L[MK]; char s[SL]; unsigned char sl; char send; unsigned char bl, cc, maxlag, assigned; } St;
static int SPLITD = 1000, NW = 1, WID = 0; static long unit;
static int LAGMAX = 1000; static int K, BMAX; static long leaves, found; static int COUNTONLY; static long UTOT, tickc; static time_t tlast, tstart;
static void tick(void) { if (++tickc & 0xFFFF) return; time_t t = time(NULL); if (t - tlast < 60) return; tlast = t;
    char b[32]; strftime(b, sizeof b, "%m-%d %H:%M:%S", localtime(&t)); fprintf(stderr, "%s [w%d/%d] p=%d: unit %ld/%ld (%.2f%%), leaves %ld, walks %ld, %ld s\n", b, WID, NW, K, unit, UTOT, UTOT ? 100.0 * unit / UTOT : 0.0, leaves, found, (long)(t - tstart)); fflush(stderr); }
static Cd popq(Qu *q) { Cd x = q->c[q->h & 127]; q->h++; q->n--; return x; }
static void pushq(Qu *q, Cd x) { q->c[(q->h + q->n) & 127] = x; q->n++; }
static int inlen(St *st, int i) { return i == 0 ? st->sl : st->L[i - 1].outlen; }
static char incard(St *st, int i, int j) { return i == 0 ? st->s[j] : st->L[i - 1].out[j]; }
static const unsigned char PENBIT[5] = {0, 0, 1, 2, 4}, GT[5] = {7, 7, 6, 4, 0};
/* trick over: 1 continue, 2 lap done, -1 invalid */
static int endtrick(Lap *L) {
    int w = L->p ^ 1;
    if (w == 0) { if (L->R.n + L->np > 120) return -1; for (int t = 0; t < L->np; t++) pushq(&L->R, L->pile[t]); }
    else { if (L->outlen + L->np >= SL) return -1; for (int t = 0; t < L->np; t++) L->out[L->outlen++] = L->pile[t].c; }
    L->p = w; L->np = 0; L->battle = 0; L->to = 1; L->co = -1; L->k = 0; if (++L->tricks > 300) return -1;
    if (L->p == 1 && L->R.n == 2 && L->R.c[L->R.h & 127].c == 'J' && L->R.c[(L->R.h + 1) & 127].c == '-') {
        if (!L->jread) return -1;
        if (L->outlen < 2 || L->out[L->outlen - 1] != '-') return -1;
        L->outlen--; L->done = 1;
        if (L->outlen != L->inpos) return -1;
        if (L->out[L->outlen - 1] != 'J') return -1;
        return 2; }
    return 1; }
/* one card: 1 progressed, 0 blocked, -1 invalid, 2 done, 3 rank branch pending */
static int step(St *st, int i) {
    Lap *L = &st->L[i]; if (L->done) return 2;
    Cd c;
    if (L->p == 0) { if (!L->R.n) return -1; c = popq(&L->R); }
    else { if (L->jread) return -1; if (L->inpos >= inlen(st, i)) return 0; c.c = incard(st, i, L->inpos); c.o = L->inpos; L->inpos++; if (c.c == 'J') L->jread = 1; }
    if (L->np >= SL) return -1; L->pile[L->np++] = c;
    if (c.c == '-') {
        if (!L->battle) { L->p ^= 1; return 1; }
        if (L->co < 0) return endtrick(L);
        L->k++; if (L->k < 2) return 1;
        unsigned char endm = L->m[(int)L->co] & PENBIT[(int)L->k], cont = L->m[(int)L->co] & GT[(int)L->k];
        if (endm && cont) { L->pend = 1; return 3; }
        if (endm) { L->m[(int)L->co] = endm; return endtrick(L); }
        if (cont) { L->m[(int)L->co] = cont; return 1; }
        return -1; }
    L->battle = 1; L->k = 0; L->p ^= 1; L->co = c.c == 'C' ? (signed char)c.o : -1; return 1; }
static void addcard(St *st, char c) { st->s[st->sl++] = c; if (c == '-') st->bl++; else if (c == 'C') st->cc++; else st->send = 1; }
static int budget_ok(St *st, char c) { return c == '-' ? st->bl < BMAX : c == 'C' ? st->cc < 12 : 1; }
/* dead-state memo: 128-bit hashes of states (at guessing points) whose subtree found nothing */
static unsigned long long *DH; static long DCAP, dn, dhits; static int MEMO = 1;
static unsigned char kb[8192]; static int kl;
static void kput(int x) { kb[kl++] = (unsigned char)x; }
static void statekey(St *st, unsigned long long *h1, unsigned long long *h2) {
    kl = 0; kput(st->bl); kput(st->cc);
    for (int i = 0; i < K; i++) { Lap *L = &st->L[i];
        kput(L->done); kput(L->jread); kput(L->p); kput(L->battle); kput(L->k); kput(L->co < 0 ? 255 : L->m[(int)L->co]);
        kput(L->outlen - L->inpos + 128); kput(L->outlen ? L->out[L->outlen - 1] : 0);
        kput(L->np); for (int t = 0; t < L->np; t++) { Cd c = L->pile[t]; kput(c.c); kput(c.c == 'C' ? L->m[c.o] : 0); }
        kput(L->R.n); for (int t = 0; t < L->R.n; t++) { Cd c = L->R.c[(L->R.h + t) & 127]; kput(c.c); kput(c.c == 'C' ? L->m[c.o] : 0); }
        /* unread input window of lap i+1 (or, for the last lap, the part of s its output has not reached) */
        if (i < K - 1) { Lap *N2 = &st->L[i + 1]; kput(L->outlen - N2->inpos + 128); for (int j = N2->inpos; j < L->outlen; j++) kput(L->out[j]); }
        else { kput(st->sl - L->outlen + 128); for (int j = L->outlen; j < st->sl; j++) kput(st->s[j]); } }
    unsigned long long a = 1469598103934665603ULL, b = 0x9E3779B97F4A7C15ULL;
    for (int t = 0; t < kl; t++) { a = (a ^ kb[t]) * 1099511628211ULL; b = (b ^ kb[t]) * 0xff51afd7ed558ccdULL; b ^= b >> 29; }
    *h1 = a | 1; *h2 = b; }
static int dlook(unsigned long long h1, unsigned long long h2) { long i = (h1 ^ (h2 >> 7)) & (DCAP - 1); while (DH[2 * i]) { if (DH[2 * i] == h1 && DH[2 * i + 1] == h2) return 1; i = (i + 1) & (DCAP - 1); } return 0; }
static void dins(unsigned long long h1, unsigned long long h2) { if (dn > DCAP * 3 / 4) return; long i = (h1 ^ (h2 >> 7)) & (DCAP - 1); while (DH[2 * i]) i = (i + 1) & (DCAP - 1); DH[2 * i] = h1; DH[2 * i + 1] = h2; dn++; }
static long dfs(St *st) {
    long got0 = found;
    for (;;) { tick();
        Lap *Z = &st->L[K - 1];
        for (int j = 0; j < Z->outlen; j++) {
            if (j < st->sl) { if (Z->out[j] != st->s[j]) { leaves++; return found - got0; } }
            else { if (st->send) { leaves++; return found - got0; } char c = Z->out[j]; if (!budget_ok(st, c)) { leaves++; return found - got0; } addcard(st, c); }
            if (Z->out[j] == 'J') break; }
        int progressed = 0, alldone = 1;
        for (int i = 0; i < K; i++) { int r;
            for (;;) { r = step(st, i);
                if (r == 1) { progressed = 1; continue; }
                if (r == 3) {   /* branch: copy ends the trick, this state continues */
                    Lap *L = &st->L[i]; int o = L->co, k = L->k; L->pend = 0;
                    St *t = malloc(sizeof(St)); *t = *st; Lap *T = &t->L[i]; T->m[o] &= PENBIT[k]; int rr = endtrick(T); if (rr != -1) dfs(t); else leaves++; free(t);
                    L->m[o] &= GT[k]; progressed = 1; continue; }
                break; }
            if (r == -1) { leaves++; return found - got0; }
            if (r != 2) alldone = 0; }
        if (alldone) { leaves++; if (Z->outlen == st->sl && st->send && !memcmp(Z->out, st->s, st->sl)) { found++; st->s[st->sl] = 0; printf("%d %s %d\n", K, st->s, st->maxlag); } return found - got0; }
        if (progressed) continue;
        if (st->send) { leaves++; return found - got0; }
        { int lag = st->sl - Z->outlen; if (lag > st->maxlag) st->maxlag = lag; if (lag > LAGMAX) { leaves++; return 0; } }
        if (NW > 1 && !st->assigned && st->sl >= SPLITD) { st->assigned = 1; long id = unit++; if (COUNTONLY || id % NW != WID) { leaves++; return found - got0; } }
        unsigned long long h1 = 0, h2 = 0; if (MEMO) { statekey(st, &h1, &h2); if (dlook(h1, h2)) { dhits++; return 0; } }
        long before = found;
        const char opts[3] = {'-', 'C', 'J'};
        for (int o = 0; o < 3; o++) { if (!budget_ok(st, opts[o])) continue; St *t = malloc(sizeof(St)); *t = *st; addcard(t, opts[o]); dfs(t); free(t); }
        if (MEMO && found == before) dins(h1, h2);
        return found - got0; } }
static int find(int N, int PMAX) {
    BMAX = N - 18; MEMO = getenv("MEMO") ? 1 : 0; if (getenv("LAGMAX")) LAGMAX = atoi(getenv("LAGMAX")); if (getenv("NW")) { NW = atoi(getenv("NW")); WID = atoi(getenv("WID")); SPLITD = getenv("SPLITD") ? atoi(getenv("SPLITD")) : 10; } DCAP = 1L << (getenv("MEMOBITS") ? atoi(getenv("MEMOBITS")) : 24); DH = calloc(2 * DCAP, 8);
    for (K = 1; K <= PMAX; K++) { St *st = calloc(1, sizeof(St)); leaves = found = 0; unit = 0; memset(DH, 0, 16 * DCAP); dn = dhits = 0;
        for (int i = 0; i < K; i++) { Lap *L = &st->L[i]; pushq(&L->R, (Cd){'J', 254}); pushq(&L->R, (Cd){'-', 255}); L->p = 1; L->to = 1; L->co = -1; L->out[0] = '-'; L->outlen = 1; memset(L->m, 7, SL); }
        if (NW > 1) { St *c0 = malloc(sizeof(St)); *c0 = *st; COUNTONLY = 1; time_t t0 = time(NULL); dfs(c0); free(c0); COUNTONLY = 0; UTOT = unit;
            fprintf(stderr, "[w%d/%d] p=%d: %ld units (pre-pass %ld s)\n", WID, NW, K, UTOT, (long)(time(NULL) - t0)); fflush(stderr); unit = 0; leaves = found = 0; memset(DH, 0, 16 * DCAP); dn = dhits = 0; }
        tstart = tlast = time(NULL);
        dfs(st); free(st); fprintf(stderr, "[w%d/%d units %ld] N=%d p=%d: leaves %ld, closed walks %ld\n", WID, NW, unit, N, K, leaves, found); fflush(stdout); }
    return 0; }
/* ---- phase 2 ---- */
static char seg[SL + 1]; static int pos[SL], npos, LMAX; static long nfill, nper;
static void tryfill(int i, int q, int k, int a) {
    if (i == npos) { nfill++; char cur[SL + 1], nx[SL + 1]; strcpy(cur, seg);
        for (int P = 1; P <= LMAX; P++) { if (lap(cur, nx) < 0) return; if (!strcmp(nx, seg)) { nper++; printf("%d %s\n", P, seg); return; } strcpy(cur, nx); }
        return; }
    if (q < 4) { seg[pos[i]] = 'Q'; tryfill(i + 1, q + 1, k, a); }
    if (k < 4) { seg[pos[i]] = 'K'; tryfill(i + 1, q, k + 1, a); }
    if (a < 4) { seg[pos[i]] = 'A'; tryfill(i + 1, q, k, a + 1); } }
static int fill(int lmax) {
    LMAX = lmax; char line[512], sh[SL + 1]; long nsh = 0;
    while (fgets(line, sizeof line, stdin)) { int p; if (sscanf(line, "%d %96s", &p, sh) != 2) continue; nsh++; strcpy(seg, sh); npos = 0;
        for (int i = 0; seg[i]; i++) if (seg[i] == 'C') pos[npos++] = i; tryfill(0, 0, 0, 0); }
    fprintf(stderr, "shapes %ld, fillings %ld, periodic segments %ld\n", nsh, nfill, nper); return 0; }
int main(int argc, char **argv) {
    if (argc >= 4 && !strcmp(argv[1], "find")) return find(atoi(argv[2]), atoi(argv[3]));
    if (argc >= 4 && !strcmp(argv[1], "fill")) return fill(atoi(argv[3]));
    fprintf(stderr, "usage: lazyshape find N PMAX | lazyshape fill N LMAX < shapes\n"); return 1; }

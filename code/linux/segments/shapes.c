/* shapes: the lap map g on rank-blind shapes (cards '-', 'C' = one of Q/K/A, 'J'), with rank CONDITIONS.
   A lap played on a shape is deterministic except where a court C is paid with blanks: after k >= 2 blanks the trick
   ends iff pen(C) == k. The symbolic lap branches there, recording for that court (by its position in the segment)
   the allowed ranks (bitmask Q=1, K=2, A=4). Each branch (= edge) gives: next shape, the card permutation, conditions.
   A segment s = shape + filling follows exactly one edge (the one whose conditions its filling meets).
   g^K(s) = s  <=>  a closed walk of K edges from shape(s) back to it, whose conditions (pulled back to the start
   positions through the permutations) the filling meets, and the filling is constant on the cycles of the composed
   permutation.  Counting fillings over all closed walks = number of segments with g^K(s)=s (each segment follows one walk).

   shapes check FILE      : every segment: its edge; does symbolic play = real lap (lapcore.h)? exactly one edge?
   shapes census N KMAX   : all shapes (blanks <= N-18, courts <= 12, then J); count segments with g^K(s)=s, K<=KMAX
                            (each of Q/K/A <= 4). Env OUT=file: write them as "K segment". */
#include "lapcore.h"
#include <stdint.h>
typedef struct { char c; short o; } Cd;
typedef struct { Cd c[256]; int h, n; } Qd;
static Cd popd(Qd *q) { Cd x = q->c[q->h]; q->h = (q->h + 1) & 255; q->n--; return x; }
static void pushd(Qd *q, Cd x) { q->c[(q->h + q->n) & 255] = x; q->n++; }
#define ML 64
typedef struct { Qd R, T; Cd wr[400]; int wl, p, read, tr; Cd pile[256]; int np, battle, to, co, k; unsigned char m[ML]; } PS;
typedef struct { char out[ML + 1]; short src[ML + 1]; unsigned char m[ML]; int L; } Edge;
static Edge *EB; static int nEB, capEB; static int curL; static long ndep;   /* edges of the current shape */
static void emit(PS *st) {
    if (st->read != curL || st->wl < 2 || st->wr[st->wl - 1].c != '-' || st->wl != curL) return;
    if (nEB == capEB) { capEB = capEB ? capEB * 2 : 64; EB = realloc(EB, capEB * sizeof(Edge)); }
    Edge *e = &EB[nEB++]; e->L = curL; e->out[0] = '-'; e->src[0] = -3;
    for (int i = 0; i < st->wl - 1; i++) { e->out[i + 1] = st->wr[i].c; e->src[i + 1] = st->wr[i].o; } e->out[st->wl] = 0; memcpy(e->m, st->m, ML); }
static const unsigned char PENBIT[5] = {0, 0, 1, 2, 4}, GT[5] = {7, 7, 6, 4, 0};
static void run(PS *st) {
    for (;;) {
        /* trick in progress: play one card */
        Qd *h = st->p ? &st->T : &st->R; if (!h->n) return; Cd c = popd(h); if (st->p) st->read++; if (st->np >= 255) return; st->pile[st->np++] = c;
        if (c.c == '-') {
            if (!st->battle) st->p ^= 1;
            else if (st->co < 0) st->to = 0;                 /* blank after a J: trick over */
            else { st->k++; int k = st->k, o = st->co;
                if (k >= 2) { unsigned char endm = st->m[o] & PENBIT[k], cont = st->m[o] & GT[k]; ndep++;
                    if (endm && cont) { PS *b = malloc(sizeof(PS)); *b = *st; b->m[o] = endm; b->to = 0; /* finish this branch below */
                        /* finish trick for b then continue */
                        { PS *x = b; int w = x->p ^ 1; if (w) { for (int i = 0; i < x->np; i++) x->wr[x->wl++] = x->pile[i]; } else { for (int i = 0; i < x->np; i++) pushd(&x->R, x->pile[i]); }
                          x->p = w; x->np = 0; x->battle = 0; x->to = 1; x->co = -1; x->k = 0; x->tr++;
                          if (!(x->R.n > 200 || x->tr > 2000 || x->wl > 390)) {
                              if (x->p == 1 && x->R.n == 2 && x->R.c[x->R.h].c == 'J' && x->R.c[(x->R.h + 1) & 255].c == '-') emit(x); else run(x); } }
                        free(b); st->m[o] = cont; }
                    else if (endm) { st->m[o] = endm; st->to = 0; }
                    else if (cont) st->m[o] = cont;
                    else return; } } }
        else if (c.c == 'C') { st->battle = 1; st->co = c.o; st->k = 0; st->to = 1; st->p ^= 1; }
        else { st->battle = 1; st->co = -1; st->k = 0; st->to = 1; st->p ^= 1; }
        if (st->to > 0) continue;
        int w = st->p ^ 1; if (w) { for (int i = 0; i < st->np; i++) st->wr[st->wl++] = st->pile[i]; } else { for (int i = 0; i < st->np; i++) pushd(&st->R, st->pile[i]); }
        st->p = w; st->np = 0; st->battle = 0; st->to = 1; st->co = -1; st->k = 0; st->tr++;
        if (st->R.n > 200 || st->tr > 2000 || st->wl > 390) return;
        if (st->p == 1 && st->R.n == 2 && st->R.c[st->R.h].c == 'J' && st->R.c[(st->R.h + 1) & 255].c == '-') { emit(st); return; } } }
/* all edges of shape x (length L) into EB */
static PS gst;
static void edges(const char *x, int L) {
    nEB = 0; curL = L; PS *st = &gst; memset(st, 0, sizeof(PS)); pushd(&st->R, (Cd){'J', -1}); pushd(&st->R, (Cd){'-', -2});
    for (int i = 0; i < L; i++) pushd(&st->T, (Cd){x[i], i}); st->p = 1; st->to = 1; st->co = -1; memset(st->m, 7, ML); run(st); }
static void toshape(const char *s, char *sh) { int i; for (i = 0; s[i]; i++) sh[i] = (s[i] == 'Q' || s[i] == 'K' || s[i] == 'A') ? 'C' : s[i]; sh[i] = 0; }
static int rbit(char c) { return c == 'Q' ? 1 : c == 'K' ? 2 : c == 'A' ? 4 : 7; }
static int okseg(const char *x, int L) { for (int i = 0; i < L - 1; i++) if (x[i] == 'J') return 0; return x[L - 1] == 'J'; }

static int check(const char *fn) {
    FILE *f = fopen(fn, "r"); if (!f) return 1; char line[2048], s[600], sh[600], real[600];
    long n = 0, one = 0, none = 0, many = 0, agree = 0, dis = 0, nedge = 0;
    while (fgets(line, sizeof line, f)) { if (sscanf(line, "%599s", s) != 1 || s[0] == '#') continue; int L = strlen(s); if (L > ML) continue; n++; toshape(s, sh);
        edges(sh, L); nedge += nEB; int hit = -1, nh = 0;
        for (int e = 0; e < nEB; e++) { int ok = 1; for (int i = 0; i < L; i++) if (sh[i] == 'C' && !(EB[e].m[i] & rbit(s[i]))) { ok = 0; break; } if (ok) { hit = e; nh++; } }
        if (nh == 0) { none++; if (none <= 3) printf("no edge: %s\n", s); continue; } if (nh > 1) { many++; continue; } one++;
        char pred[600]; Edge *e = &EB[hit]; for (int j = 0; j < L; j++) pred[j] = e->src[j] >= 0 ? s[e->src[j]] : e->src[j] == -1 ? 'J' : '-'; pred[L] = 0;
        int rl = lap(s, real); if (rl == L && !strcmp(pred, real)) agree++; else { dis++; if (dis <= 5) printf("DISAGREE %s: symbolic %s real %s\n", s, pred, rl < 0 ? "(invalid)" : real); } }
    printf("%s: %ld segments (%ld edges of their shapes); exactly one edge %ld, none %ld, several %ld; symbolic = real lap %ld, disagree %ld\n", fn, n, nedge, one, none, many, agree, dis); return 0; }

/* ---- census ---- */
#define HB 24
static uint64_t *hk; static int *hv;
typedef struct { int to; signed char fwd[ML]; unsigned char m[ML]; } E;   /* fwd[i] = output position of the court at input position i */
typedef struct { uint64_t key; int e0, ne; unsigned char L; } Sh;
static Sh *S; static int nsh, capsh; static E *EA; static long nE, capE; static char **nxt;
static uint64_t enc(const char *x, int L) { uint64_t k = L; for (int i = 0; i < L; i++) k = k * 3 + (x[i] == '-' ? 0 : x[i] == 'C' ? 1 : 2); return k; }
static int hget(uint64_t k) { uint64_t h = (k * 0x9E3779B97F4A7C15ULL) >> (64 - HB); while (hk[h]) { if (hk[h] == k) return hv[h]; h = (h + 1) & ((1 << HB) - 1); } return -1; }
static void hput(uint64_t k, int v) { uint64_t h = (k * 0x9E3779B97F4A7C15ULL) >> (64 - HB); while (hk[h]) h = (h + 1) & ((1 << HB) - 1); hk[h] = k; hv[h] = v; }
static int BMAX; static long tried, nvalid;
static void addshape(const char *x, int L) {
    tried++; edges(x, L); int ne = 0;
    for (int e = 0; e < nEB; e++) if (okseg(EB[e].out, L)) ne++;
    if (!ne) return; nvalid++;
    if (nsh == capsh) { capsh = capsh ? capsh * 2 : 1 << 16; S = realloc(S, capsh * sizeof(Sh)); }
    Sh *z = &S[nsh]; z->key = enc(x, L); z->L = L; z->e0 = nE; z->ne = 0;
    for (int e = 0; e < nEB; e++) { if (!okseg(EB[e].out, L)) continue;
        if (nE == capE) { capE = capE ? capE * 2 : 1 << 16; EA = realloc(EA, capE * sizeof(E)); nxt = realloc(nxt, capE * sizeof(char *)); }
        E *a = &EA[nE]; for (int i = 0; i < L; i++) a->fwd[i] = -1; for (int j = 0; j < L; j++) if (EB[e].out[j] == 'C') a->fwd[EB[e].src[j]] = j;
        memcpy(a->m, EB[e].m, ML); nxt[nE] = strdup(EB[e].out); nE++; z->ne++; }
    hput(z->key, nsh); nsh++; }
static void gen(char *x, int pos, int b, int c) {
    x[pos] = 'J'; x[pos + 1] = 0; addshape(x, pos + 1);
    if (b < BMAX) { x[pos] = '-'; gen(x, pos + 1, b + 1, c); }
    if (c < 12) { x[pos] = 'C'; gen(x, pos + 1, b, c + 1); } }
static FILE *OUTF; static long cnt[16], walks[16];
static int cyc[ML][ML], ncyc, cl[ML]; static unsigned char cm[ML];
static char segbuf[ML + 1];
static void fill(int ci, int q, int k, int a, int K) {
    if (ci == ncyc) { cnt[K]++; if (OUTF) fprintf(OUTF, "%d %s\n", K, segbuf); return; }
    const char R[3] = {'Q', 'K', 'A'}; int have[3] = {q, k, a};
    for (int r = 0; r < 3; r++) { if (!(cm[ci] & (1 << r)) || have[r] + cl[ci] > 4) continue; for (int t = 0; t < cl[ci]; t++) segbuf[cyc[ci][t]] = R[r];
        fill(ci + 1, q + (r == 0) * cl[ci], k + (r == 1) * cl[ci], a + (r == 2) * cl[ci], K); } }
/* closed walks of exactly K edges from shape s0; pos[i] = current position of the court that started at i; msk[i] = its allowed ranks */
static int s0, K0, L0; static char sh0[ML + 1];
static void walk(int u, int d, const int *pos, const unsigned char *msk) {
    if (d == K0) { if (u != s0) return; walks[K0]++;
        char seen[ML] = {0}; ncyc = 0;
        for (int t = 0; t < L0; t++) { if (sh0[t] != 'C' || seen[t]) continue; cl[ncyc] = 0; cm[ncyc] = 7; int y = t;
            do { seen[y] = 1; cyc[ncyc][cl[ncyc]++] = y; cm[ncyc] &= msk[y]; y = pos[y]; } while (y != t); if (!cm[ncyc]) return; ncyc++; }
        memcpy(segbuf, sh0, L0); segbuf[L0] = 0; fill(0, 0, 0, 0, K0); return; }
    for (long e = S[u].e0; e < S[u].e0 + S[u].ne; e++) { E *a = &EA[e]; if (a->to < 0) continue;
        int np[ML]; unsigned char nm[ML]; int ok = 1;
        for (int i = 0; i < L0; i++) { if (sh0[i] != 'C') { np[i] = -1; continue; } nm[i] = msk[i] & a->m[pos[i]]; if (!nm[i]) { ok = 0; break; } np[i] = a->fwd[pos[i]]; }
        if (ok) walk(a->to, d + 1, np, nm); } }
static int census(int N, int KMAX) {
    BMAX = N - 18; hk = calloc(1 << HB, 8); hv = calloc(1 << HB, 4); char x[ML + 2]; gen(x, 0, 0, 0);
    for (int i = 0; i < nsh; i++) for (long e = S[i].e0; e < S[i].e0 + S[i].ne; e++) EA[e].to = hget(enc(nxt[e], S[i].L));
    long nin = 0; for (long e = 0; e < nE; e++) if (EA[e].to >= 0) nin++;
    printf("N=%d: shapes tried %ld, with a valid lap %d; edges %ld (to a valid shape %ld); rank branch points %ld\n", N, tried, nsh, nE, nin, ndep);
    char *of = getenv("OUT"); OUTF = of ? fopen(of, "w") : NULL;
    for (int K = 1; K <= KMAX; K++) { K0 = K;
        for (int i = 0; i < nsh; i++) { s0 = i; L0 = S[i].L; uint64_t k = S[i].key; for (int t = L0 - 1; t >= 0; t--) { int d = k % 3; k /= 3; sh0[t] = d == 0 ? '-' : d == 1 ? 'C' : 'J'; }
            int pos[ML]; unsigned char msk[ML]; for (int t = 0; t < L0; t++) { pos[t] = sh0[t] == 'C' ? t : -1; msk[t] = 7; }
            walk(i, 0, pos, msk); }
        printf("K=%d: closed walks %ld, segments with g^K(s)=s: %ld\n", K, walks[K], cnt[K]); fflush(stdout); }
    if (OUTF) fclose(OUTF);
    return 0; }
int main(int argc, char **argv) {
    if (argc >= 3 && !strcmp(argv[1], "check")) return check(argv[2]);
    if (argc >= 4 && !strcmp(argv[1], "census")) return census(atoi(argv[2]), atoi(argv[3]));
    fprintf(stderr, "usage: shapes check FILE | shapes census N KMAX\n"); return 1; }

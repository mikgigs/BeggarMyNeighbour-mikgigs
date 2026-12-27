// Lazy-rank skeleton search with shared memory, C port of lazymemo.py (identical state definition).
// Courts are anonymous; a court's rank is revealed only when the rules ask "is its payment complete after k blanks?".
// Symbolic state = hand tokens (0 '-', 1-4 revealed J Q K A, 5-8 unrevealed with lower bound 1-4), length of the first
// hand, mover, ranks left. Every symbolic state is solved once (open-addressing hash set); cycles found by iterative
// DFS (grey/black). Knowledge only grows along an edge, so a cycle of the graph is a genuine cycle of the lazy game.
// Output: summary on stdout; every completion of every cycle found, one real position per line, to OUTFILE.
// Usage: lazymemo nJ nQ nK nA N LOG2TABLE OUTFILE        (N <= 26)
// Build: gcc -O3 -march=native -o lazymemo lazymemo.c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

#define MAXN 26
#define MAXS 64
static int N, LEFT0[5];
static const char *TOK = "-JQKA1234";            // printing: unrevealed as its lower bound digit
static int pen(int t) { return t; }                // for revealed tokens 1..4

typedef struct { uint64_t lo, hi; } Key;
typedef struct { uint8_t t[MAXN]; int na, nb; int mover; int left[5]; } St;   // a: t[0..na-1], b: t[na..na+nb-1]

static Key enc(const St *s) {
    Key k = {0, 0};
    int n = s->na + s->nb;
    for (int i = 0; i < n; i++) {
        uint64_t v = s->t[i];
        if (i < 16) k.lo |= v << (4 * i); else k.hi |= v << (4 * (i - 16));
    }
    k.hi |= (uint64_t)s->na << 40;
    k.hi |= (uint64_t)s->mover << 45;
    for (int r = 1; r <= 4; r++) k.hi |= (uint64_t)s->left[r] << (46 + 3 * (r - 1));
    k.hi |= 1ULL << 60;                            // marker: never the empty key
    return k;
}
static void dec(Key k, St *s) {
    s->na = (k.hi >> 40) & 31; s->mover = (k.hi >> 45) & 1;
    for (int r = 1; r <= 4; r++) s->left[r] = (k.hi >> (46 + 3 * (r - 1))) & 7;
    s->nb = N - s->na;
    for (int i = 0; i < N; i++) s->t[i] = i < 16 ? (k.lo >> (4 * i)) & 15 : (k.hi >> (4 * (i - 16))) & 15;
}

// ---- hash set: key -> color (1 grey, 2 black), color kept in bits 61-62 of hi ----
static Key *tab; static uint64_t mask, used = 0;
static inline uint64_t hsh(Key k) { uint64_t x = k.lo * 0x9E3779B97F4A7C15ULL ^ (k.hi + 0x632BE59BD9B4E019ULL) * 0xC2B2AE3D27D4EB4FULL; x ^= x >> 31; return x; }
#define CMASK (3ULL << 61)
static int get(Key k) {                            // 0 absent
    uint64_t i = hsh(k) & mask;
    while (tab[i].hi) {
        if (tab[i].lo == k.lo && (tab[i].hi & ~CMASK) == k.hi) return (tab[i].hi >> 61) & 3;
        i = (i + 1) & mask;
    }
    return 0;
}
static void put(Key k, int c) {
    uint64_t i = hsh(k) & mask;
    while (tab[i].hi) {
        if (tab[i].lo == k.lo && (tab[i].hi & ~CMASK) == k.hi) { tab[i].hi = k.hi | ((uint64_t)c << 61); return; }
        i = (i + 1) & mask;
    }
    tab[i].lo = k.lo; tab[i].hi = k.hi | ((uint64_t)c << 61); used++;
    if (used * 10 > (mask + 1) * 9) { fprintf(stderr, "hash table full (%llu); raise LOG2TABLE\n", (unsigned long long)used); exit(2); }
}


// Cycle-candidate filter (Lemmas 1-3 + pile tail): every hand of a cycle position has a court and ends with its last
// court followed by exactly pen of it in blanks. An unrevealed last court followed by k blanks must have pen = k: it is
// revealed here (if that rank is left and the bounds stay feasible); otherwise the state cannot lie on a cycle.
static int FILTER = 1, RANKED = 0;
static int candidate(St *s) {
    if (!FILTER) return 1;
    for (int p = 0; p < 2; p++) {
        int lo = p ? s->na : 0, n = p ? s->nb : s->na;
        int k = 0, j = lo + n - 1;
        while (j >= lo && s->t[j] == 0) { k++; j--; }
        if (j < lo) return 0;                          // no court (Lemma 1)
        int t = s->t[j];
        if (t <= 4) { if (t != k) return 0; continue; }
        int lb = t - 4;
        if (k < lb || k > 4 || s->left[k] == 0) return 0;
        s->t[j] = k; s->left[k]--;                     // revealed by the pile-tail lemma
    }
    // feasibility of the remaining bounds
    int c[5] = {0}, tot = 0, n = s->na + s->nb;
    for (int i = 0; i < n; i++) if (s->t[i] >= 5) { int lb = s->t[i] - 4; tot++; for (int u = 2; u <= lb; u++) c[u]++; }
    int have = 0; for (int r = 1; r <= 4; r++) have += s->left[r];
    if (tot > have) return 0;
    for (int u = 2; u <= 4; u++) { int h = 0; for (int r = u; r <= 4; r++) h += s->left[r]; if (c[u] > h) return 0; }
    return 1;
}

// ---- one lazy trick: all outcomes as successor states ----
typedef struct { uint8_t h[2][2 * MAXN]; int hd[2], n[2]; } Hands;   // queues
static Key out[MAXS]; static int nout;

static int feasible(const Hands *H, const uint8_t *pile, int np, const int *left) {
    int c[5] = {0, 0, 0, 0, 0}, tot = 0;           // c[t] = number of unrevealed courts with lb >= t
    for (int p = 0; p < 2; p++) for (int i = 0; i < H->n[p]; i++) {
        int t = H->h[p][H->hd[p] + i]; if (t >= 5) { int lb = t - 4; tot++; for (int u = 2; u <= lb; u++) c[u]++; }
    }
    for (int i = 0; i < np; i++) { int t = pile[i]; if (t >= 5) { int lb = t - 4; tot++; for (int u = 2; u <= lb; u++) c[u]++; } }
    int have = 0; for (int r = 1; r <= 4; r++) have += left[r];
    if (tot > have) return 0;
    for (int u = 2; u <= 4; u++) { int h = 0; for (int r = u; r <= 4; r++) h += left[r]; if (c[u] > h) return 0; }
    return 1;
}
static void emit(Hands *H, int win, uint8_t *pile, int np, const int *left) {
    // winner takes the pile; successor state with the winner to move
    Hands G = *H;
    for (int i = 0; i < np; i++) { G.h[win][G.hd[win] + G.n[win]] = pile[i]; G.n[win]++; }
    if (!G.n[0] || !G.n[1]) return;
    St s; s.na = G.n[0]; s.nb = G.n[1]; s.mover = win;
    for (int i = 0; i < G.n[0]; i++) s.t[i] = G.h[0][G.hd[0] + i];
    for (int i = 0; i < G.n[1]; i++) s.t[G.n[0] + i] = G.h[1][G.hd[1] + i];
    for (int r = 0; r < 5; r++) s.left[r] = left[r];
    if (!candidate(&s)) return;
    if (nout >= MAXS) { fprintf(stderr, "too many successors\n"); exit(3); }
    out[nout++] = enc(&s);
}
static void go(Hands H, int mover, int *left_in, uint8_t *pile_in, int np, int active, int k) {
    uint8_t pile[2 * MAXN]; memcpy(pile, pile_in, np);
    int left[5]; memcpy(left, left_in, sizeof left);
    for (;;) {
        if (!H.n[mover]) return;                   // game ends
        int c = H.h[mover][H.hd[mover]]; H.hd[mover]++; H.n[mover]--;
        pile[np++] = c;
        if (c != 0) { active = np - 1; k = 0; mover ^= 1; continue; }
        if (active < 0) { mover ^= 1; continue; }
        k++;
        int t = pile[active];
        if (t <= 4) { if (pen(t) == k) { emit(&H, mover ^ 1, pile, np, left); return; } continue; }
        int lb = t - 4;
        if (k < lb) continue;
        if (left[k] > 0) {                         // yes: rank with pen k
            uint8_t p2[2 * MAXN]; memcpy(p2, pile, np); p2[active] = k;
            int l2[5]; memcpy(l2, left, sizeof l2); l2[k]--;
            if (feasible(&H, p2, np, l2)) emit(&H, mover ^ 1, p2, np, l2);
        }
        if (k < 4) {                               // no: lb = k + 1, continue the same trick
            uint8_t p3[2 * MAXN]; memcpy(p3, pile, np); p3[active] = 4 + k + 1;
            if (feasible(&H, p3, np, left)) go(H, mover, left, p3, np, active, k);
        }
        return;
    }
}
static int succ(Key key, Key *res) {
    St s; dec(key, &s);
    Hands H; H.hd[0] = H.hd[1] = 0; H.n[0] = s.na; H.n[1] = s.nb;
    for (int i = 0; i < s.na; i++) H.h[0][i] = s.t[i];
    for (int i = 0; i < s.nb; i++) H.h[1][i] = s.t[s.na + i];
    nout = 0; uint8_t pile[2 * MAXN];
    go(H, s.mover, s.left, pile, 0, -1, 0);
    memcpy(res, out, nout * sizeof(Key));
    return nout;
}

// ---- expansion of a cycle state into real positions ----
static FILE *fo; static long long nexp = 0;
static void expand_rec(St *s, int i, int *left) {
    int n = s->na + s->nb;
    while (i < n && s->t[i] < 5) i++;
    if (i == n) {
        char a[MAXN + 1], b[MAXN + 1];
        for (int j = 0; j < s->na; j++) a[j] = TOK[s->t[j]];
        for (int j = 0; j < s->nb; j++) b[j] = TOK[s->t[s->na + j]];
        a[s->na] = 0; b[s->nb] = 0;
        fprintf(fo, "%s/%s %d\n", a, b, s->mover); nexp++; return;
    }
    int lb = s->t[i] - 4, keep = s->t[i];
    for (int r = 1; r <= 4; r++) if (left[r] && r >= lb) { left[r]--; s->t[i] = r; expand_rec(s, i + 1, left); left[r]++; }
    s->t[i] = keep;
}

typedef struct { Key k; Key s[MAXS]; int ns, i; } Frame;

int main(int argc, char **argv) {
    if (argc != 8 && argc != 9) { fprintf(stderr, "usage: nJ nQ nK nA N LOG2TABLE OUTFILE [FILTER 0/1]\n"); return 1; }
    if (argc == 9) { FILTER = atoi(argv[8]) ? 1 : 0; RANKED = atoi(argv[8]) == 2; }
    LEFT0[0] = 0; for (int r = 1; r <= 4; r++) LEFT0[r] = atoi(argv[r]);
    N = atoi(argv[5]); int lg = atoi(argv[6]); fo = fopen(argv[7], "w");
    int nC = LEFT0[1] + LEFT0[2] + LEFT0[3] + LEFT0[4];
    if (N > MAXN || nC > N) { fprintf(stderr, "bad sizes\n"); return 1; }
    mask = (1ULL << lg) - 1; tab = calloc(mask + 1, sizeof(Key));
    if (!tab) { fprintf(stderr, "no memory\n"); return 1; }
    size_t cap = 1 << 16; Frame *st = malloc(cap * sizeof(Frame));
    long long starts = 0, cyc = 0; clock_t t0 = clock();
    // all arrangements of nC courts among N places, every cut, first hand moves
    int pos[MAXN]; for (int i = 0; i < nC; i++) pos[i] = i;
    for (;;) {
        uint8_t arr[MAXN]; memset(arr, 0, N); for (int i = 0; i < nC; i++) arr[pos[i]] = 5;
        uint8_t rk[MAXN]; int nr = 0; for (int r = 1; r <= 4; r++) for (int q = 0; q < LEFT0[r]; q++) rk[nr++] = r;
        for (;;) {                                       // RANKED: every rank assignment; lazy: one pass
        for (int cut = 1; cut < N; cut++) {
            St s0; s0.na = cut; s0.nb = N - cut; s0.mover = 0; memcpy(s0.t, arr, N);
            for (int r = 0; r < 5; r++) s0.left[r] = LEFT0[r];
            if (RANKED) { int q = 0; for (int i = 0; i < N; i++) if (s0.t[i]) s0.t[i] = rk[q++]; for (int r = 1; r <= 4; r++) s0.left[r] = 0; }
            starts++;
            if (!candidate(&s0)) continue;
            Key k0 = enc(&s0);
            if (get(k0)) continue;
            int sp = 0; put(k0, 1); st[0].k = k0; st[0].ns = succ(k0, st[0].s); st[0].i = 0; sp = 1;
            while (sp) {
                Frame *f = &st[sp - 1];
                if (f->i == f->ns) { put(f->k, 2); sp--; continue; }
                Key nx = f->s[f->i++];
                int c = get(nx);
                if (c == 0) {
                    put(nx, 1);
                    if ((size_t)sp == cap) { cap *= 2; st = realloc(st, cap * sizeof(Frame)); f = &st[sp - 1]; }
                    st[sp].k = nx; st[sp].ns = succ(nx, st[sp].s); st[sp].i = 0; sp++;
                } else if (c == 1) {                 // grey: a cycle through nx
                    cyc++; St cs; dec(nx, &cs); int l[5]; memcpy(l, cs.left, sizeof l); expand_rec(&cs, 0, l);
                }
            }
        }
        if (!RANKED) break;
        { int i = nr - 2; while (i >= 0 && rk[i] >= rk[i + 1]) i--; if (i < 0) break;
          int j = nr - 1; while (rk[j] <= rk[i]) j--; uint8_t t = rk[i]; rk[i] = rk[j]; rk[j] = t;
          for (int a = i + 1, b = nr - 1; a < b; a++, b--) { t = rk[a]; rk[a] = rk[b]; rk[b] = t; } }
        }
        int i = nC - 1;
        while (i >= 0 && pos[i] == N - nC + i) i--;
        if (i < 0) break;
        pos[i]++; for (int j = i + 1; j < nC; j++) pos[j] = pos[j - 1] + 1;
    }
    fclose(fo);
    printf("pack J%d Q%d K%d A%d N=%d: symbolic starts %lld, distinct symbolic positions solved %llu, cycles in the graph %lld, "
           "completions written %lld, %.1f s\n", LEFT0[1], LEFT0[2], LEFT0[3], LEFT0[4], N, starts, (unsigned long long)used, cyc, nexp,
           (double)(clock() - t0) / CLOCKS_PER_SEC);
    return 0;
}

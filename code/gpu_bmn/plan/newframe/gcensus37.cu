/* gcensus36.cu = gcensus35 + J0LEAD (J0 only for a Jack that opens the trick; CPU lazycensus_skel_j0lead.c).
   gcensus35.cu = gcensus34 + v22f (M0MIN, PRE3, TAILJ on the unit list; GRAM=1/2 in the search, as CPU lazycensus22f.c).
   gcensus34.cu = gcensus31 + the class cuts of CPU lazycensus21.c (JSEQ, JRUN, JALL, JCC, CC2) + NOWEIGHT (env as the CPU). GPU port of the CPU lazycensus12.c (2026-12-07), trail version: same search, same counts.
   One search state per thread; every array write is logged on a trail, scalars are saved in each choice point,
   backtracking undoes the trail (no state copy per node). A thread spills its open alternatives into the global pool
   after BUDGET nodes, or its current state when the trail is nearly full; the host runs the pool until it is empty.
   Usage: [J0CUT=1] [COURTS=3] gcensus31 N [u0 u1]     (units u0..u1-1 of the CPU unit list, for resumable pieces)
   Output as lazycensus12: "UNITS nj u0 u1", "U xy pos cyc sml end cap", cycle lines "C ...", "TOTAL ...". */
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <string>
#include <chrono>
typedef unsigned long long u64;
#define CAPT 200000
#ifndef TCAP
#define TCAP 2048
#endif
#define CPCAP 96
struct Sc { int t, h0, h1, pb;   /* pb: absolute pile base of this trick (pile is a ring like the hands) */
            short curk; signed char lead, cp, nB, rJ, rQ, rK, rA, u[5], ph, curpen;
            unsigned char np, battle, paid, n0, n1, sz0, sz1, pl0, pl1; };
struct G { unsigned char c[2][64], v[64], pile[64]; };   /* v: 0 open, '-', J/Q/K/A, or 0x80|lb for H */
struct Item { G g; Sc s; int uid; };
struct CP { Sc s; unsigned short tp; unsigned char kind, k, l, next, pprot; };
struct Cnt { u64 pos, cyc, sml, end, cap; };
struct Unit { unsigned char start[72]; int N, m0, xy, a, ls, L, gb[2], ge[2], gt[2]; };   /* v22f GRAM: region of the smallest hand(s) */   /* L: long hand length a + 1 + pen(tail) */

__constant__ u64 dC[64][64];
static u64 hC[64][64];
__constant__ int dKSTEP; __constant__ int dJ0LEAD; __constant__ int dMIDCUT, dQSHORT, dJ0CUT, dJSEQ, dJRUN, dJALL, dJCC, dNOW, dCC2, dGRAM;
static int J0LEAD = 0; static int JSEQ = 0, JRUN = 0, JALL = 0, JCC = 0, NOW = 0, CC2 = 0; static int MIDCUT = 1, QSHORT = 1, J0CUT = 0, LEADCUT = 1, CC = 4, M0MAX = 99;
static int M0MIN = 0, TAILJ = 0, PRE3 = 0, GRAM = 0; static const char *FOLLOW = NULL;
#define WBITS 22
__device__ unsigned long long dM[6];
__device__ G *dGS; __device__ CP *dCPS;   /* per-thread state slabs in global memory (thread-contiguous) */
__device__ ulonglong2 *dW;   /* weight table: x = key, y = weight */
__device__ int dMaxCp, dMaxTp; __device__ unsigned long long dWcalls, dWcyc, dLeaves, dRunCyc, dApplyCyc; __device__ unsigned long long dLaneSum, dLaneCnt; __device__ unsigned long long dNodes, dTricks, dEmits;

__host__ __device__ __forceinline__ static inline u64 CB(int n, int k) {
#ifdef __CUDA_ARCH__
    return dC[n][k];
#else
    return hC[n][k];
#endif
}
__host__ __device__ __forceinline__ static inline int pen(int c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
__host__ __device__ __forceinline__ static inline int feasible(const Sc *s) {
    if (s->rJ < 0 || s->rQ < 0 || s->rK < 0 || s->rA < 0) return 0;
    int a = s->u[4], b = a + s->u[3], c = b + s->u[2], d = c + s->u[1];
    if (a > s->rA) return 0; if (b > s->rK + s->rA) return 0; if (c > s->rQ + s->rK + s->rA) return 0;
    if (d > s->rJ + s->rQ + s->rK + s->rA) return 0; return 1;
}
__host__ __device__ __forceinline__ static u64 mult5(int a, int b, int c, int d, int e) { int t = a; u64 w = 1; t += b; w *= CB(t, b); t += c; w *= CB(t, c); t += d; w *= CB(t, d); t += e; w *= CB(t, e); return w; }
__host__ __device__ __forceinline__ static u64 weight_raw(const Sc *s) {
    int u1 = s->u[1], u2 = s->u[2], u3 = s->u[3], u4 = s->u[4];
    if (!u1 && !u2 && !u3 && !u4) return mult5(s->nB, s->rJ, s->rQ, s->rK, s->rA);
    u64 w = 0; int A0 = s->rA - u4; if (A0 < 0) return 0;
    for (int k3 = 0; k3 <= u3; k3++) { int K1 = s->rK - k3, A1 = A0 - (u3 - k3); if (K1 < 0 || A1 < 0) continue;
      for (int q2 = 0; q2 <= u2; q2++) for (int k2 = 0; k2 + q2 <= u2; k2++) { int a2 = u2 - q2 - k2;
        int Q2 = s->rQ - q2, K2 = K1 - k2, A2 = A1 - a2; if (Q2 < 0 || K2 < 0 || A2 < 0) continue;
        u64 c23 = CB(u3, k3) * CB(u2, q2) * CB(u2 - q2, k2);
        for (int j1 = 0; j1 <= u1 && j1 <= s->rJ; j1++) for (int q1 = 0; q1 + j1 <= u1 && q1 <= Q2; q1++) for (int k1 = 0; k1 + q1 + j1 <= u1 && k1 <= K2; k1++) {
            int a1 = u1 - j1 - q1 - k1; if (a1 > A2) continue;
            w += c23 * CB(u1, j1) * CB(u1 - j1, q1) * CB(u1 - j1 - q1, k1) * mult5(s->nB, s->rJ - j1, Q2 - q1, K2 - k1, A2 - a1); } } }
    return w;
}
struct Ctx {
    G *gp; Sc s; CP *cps; int ncp, tp; unsigned short *trail; const Unit *U; int uid; int bh0, bh1, bpb; unsigned char tprot, hkind, hk, hl, hnext, hno; unsigned short htp;   /* top CP header in registers too; bottom CP hand bases, top CP pile guard (register copies) */ Cnt cnt; int *err; u64 lastk, lastw;
    unsigned long long ntr; unsigned char *cyc; unsigned *ncyc; unsigned cycCap; Item *pool; unsigned long long *poolTop, poolCap;
};
__device__ __forceinline__ static void uadd(Sc *s, int i, int d) { switch (i) { case 0: s->u[0] += d; break; case 1: s->u[1] += d; break; case 2: s->u[2] += d; break; case 3: s->u[3] += d; break; default: s->u[4] += d; } }
__device__ __forceinline__ static inline void wr(Ctx *c, unsigned char *p, unsigned char v) {
    unsigned off = (unsigned)(p - (unsigned char *)c->gp); c->trail[c->tp++] = (unsigned short)(off << 8 | *p); *p = v;
}
__device__ __forceinline__ static inline int res(const G *g, unsigned char tk) { return tk < 128 ? tk : g->v[tk - 128]; }
__device__ __forceinline__ static int pilecourts(const G *g, const Sc *s) { int n = 0; for (int b = 0; b < s->np; b++) if (res(g, g->pile[(s->pb + b) & 63]) != '-') n++; return n; }
__device__ __forceinline__ static inline u64 dweight(Ctx *c) {
    const Sc *s = &c->s;
    u64 k = 1 + ((u64)s->nB | (u64)s->rJ << 6 | (u64)s->rQ << 9 | (u64)s->rK << 12 | (u64)s->rA << 15
              | (u64)s->u[1] << 18 | (u64)s->u[2] << 23 | (u64)s->u[3] << 28 | (u64)s->u[4] << 33);
#ifdef PROFW
    atomicAdd(&dLeaves, 1ull);
#endif
    if (k == c->lastk) return c->lastw;
#ifdef PROFW
    long long t0 = clock64();
#endif
    /* shared weight table (one for all threads): key -> weight, open addressing; a reader that finds the key with
       weight 0 (being written) computes the weight itself */
    const unsigned long long mask = (1ull << WBITS) - 1;
    unsigned long long h0 = (k * 0x9E3779B97F4A7C15ull) >> (64 - WBITS), h = h0;
    for (int pr = 0; pr < 16; pr++) {
        ulonglong2 e = __ldcg(&dW[h]); u64 kk = e.x;
        if (kk == k) { u64 v = e.y ? e.y : __ldcg(&dW[h].y); if (v) { c->lastk = k; c->lastw = v; return v; } break; }
        if (kk == 0) break;
        h = (h + 1) & mask;
    }
    u64 w = weight_raw(s); c->lastk = k; c->lastw = w;
    h = h0;
    for (int pr = 0; pr < 16; pr++) {
        u64 old = atomicCAS(&dW[h].x, 0ull, k);
        if (old == 0 || old == k) { __stcg(&dW[h].y, w); break; }
        h = (h + 1) & mask;
    }
#ifdef PROFW
    atomicAdd(&dWcyc, (unsigned long long)(clock64() - t0)); atomicAdd(&dWcalls, 1ull);
#endif
    return w;
}
__device__ __forceinline__ static void leaf(Ctx *c, int kind) {
    u64 w = (dNOW && kind != 2) ? 1 : dweight(c); c->cnt.pos += w;
    if (kind == 0) c->cnt.end += w; else if (kind == 1) c->cnt.sml += w; else if (kind == 3) c->cnt.cap += w;
    else {
        c->cnt.cyc += w;
        unsigned at = atomicAdd(c->ncyc, 1u);
        if (at >= c->cycCap) { atomicOr(c->err, 4); return; }
        unsigned char *o = c->cyc + (size_t)at * 64; o[0] = (unsigned char)c->U->xy;
        int N = c->U->N;
        for (int i = 0; i <= N; i++) { unsigned char tk = c->U->start[i]; int r = tk == '/' ? '/' : res(c->gp, tk); if (r >= 0x80) r = 'H'; o[1 + i] = r ? r : '?'; }
        o[2 + N] = 0;
    }
}
__device__ __forceinline__ static void emit(Ctx *c) {
    unsigned long long at = atomicAdd(c->poolTop, 1ull);
    if (at >= c->poolCap) { atomicOr(c->err, 2); return; }
    c->pool[at].g = *c->gp; c->pool[at].s = c->s; c->pool[at].uid = c->uid; atomicAdd(&dEmits, 1ull);
}
__device__ __forceinline__ static inline void pushcp(Ctx *c, int kind, int k, int l) {
    if (c->ncp >= CPCAP) { atomicOr(c->err, 1); c->ncp = CPCAP - 1; }
    if (!c->ncp) { c->bh0 = c->s.h0; c->bh1 = c->s.h1; c->bpb = c->s.pb; } else c->cps[c->ncp - 1].next = c->hnext;
    CP *p = &c->cps[c->ncp++]; p->s = c->s; p->tp = (unsigned short)c->tp; p->kind = kind; p->k = k; p->l = l;
    c->hkind = kind; c->hk = k; c->hl = l; c->hnext = 0; c->hno = kind == 2 ? 5 - l : 2; c->htp = (unsigned short)c->tp;
}
__device__ __forceinline__ static inline void restoret(Ctx *c, int tp, const Sc *ps) {
    unsigned char *b = (unsigned char *)c->gp;
    while (c->tp > tp) { unsigned e = c->trail[--c->tp]; b[e >> 8] = (unsigned char)e; }
    c->s = *ps;
}
__device__ __forceinline__ static inline void restore(Ctx *c, const CP *p) { restoret(c, p->tp, &p->s); }
__device__ __forceinline__ static inline void loadtop(Ctx *c) { const CP *q = &c->cps[c->ncp - 1];
    c->hkind = q->kind; c->hk = q->k; c->hl = q->l; c->hnext = q->next; c->hno = q->kind == 2 ? 5 - q->l : 2; c->htp = q->tp; }
__device__ __forceinline__ static inline void setrank(Ctx *c, int k, int pe) {
    Sc *s = &c->s; uadd(s, c->gp->v[k] & 7, -1); const char RB[5] = {0, 'J', 'Q', 'K', 'A'}; char r = RB[pe]; c->gp->v[k] = r;   /* own card of the CP: not logged, reset by apply/pop */
    if (r == 'J') s->rJ--; else if (r == 'Q') s->rQ--; else if (r == 'K') s->rK--; else s->rA--;
}
/* v16-v18 helpers (as lazycensus18.c): tokens 0..a-1 = hand 0 before its tail court, a..ls-1 = hand 1 */
__device__ __forceinline__ static int dnxt(const Unit *U, int k) { int e = k < U->a ? U->a : U->ls; return k + 1 < e ? k + 1 : -1; }
__device__ __forceinline__ static int dprv(const Unit *U, int k) { int b = k < U->a ? 0 : U->a; return k > b ? k - 1 : -1; }
__device__ __forceinline__ static int jbad(Ctx *c, int k) { int q = dnxt(c->U, k); if (q < 0) return 1; int v = c->gp->v[q]; return v && v != '-'; }
__device__ __forceinline__ static int jrun_fix(Ctx *c, int i) {   /* 0 ok, 1 a Jack with a bad run (leaf), 2 dead */
    const Unit *U = c->U; if (i < 0 || i >= U->a) return 0; G *g = c->gp; int v = g->v[i]; if (!(v == 'J' || v == 0x81)) return 0;
    int e = i + 1, b = 0; while (e < U->a && g->v[e] == '-') { e++; b++; }
    if (e < U->a && g->v[e] == 0) return 0;
    if (b % 3 == 2) return 0;
    if (v == 'J') return 1;
    wr(c, &g->v[i], 0x82); c->s.u[1]--; c->s.u[2]++; return feasible(&c->s) ? 0 : 2;
}
__device__ __forceinline__ static int backcourt(Ctx *c, int k) {
    if (k >= c->U->a) return -1; int i = k - 1; while (i >= 0 && c->gp->v[i] == '-') i--; return (i < 0 || c->gp->v[i] == 0) ? -1 : i; }
/* v20 JCC: no "J - - C C" in the long hand (tokens 0..a-1, then its tail court and blanks from start[a..]) */
__device__ __forceinline__ static int getv(Ctx *c, int i) { if (i < c->U->a) return c->gp->v[i]; unsigned char x = c->U->start[i]; return x == '/' ? 0 : x; }
__device__ __forceinline__ static int iscourt(int v) { return v && v != '-'; }
__device__ __forceinline__ static int jcc_fix(Ctx *c, int i) {   /* 0 ok, 1 a Jack starting the pattern (leaf), 2 dead */
    if (i < 0 || i >= c->U->a) return 0; G *g = c->gp; int v = g->v[i]; if (!(v == 'J' || v == 0x81)) return 0;
    if (getv(c, i + 1) != '-' || getv(c, i + 2) != '-' || !iscourt(getv(c, i + 3)) || !iscourt(getv(c, i + 4))) return 0;
    if (v == 'J') return 1;
    wr(c, &g->v[i], 0x82); c->s.u[1]--; c->s.u[2]++; return feasible(&c->s) ? 0 : 2;
}
/* v21 CC2: no "- - C C - C C" (C = any court or open court; an unrevealed card matches nothing) */
__host__ __device__ __forceinline__ static int pat7(u64 B, u64 Cm) { return (B & B >> 1 & Cm >> 2 & Cm >> 3 & B >> 4 & Cm >> 5 & Cm >> 6) != 0; }
__device__ __forceinline__ static int cc2_at(Ctx *c, int k) {   /* long-hand windows through position k */
    int L = c->U->L, i0 = k - 6 < 0 ? 0 : k - 6, i1 = k + 6 < L - 1 ? k + 6 : L - 1; if (i1 - i0 < 6) return 0;
    u64 B = 0, Cm = 0;
    for (int i = i0; i <= i1; i++) { int v = getv(c, i); if (v == '-') B |= 1ull << (i - i0); else if (v) Cm |= 1ull << (i - i0); }
    return pat7(B, Cm);
}
/* v22f GRAM (CPU lazycensus22f.c gbad): the smallest hand reads as  C then '-' or 'J';  an inner J then '--';  the end 'J-'.
   Region gb..ge-1 = the smallest hand's lazy tokens, then its tail court gt and blanks. GR = 1 or 2 (2: also the blank rules). */
__host__ __device__ __forceinline__ static int g_gv(const unsigned char *v, const Unit *U, int r, int i) { if (i < U->ge[r]) return v[i]; return i == U->ge[r] ? U->gt[r] : '-'; }
__host__ __device__ __forceinline__ static int g_nonj(int x, int open) { return x == 'Q' || x == 'K' || x == 'A' || (open && x >= 0x82); }
__host__ __device__ static int gbad(const unsigned char *v, const Unit *U, int GR) {
    for (int r = 0; r < 2; r++) for (int i = U->gb[r]; i < U->ge[r]; i++) { int x = v[i]; if (!x) continue;
        if (x == '-') { if (GR < 2) continue;
            if (i == U->gb[r]) return 1; int p1 = v[i - 1]; if (p1 != '-') continue;
            if (i - 2 < U->gb[r]) return 1; int p2 = v[i - 2]; if (!p2 || p2 == 'J' || p2 == 0x81) continue; return 1; }
        int n1 = g_gv(v, U, r, i + 1); if (g_nonj(n1, i + 1 < U->ge[r])) return 1;
        if (x == 'J') { if (n1 && n1 != '-') return 1; int n2 = g_gv(v, U, r, i + 2); if (n2 && n2 != '-') return 1; } }
    return 0; }
#define GBAD(c) (dGRAM && gbad((c)->gp->v, (c)->U, dGRAM))
/* option i of a choice point; 0 = invalid, 1 = continue the search, 2 = a leaf was counted */
__device__ __forceinline__ static int apply(Ctx *c, int kind, int k, int l, int i) {
    G *g = c->gp; Sc *s = &c->s;
    g->v[k] = kind == 0 ? 0 : 0x80 | l;    /* the CP's own card back to its value at the CP (its writes are not logged) */
    if (kind == 0) {
        if (i == 0) { if (!s->nB) return 0; g->v[k] = '-'; s->nB--;
            if (dJRUN) { int r = jrun_fix(c, backcourt(c, k)); if (r == 1) { leaf(c, 1); return 2; } if (r == 2) return 0; }
            if ((dCC2 & 1) && k < c->U->a && cc2_at(c, k)) { leaf(c, 1); return 2; }
            if (GBAD(c)) { leaf(c, 1); return 2; }
            return 1; }
        if (s->rJ + s->rQ + s->rK + s->rA <= s->u[1] + s->u[2] + s->u[3] + s->u[4]) return 0;
        if (s->ph == 1 && dJ0CUT && dJSEQ && s->battle && s->paid == 0 && (!dJ0LEAD || pilecourts(g, s) == 1) && (s->curk < 0 ? s->curpen == 1 : g->v[s->curk] == 'J')) {
            s->u[1]++; if (feasible(s)) { leaf(c, 1); return 2; } return 0; }   /* v16: a court answering a known Jack at once */
        g->v[k] = 0x81; s->u[1]++;
        if (dJSEQ) { int pq = dprv(c->U, k), q = dnxt(c->U, k);
            if (pq >= 0 && g->v[pq] == 'J') { if (feasible(s)) { leaf(c, 1); return 2; } return 0; }
            if (pq >= 0 && g->v[pq] == 0x81) { wr(c, &g->v[pq], 0x82); s->u[1]--; s->u[2]++; }
            if (q < 0 || (g->v[q] && g->v[q] != '-')) { g->v[k] = 0x82; s->u[1]--; s->u[2]++; } }
        if (!feasible(s)) return 0;
        if (dJRUN) { int r = jrun_fix(c, backcourt(c, k)); if (r == 1) { leaf(c, 1); return 2; } if (r == 2) return 0;
            if (jrun_fix(c, k) == 2) return 0; }
        if (dJCC && k < c->U->a) for (int i = k - 4; i <= k - 3; i++) { int r = jcc_fix(c, i); if (r == 1) { leaf(c, 1); return 2; } if (r == 2) return 0; }
        if ((dCC2 & 1) && k < c->U->a && cc2_at(c, k)) { leaf(c, 1); return 2; }
        if (GBAD(c)) { leaf(c, 1); return 2; }
        return 1;
    }
    if (kind == 1) {
        if (i == 0) {
            setrank(c, k, l); s->curpen = l; if (!feasible(s)) return 0;
            if ((l == 1 && ((dJSEQ && jbad(c, k)) || (dJRUN && jrun_fix(c, k) == 1) || (dJCC && jcc_fix(c, k) == 1))) || GBAD(c)) { leaf(c, 1); return 2; }
            int la = s->cp ? s->sz1 - s->pl1 : s->sz0 - s->pl0;
            if (dQSHORT && la < c->U->m0) { leaf(c, la == 0 ? 0 : 1); return 2; }
            s->ph = 2; return 1;
        }
        if (l >= 4) return 0;
        uadd(s, l, -1); uadd(s, l + 1, 1); g->v[k] = 0x80 | (l + 1); if (!feasible(s)) return 0;
        if (GBAD(c)) { leaf(c, 1); return 2; }
        return 1;
    }
    setrank(c, k, l + i); if (!feasible(s)) return 0;
    if ((l + i == 1 && ((dJSEQ && jbad(c, k)) || (dJRUN && jrun_fix(c, k) == 1) || (dJCC && jcc_fix(c, k) == 1))) || GBAD(c)) { leaf(c, 1); return 2; }
    return 1;
}
__device__ __forceinline__ static inline int nopts(const CP *p) { return p->kind == 2 ? 5 - p->l : 2; }
__device__ __forceinline__ static inline void hpush(Ctx *c, int p, unsigned char v) {
    Sc *s = &c->s; int a = p ? s->h1 + s->n1 : s->h0 + s->n0; unsigned char *q = &c->gp->c[p][a & 63];
    if (c->ncp && a - 64 >= (p ? c->bh1 : c->bh0)) wr(c, q, v); else *q = v;
    if (p) s->n1++; else s->n0++;
}
/* one small step of play; returns 0 = keep stepping, 1 = this path stopped (leaf counted, choice point pushed, or dead) */
__device__ __forceinline__ static int step(Ctx *c) {
    G *g = c->gp; Sc *s = &c->s; const int m0 = c->U->m0, N = c->U->N;
    if (s->ph == 1) {
        if (c->tp > TCAP - 160) { emit(c); return 1; }
        int p = s->cp; int n = p ? s->n1 : s->n0; if (!n) { leaf(c, 0); return 1; }
        int pl0 = s->pl0 + (p == 0), pl1 = s->pl1 + (p == 1);
        if (dMIDCUT && s->sz0 - pl0 < m0 && s->sz1 - pl1 < m0) { leaf(c, 1); return 1; }
        unsigned char tk = g->c[p][(p ? s->h1 : s->h0) & 63]; int cv0 = res(g, tk);
        if (!cv0) { pushcp(c, 0, tk - 128, 0); return 1; }
        if (p) { s->h1++; s->n1--; } else { s->h0++; s->n0--; }
        s->pl0 = pl0; s->pl1 = pl1; { int a = s->pb + s->np; unsigned char *q = &g->pile[a & 63]; if (c->ncp && a - 64 >= c->bpb) wr(c, q, tk); else *q = tk; } s->np++;
        if (cv0 == '-') {
            if (!s->battle) { s->cp ^= 1; return 0; }
            s->paid++;
            if (s->curpen) { if (s->paid == s->curpen) s->ph = 2; return 0; }
            int k = s->curk, cv = g->v[k];
            if (cv < 0x80) { s->curpen = pen(cv); if (s->paid == s->curpen) s->ph = 2; return 0; }
            if (s->paid == (cv & 7)) { pushcp(c, 1, k, cv & 7); return 1; }
            return 0;
        }
        if (dJ0CUT && s->battle && s->paid == 0 && (!dJ0LEAD || pilecourts(g, s) == 2)) {
            if (s->curk < 0) { if (s->curpen == 1) { leaf(c, 1); return 1; } }
            else { int pk = s->curk; if (g->v[pk] == 'J') { leaf(c, 1); return 1; }
                if (g->v[pk] == 0x81) { wr(c, &g->v[pk], 0x82); s->u[1]--; s->u[2]++;
                    if (!feasible(s)) return 1; } }
        }
        s->battle = 1; s->paid = 0; s->cp ^= 1;
        if (cv0 >= 0x80) { s->curk = tk - 128; s->curpen = 0; } else { s->curk = -1; s->curpen = pen(cv0); }
        return 0;
    }
    if (s->ph == 2) { int p = s->cp ^ 1;
        if (dJALL) { int n = p ? s->n1 : s->n0;   /* v18: a hand ending "J -" gets a pile starting with 1 mod 3 blanks */
            if (n >= 2) { int h = p ? s->h1 : s->h0;
                if (res(g, g->c[p][(h + n - 1) & 63]) == '-' && res(g, g->c[p][(h + n - 2) & 63]) == 'J') {
                    int b = 0; while (b < s->np && res(g, g->pile[(s->pb + b) & 63]) == '-') b++;
                    if (b % 3 != 1) { leaf(c, 1); return 1; }
                    if (dJCC && b == 1 && s->np > 2 && iscourt(res(g, g->pile[(s->pb + 2) & 63]))) { leaf(c, 1); return 1; } } } }
        int n0 = p ? s->n1 : s->n0;
        if (dCC2 & 2) {   /* v21: windows touching the new pile (its cards + the last 6 of the hand) */
            int h = p ? s->h1 : s->h0, t = n0 < 6 ? n0 : 6; u64 B = 0, Cm = 0;
            for (int i = 0; i < t; i++) { int v = res(g, g->c[p][(h + n0 - t + i) & 63]); if (v == '-') B |= 1ull << i; else if (v) Cm |= 1ull << i; }
            for (int i = 0; i < s->np; i++) { int v = res(g, g->pile[(s->pb + i) & 63]); if (v == '-') B |= 1ull << (t + i); else Cm |= 1ull << (t + i); }
            if (pat7(B, Cm)) { for (int i = 0; i < s->np; i++) hpush(c, p, g->pile[(s->pb + i) & 63]); s->lead = p; s->t++; leaf(c, 1); return 1; } }
        for (int i = 0; i < s->np; i++) hpush(c, p, g->pile[(s->pb + i) & 63]); s->lead = p; s->t++; s->ph = 3; }
    if (s->ph == 3) {   /* trick end checks, then the next trick starts in the same step */
    if (!s->n0 || !s->n1) { leaf(c, 0); return 1; }
    int m = s->n0 < s->n1 ? s->n0 : s->n1;
    if (m < m0) { leaf(c, 1); return 1; }
    if (m == m0) {
        int p = s->lead;
        int ah = p ? s->h1 : s->h0, an = p ? s->n1 : s->n0, bh = p ? s->h0 : s->h1;
        int r = 0;
        for (int i = 0; i <= N; i++) {
            unsigned char x = i < an ? g->c[p][(ah + i) & 63] : i == an ? '/' : g->c[p ^ 1][(bh + i - an - 1) & 63], y = c->U->start[i];
            if (x == y) continue;
            int vx = x == '/' ? '/' : res(g, x), vy = y == '/' ? '/' : res(g, y);
            if (!vx) { pushcp(c, 0, x - 128, 0); return 1; }
            if (!vy) { pushcp(c, 0, y - 128, 0); return 1; }
            if (vx >= 0x80 || vy >= 0x80) {
                int other = vx >= 0x80 ? vy : vx;
                if (vx >= 0x80 && vy >= 0x80) { pushcp(c, 2, x - 128, vx & 7); return 1; }
                if (other == '-' || other == '/') { r = vx >= 0x80 ? 1 : -1; break; }
                int kk = (vx >= 0x80 ? x : y) - 128; pushcp(c, 2, kk, (vx >= 0x80 ? vx : vy) & 7); return 1;
            }
            if (vx != vy) { r = vx < vy ? -1 : 1; break; }
        }
        if (r == 0) {
            for (int i = 0; i <= N; i++) { unsigned char y = c->U->start[i]; if (y < 128) continue;
                int v = g->v[y - 128]; if (!v) { pushcp(c, 0, y - 128, 0); return 1; }
                if (v >= 0x80) { pushcp(c, 2, y - 128, v & 7); return 1; } }
            leaf(c, 2); return 1;
        }
        if (r < 0) { leaf(c, 1); return 1; }
    }
    if (s->t > CAPT) { leaf(c, 3); return 1; }
    }
    c->ntr++; s->pb += s->np; s->np = 0; s->battle = 0; s->paid = 0; s->cp = s->lead; s->curk = -1; s->curpen = 0;
    s->sz0 = s->n0; s->sz1 = s->n1; s->pl0 = 0; s->pl1 = 0; s->ph = 1; return 0;
}
__device__ __forceinline__ static inline unsigned long long gtimer() { unsigned long long t; asm volatile("mov.u64 %0, %%globaltimer;" : "=l"(t)); return t; }
/* persistent threads: take items from the pool top (descending) until the deadline; spills go to the out buffer */
__global__ void kern(const Item *pool, unsigned long long P, unsigned long long k, unsigned long long *grab, Item *out, unsigned long long *outTop,
                     unsigned long long outCap, unsigned short *trails, const Unit *units, Cnt *tot, unsigned char *cyc, unsigned *ncyc,
                     unsigned cycCap, int *err, int budget, unsigned long long ms) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
#ifdef GGLOB
    G &gl = dGS[i];
#else
    G gl;
#endif
#ifndef NOCPGLOB
    CP *cpsl = dCPS + (size_t)i * CPCAP;
#else
    CP cpsl[CPCAP];
#endif
    Ctx c; c.gp = &gl; c.cps = cpsl;
#ifdef TLOCAL
    unsigned short trl[TCAP]; c.trail = trl;
#else
    c.trail = trails + (size_t)i * TCAP;
#endif
    c.err = err; c.lastk = 0; c.lastw = 0;
    c.cyc = cyc; c.ncyc = ncyc; c.cycCap = cycCap; c.pool = out; c.poolTop = outTop; c.poolCap = outCap; c.ntr = 0;
    Cnt loc[16]; for (int x = 0; x < 16; x++) loc[x].pos = loc[x].cyc = loc[x].sml = loc[x].end = loc[x].cap = 0;
    unsigned long long deadline = gtimer() + ms * 1000000ull, nodesAll = 0; int maxcp = 0, maxtp = 0;
    int mode = 0, nodes = 0, uid = 0, force = 0; unsigned steps = 0;            /* mode 0: take an item, 1: play, 2: backtrack */
    unsigned live = 0xffffffffu;                 /* lanes still in the loop; they meet again at every pass */
    for (;;) {
        int quit = 0;
#ifdef PROFMODE
        { unsigned b1 = __ballot_sync(live, mode == 1), b2 = __ballot_sync(live, mode == 2), b0 = __ballot_sync(live, mode == 0);
          if ((threadIdx.x & 31) == __ffs(live) - 1) { atomicAdd(&dM[0], 1ull); atomicAdd(&dM[1], (unsigned long long)__popc(live)); atomicAdd(&dM[2], (unsigned long long)__popc(b1));
            atomicAdd(&dM[3], (unsigned long long)__popc(b2)); atomicAdd(&dM[4], (unsigned long long)__popc(b0)); atomicAdd(&dM[5], (unsigned long long)((b1 != 0) + (b2 != 0) + (b0 != 0))); } }
#endif
        if (mode == 0) {
            if (gtimer() > deadline || *(volatile unsigned long long *)outTop > outCap / 2) quit = 1;
            else {
                unsigned long long gi = atomicAdd(grab, 1ull);
                if (gi >= k) quit = 1;
                else {
                    gl = pool[P - 1 - gi].g; c.s = pool[P - 1 - gi].s; c.ncp = 0; c.tp = 0;
                    c.cnt.pos = c.cnt.cyc = c.cnt.sml = c.cnt.end = c.cnt.cap = 0;
                    uid = pool[P - 1 - gi].uid; c.uid = uid; c.U = &units[uid]; nodes = 1; mode = 1; force = 0;
                }
            }
        }
        if (mode == 2) {
            if (c.ncp == 0) {
                nodesAll += nodes; Cnt *t = &loc[units[uid].xy];
                t->pos += c.cnt.pos; t->cyc += c.cnt.cyc; t->sml += c.cnt.sml; t->end += c.cnt.end; t->cap += c.cnt.cap;
                mode = 0;
            } else {
                if (c.ncp > maxcp) maxcp = c.ncp; if (c.tp > maxtp) maxtp = c.tp;
                while (c.ncp && c.hnext >= c.hno) {   /* undo the subtree, then reset the CP's own card */
                    unsigned char *b = (unsigned char *)c.gp; while (c.tp > c.htp) { unsigned e = c.trail[--c.tp]; b[e >> 8] = (unsigned char)e; }
                    gl.v[c.hk] = c.hkind == 0 ? 0 : 0x80 | c.hl; if (--c.ncp) loadtop(&c); }   /* pop every finished choice point in this pass */
                if (!c.ncp) ;
                else if (force || nodes >= budget || ((nodes & 63) == 0 && gtimer() > deadline)) {      /* spill every open alternative */
                    c.cps[c.ncp - 1].next = c.hnext;
                    for (int j = c.ncp - 1; j >= 0; j--) { CP *q = &c.cps[j]; int no = nopts(q);
                        for (int o = q->next; o < no; o++) { restore(&c, q); if (apply(&c, q->kind, q->k, q->l, o) == 1) emit(&c); }
                        restore(&c, q); gl.v[q->k] = q->kind == 0 ? 0 : 0x80 | q->l; }
                    c.ncp = 0; force = 0;
                } else {
                    if (c.hnext) restoret(&c, c.htp, &c.cps[c.ncp - 1].s); int o = c.hnext++; nodes++;   /* option 0 starts from the untouched state */
                    if (apply(&c, c.hkind, c.hk, c.hl, o) == 1) mode = 1;
                }
            }
        }
        if (mode == 1) {
            if ((++steps & 63) == 0 && gtimer() > deadline) { emit(&c); mode = 2; force = 1; }   /* past the deadline: park this path */
            else { int st, r = 0;       /* up to KSTEP card plays per pass while the lane stays in plain play */
                do st = step(&c); while (!st && ++r < dKSTEP && c.s.ph == 1);
                if (st) mode = 2; }
        }
        live = __ballot_sync(live, !quit);
        if (quit) break;
    }
    atomicAdd(&dNodes, nodesAll); atomicAdd(&dTricks, c.ntr); atomicMax(&dMaxCp, maxcp); atomicMax(&dMaxTp, maxtp);
    for (int x = 0; x < 16; x++) { Cnt *t = &tot[x]; Cnt *l = &loc[x];
        if (l->pos) atomicAdd(&t->pos, l->pos); if (l->cyc) atomicAdd(&t->cyc, l->cyc);
        if (l->sml) atomicAdd(&t->sml, l->sml); if (l->end) atomicAdd(&t->end, l->end); if (l->cap) atomicAdd(&t->cap, l->cap); }
}
#define CK(x) do { cudaError_t e_ = (x); if (e_ != cudaSuccess) { fprintf(stderr, "CUDA %s at line %d\n", cudaGetErrorString(e_), __LINE__); exit(1); } } while (0)
static void hpushh(Item *it, int p, unsigned char v) { G *g = &it->g; Sc *s = &it->s; if (p) { g->c[1][(s->h1 + s->n1) & 63] = v; s->n1++; } else { g->c[0][(s->h0 + s->n0) & 63] = v; s->n0++; } }
int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: [J0CUT=1] [COURTS=k] gcensus31 N [u0 u1]\n"); return 1; }
    int n = atoi(argv[1]);
    MIDCUT = getenv("NOMIDCUT") == NULL; QSHORT = getenv("NOQSHORT") == NULL; LEADCUT = getenv("NOLEADCUT") == NULL;
    if (getenv("COURTS")) CC = atoi(getenv("COURTS")); J0LEAD = getenv("J0LEAD") != NULL; J0CUT = J0LEAD || getenv("J0CUT") != NULL; JSEQ = J0CUT && getenv("JSEQ") != NULL; JRUN = JSEQ && getenv("JRUN") != NULL; JALL = J0CUT && getenv("JALL") != NULL; JCC = JRUN && getenv("JCC") != NULL; if (J0LEAD) { JSEQ = JRUN = JALL = JCC = 0; fprintf(stderr, "J0LEAD: J0 only for a Jack that opens the trick; JSEQ/JRUN/JALL/JCC off\n"); } NOW = getenv("NOWEIGHT") != NULL; CC2 = getenv("CC2") ? atoi(getenv("CC2")) : 0; if (getenv("M0MAX")) M0MAX = atoi(getenv("M0MAX"));
    if (getenv("M0MIN")) M0MIN = atoi(getenv("M0MIN")); TAILJ = getenv("TAILJ") != NULL; PRE3 = getenv("PRE3") != NULL; GRAM = getenv("GRAM") ? atoi(getenv("GRAM")) : 0; FOLLOW = getenv("FOLLOW"); if (FOLLOW) fprintf(stderr, "FOLLOW %s\n", FOLLOW);
    int NT = getenv("GC_THREADS") ? atoi(getenv("GC_THREADS")) : 65536;
    double TARGET = getenv("GC_MS") ? atof(getenv("GC_MS")) : 300.0;
    fprintf(stderr, "gcensus37 J0LEAD %d M0MIN %d TAILJ %d PRE3 %d GRAM %d n=%d JSEQ %d JRUN %d JALL %d JCC %d CC2 %d NOWEIGHT %d courts %d J0CUT %d MIDCUT %d QSHORT %d LEADCUT %d M0MAX %d threads %d, state %d B\n", J0LEAD, M0MIN, TAILJ, PRE3, GRAM, n, JSEQ, JRUN, JALL, JCC, CC2, NOW, CC, J0CUT, MIDCUT, QSHORT, LEADCUT, M0MAX, NT, (int)sizeof(Item));
    for (int i = 0; i < 64; i++) { hC[i][0] = 1; for (int k = 1; k <= i; k++) hC[i][k] = hC[i - 1][k - 1] + (k < i ? hC[i - 1][k] : 0); }
    CK(cudaMemcpyToSymbol(dC, hC, sizeof hC)); CK(cudaMemcpyToSymbol(dMIDCUT, &MIDCUT, 4)); CK(cudaMemcpyToSymbol(dQSHORT, &QSHORT, 4)); CK(cudaMemcpyToSymbol(dJ0CUT, &J0CUT, 4)); CK(cudaMemcpyToSymbol(dJ0LEAD, &J0LEAD, 4)); CK(cudaMemcpyToSymbol(dJSEQ, &JSEQ, 4)); CK(cudaMemcpyToSymbol(dJRUN, &JRUN, 4)); CK(cudaMemcpyToSymbol(dJALL, &JALL, 4)); CK(cudaMemcpyToSymbol(dJCC, &JCC, 4)); CK(cudaMemcpyToSymbol(dNOW, &NOW, 4)); CK(cudaMemcpyToSymbol(dCC2, &CC2, 4)); CK(cudaMemcpyToSymbol(dGRAM, &GRAM, 4));
    { int ks = getenv("GC_KSTEP") ? atoi(getenv("GC_KSTEP")) : 4; CK(cudaMemcpyToSymbol(dKSTEP, &ks, 4)); }
    const char courts[4] = {'J', 'Q', 'K', 'A'}; const char F3[2] = {'-', 'H'};
    std::vector<int> J[6];               /* units as in CPU lazycensus15: x, y, a, f0 (K0 preset first cards, bitmask), f1, K0 */
    int SPLITK = getenv("SPLITK") ? atoi(getenv("SPLITK")) : 0, PREFIX = getenv("PREFIX") ? atoi(getenv("PREFIX")) : 0;
    for (int x = 0; x < 4; x++) for (int y = 0; y < 4; y++) {
        int bl = n - 4 * CC - pen(courts[x]) - pen(courts[y]); if (bl < 0) continue;
        int ls = n - 2 - pen(courts[x]) - pen(courts[y]);
        for (int a = 0; a <= ls; a++) {
            int h0 = a + 1 + pen(courts[x]), h1 = ls - a + 1 + pen(courts[y]), m0 = h0 < h1 ? h0 : h1;
            if (m0 > M0MAX || m0 < M0MIN) continue;                                   /* class switch: skipped, not counted */
            if (PRE3 && m0 >= 3 && h0 <= h1) continue;   /* v22f PRE3: canonical m0 >= 3 starts have hand 0 long */
            if (TAILJ && m0 >= 3 && ((h0 <= h1 && courts[x] != 'J') || (h1 <= h0 && courts[y] != 'J'))) continue;   /* v22f tail cut */
            if (FOLLOW && (ls - a != (int)strlen(FOLLOW) || courts[y] != 'J' || h0 < h1)) continue;   /* v37 FOLLOW, as CPU v21f */
            int K0 = (LEADCUT && h0 <= h1) ? (a > 0) : (a < SPLITK ? a : SPLITK); if (K0 < 1 && a > 0) K0 = 1;
            for (int f0 = (a > 0 ? 0 : -1); f0 < (a > 0 ? (1 << K0) : 0); f0++) for (int f1 = (a < ls && !FOLLOW ? 0 : -1); f1 < (a < ls && !FOLLOW ? 2 : 0); f1++) {
                if (PRE3 && m0 >= 3) {   /* v22f PRE3: hand 0 starts with a blank run 2 mod 3, a court, a blank run 1 mod 3, a court */
                    int st = 0, run = 0, bad = 0, L0 = a + 1 + pen(courts[x]);
                    for (int i = 0; i < L0 && st < 2; i++) { int v = i < a ? (i < K0 && f0 >= 0 ? (f0 >> i) & 1 : -1) : (i == a ? 1 : 0);
                        if (v < 0) break; if (v == 0) { run++; continue; }
                        if (run % 3 != (st == 0 ? 2 : 1)) { bad = 1; break; } st++; run = 0; }
                    if (bad) continue; }
                if (PREFIX && f0 >= 0 && h0 > h1) { int r = 0; while (r < K0 && !((f0 >> r) & 1)) r++;
                    if (r < K0 && (r < 2 || (PREFIX != 9 && r % 3 != 2))) continue;
                    if (r == K0 && K0 < 2) continue;
                    if (PREFIX >= 2 && PREFIX != 9 && r < K0) { int r2 = 0, i = r + 1; while (i < K0 && !((f0 >> i) & 1)) { r2++; i++; }
                        if (i < K0) { const char *ok2[21] = {0}; ok2[2] = "1235"; ok2[5] = "012"; ok2[8] = "1248"; ok2[14] = "1"; ok2[17] = "01"; ok2[20] = "2";
                            int good = 0; const char *o = r < 21 ? ok2[r] : 0;
                            if (r == 8 && (r2 == 9 || r2 == 10)) good = 1;
                            if (o) for (; *o; o++) if (*o - '0' == r2) good = 1;
                            if (!good) continue; } } }
                J[0].push_back(x); J[1].push_back(y); J[2].push_back(a); J[3].push_back(f0); J[4].push_back(f1); J[5].push_back(K0); }
        }
    }
    int nj = (int)J[0].size(); int u0 = argc > 2 ? atoi(argv[2]) : 0, u1 = argc > 3 ? atoi(argv[3]) : nj; if (u1 > nj) u1 = nj;
    printf("UNITS %d %d %d\n", nj, u0, u1);
    fprintf(stderr, "SPLITK %d PREFIX %d: %d units\n", SPLITK, PREFIX, nj);
    Cnt htot[16]; memset(htot, 0, sizeof htot);
    std::vector<Unit> units; std::vector<Item> items;
    for (int q = u0; q < u1; q++) {
        int x = J[0][q], y = J[1][q], a = J[2][q], f0 = J[3][q], f1 = J[4][q], K0 = J[5][q]; char c1 = courts[x], c2 = courts[y];
        Item it; memset(&it, 0, sizeof it); Sc *s = &it.s; G &g = it.g;
        s->nB = n - 4 * CC - pen(c1) - pen(c2); s->rJ = CC - (c1 == 'J') - (c2 == 'J');
        s->rQ = CC - (c1 == 'Q') - (c2 == 'Q'); s->rK = CC - (c1 == 'K') - (c2 == 'K'); s->rA = CC - (c1 == 'A') - (c2 == 'A');
        int ls = s->nB + s->rJ + s->rQ + s->rK + s->rA;
        Unit U; memset(&U, 0, sizeof U); U.N = n; U.xy = x * 4 + y; U.a = a; U.ls = ls; U.L = a + 1 + pen(c1); int k = 0;
        for (int i = 0; i < a; i++) { hpushh(&it, 0, 128 + i); U.start[k++] = 128 + i; }
        hpushh(&it, 0, c1); U.start[k++] = c1; for (int i = 0; i < pen(c1); i++) { hpushh(&it, 0, '-'); U.start[k++] = '-'; }
        U.start[k++] = '/';
        for (int i = a; i < ls; i++) { hpushh(&it, 1, 128 + i); U.start[k++] = 128 + i; }
        hpushh(&it, 1, c2); U.start[k++] = c2; for (int i = 0; i < pen(c2); i++) { hpushh(&it, 1, '-'); U.start[k++] = '-'; }
        int ok = 1;
        if (f0 >= 0) for (int i = 0; i < K0; i++) { char v = F3[(f0 >> i) & 1]; g.v[i] = v == 'H' ? 0x81 : v;
            if (v == '-') { if (!s->nB--) ok = 0; } else { s->u[1]++; if (!feasible(s)) ok = 0; } }
        if (f1 >= 0) { char v = F3[f1]; g.v[a] = v == 'H' ? 0x81 : v;
            if (v == '-') { if (!s->nB--) ok = 0; } else { s->u[1]++; if (!feasible(s)) ok = 0; } }
        if (FOLLOW) for (int i = a; i < ls; i++) { char v = FOLLOW[i - a];   /* v37: follower hand fixed (CPU: val, lb 2 for H) */
            if (v == '-') { g.v[i] = '-'; if (!s->nB--) ok = 0; } else if (v == 'J') { g.v[i] = 'J'; if (!s->rJ--) ok = 0; }
            else { g.v[i] = 0x82; s->u[2]++; if (!feasible(s)) ok = 0; } }
        if (s->nB < 0) ok = 0;
        if (JSEQ) for (int i = 0; i < ls; i++) if (g.v[i] == 0x81) { int e = i < a ? a : ls, q = i + 1 < e ? i + 1 : -1;   /* preset courts before a court: not Jacks */
            if (q < 0 || (g.v[q] && g.v[q] != '-')) { g.v[i] = 0x82; s->u[1]--; s->u[2]++; if (!feasible(s)) ok = 0; } }
        if (JRUN && ok) for (int i = 0; i < a; i++) if (g.v[i] == 'J' || g.v[i] == 0x81) {   /* preset courts: run rule (host jrun_fix) */
            int e = i + 1, b = 0; while (e < a && g.v[e] == '-') { e++; b++; }
            if (e < a && g.v[e] == 0) continue; if (b % 3 == 2) continue;
            if (g.v[i] == 'J') { ok = 0; continue; }
            g.v[i] = 0x82; s->u[1]--; s->u[2]++; if (!feasible(s)) ok = 0; }
        if (JCC && ok) for (int i = 0; i < a; i++) if (g.v[i] == 'J' || g.v[i] == 0x81) {   /* preset courts: JCC rule (host jcc_fix) */
            auto gv = [&](int t) -> int { if (t < a) return g.v[t]; unsigned char x = U.start[t]; return x == '/' ? 0 : x; };
            auto ic = [](int v) { return v && v != '-'; };
            if (gv(i + 1) != '-' || gv(i + 2) != '-' || !ic(gv(i + 3)) || !ic(gv(i + 4))) continue;
            if (g.v[i] == 'J') { ok = 0; continue; }
            g.v[i] = 0x82; s->u[1]--; s->u[2]++; if (!feasible(s)) ok = 0; }
        if ((CC2 & 1) && ok) { u64 B = 0, Cm = 0;   /* v21: the long hand of the start word (presets + tail) */
            for (int i = 0; i < U.L; i++) { int v = i < a ? g.v[i] : U.start[i]; if (v == '-') B |= 1ull << i; else if (v) Cm |= 1ull << i; }
            if (pat7(B, Cm)) ok = 0; }
        U.m0 = s->n0 < s->n1 ? s->n0 : s->n1;
        if (GRAM && U.m0 >= 3) { if (s->n0 == U.m0) { U.gb[0] = 0; U.ge[0] = a; U.gt[0] = c1; } if (s->n1 == U.m0) { U.gb[1] = a; U.ge[1] = ls; U.gt[1] = c2; }
            if ((s->n0 == U.m0 && c1 != 'J') || (s->n1 == U.m0 && c2 != 'J') || gbad(g.v, &U, GRAM)) ok = 0; }
        if (U.m0 > M0MAX) continue;      /* class switch (v13/v14): skipped, not counted */
        if (!ok) continue;
        if (LEADCUT && s->n0 <= s->n1) { u64 w = NOW ? 1 : weight_raw(s); htot[U.xy].pos += w; htot[U.xy].sml += w; continue; }
        s->ph = 0; it.uid = (int)units.size(); units.push_back(U); items.push_back(it);
    }
    size_t poolCap = getenv("GC_POOL") ? (size_t)atoll(getenv("GC_POOL")) : (size_t)12000000;
    size_t outCap = poolCap / 2;
    unsigned cycCap = 2000000;
    int BS = 64, nb = 0, nsm = 0; CK(cudaFuncSetAttribute(kern, cudaFuncAttributePreferredSharedMemoryCarveout, getenv("GC_CARVE") ? atoi(getenv("GC_CARVE")) : 0)); CK(cudaOccupancyMaxActiveBlocksPerMultiprocessor(&nb, kern, BS, 0));
    CK(cudaDeviceGetAttribute(&nsm, cudaDevAttrMultiProcessorCount, 0));
    { int mb = getenv("GC_BLOCKS") ? atoi(getenv("GC_BLOCKS")) : 8; if (nb > mb) nb = mb; }   /* fewer threads keep the L1 cache useful */
    if (!getenv("GC_THREADS")) NT = nb * nsm * BS;
    int budget = getenv("GC_BUDGET") ? atoi(getenv("GC_BUDGET")) : 1024; unsigned long long kms = (unsigned long long)TARGET;
    fprintf(stderr, "resident threads %d (%d blocks of %d per SM, %d SMs), budget %d, round %llu ms\n", NT, nb, BS, nsm, budget, kms);
    Item *dpool, *dout; unsigned short *dtrail; Unit *dunits; Cnt *dtot; unsigned char *dcyc; unsigned *dncyc; int *derr; unsigned long long *dtop, *dgrab;
    CK(cudaMalloc(&dpool, poolCap * sizeof(Item))); CK(cudaMalloc(&dout, outCap * sizeof(Item))); CK(cudaMalloc(&dtrail, (size_t)NT * TCAP * 2));
    { G *gs; CP *cs; CK(cudaMalloc(&gs, (size_t)NT * sizeof(G))); CK(cudaMalloc(&cs, (size_t)NT * CPCAP * sizeof(CP))); CK(cudaMemcpyToSymbol(dGS, &gs, sizeof gs)); CK(cudaMemcpyToSymbol(dCPS, &cs, sizeof cs)); }
    CK(cudaMalloc(&dunits, (units.size() + 1) * sizeof(Unit))); CK(cudaMalloc(&dtot, sizeof htot)); CK(cudaMalloc(&dcyc, (size_t)cycCap * 64));
    CK(cudaMalloc(&dncyc, 4)); CK(cudaMalloc(&derr, 4)); CK(cudaMalloc(&dtop, 8)); CK(cudaMalloc(&dgrab, 8));
    if (!units.empty()) CK(cudaMemcpy(dunits, units.data(), units.size() * sizeof(Unit), cudaMemcpyHostToDevice));
    if (!items.empty()) CK(cudaMemcpy(dpool, items.data(), items.size() * sizeof(Item), cudaMemcpyHostToDevice));
    CK(cudaMemset(dtot, 0, sizeof htot)); CK(cudaMemset(dncyc, 0, 4)); CK(cudaMemset(derr, 0, 4));
    CK(cudaDeviceSetLimit(cudaLimitStackSize, 16384));
    { ulonglong2 *w; CK(cudaMalloc(&w, 16ull << WBITS)); CK(cudaMemset(w, 0, 16ull << WBITS)); CK(cudaMemcpyToSymbol(dW, &w, sizeof w)); }
    unsigned long long P = items.size();
    std::vector<std::string> cycl[16]; std::vector<unsigned char> hbuf;
    auto t0 = std::chrono::steady_clock::now(); double lastRep = 0; long rounds = 0; unsigned long long maxP = P;
    int verbose = getenv("GC_VERBOSE") != NULL;
    while (P) {
        unsigned long long k = P, z = 0;
        CK(cudaMemcpy(dgrab, &z, 8, cudaMemcpyHostToDevice)); CK(cudaMemcpy(dtop, &z, 8, cudaMemcpyHostToDevice));
        auto ta = std::chrono::steady_clock::now();
        kern<<<NT / BS, BS>>>(dpool, P, k, dgrab, dout, dtop, outCap, dtrail, dunits, dtot, dcyc, dncyc, cycCap, derr, budget, kms);
        CK(cudaGetLastError()); CK(cudaDeviceSynchronize());
        double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - ta).count();
        int err; CK(cudaMemcpy(&err, derr, 4, cudaMemcpyDeviceToHost));
        if (err) { fprintf(stderr, "ERROR flag %d (1 choice stack, 2 pool, 4 cycle buffer overflow)\n", err); return 2; }
        unsigned long long gr, no; CK(cudaMemcpy(&gr, dgrab, 8, cudaMemcpyDeviceToHost)); CK(cudaMemcpy(&no, dtop, 8, cudaMemcpyDeviceToHost));
        unsigned long long used = gr < k ? gr : k; P -= used;
        if (P + no > poolCap) { fprintf(stderr, "ERROR pool full\n"); return 2; }
        if (no) CK(cudaMemcpy(dpool + P, dout, no * sizeof(Item), cudaMemcpyDeviceToDevice));
        P += no; if (P > maxP) maxP = P;
        unsigned nc; CK(cudaMemcpy(&nc, dncyc, 4, cudaMemcpyDeviceToHost));
        if (nc > cycCap / 2) {
            hbuf.resize((size_t)nc * 64); CK(cudaMemcpy(hbuf.data(), dcyc, (size_t)nc * 64, cudaMemcpyDeviceToHost));
            for (unsigned i = 0; i < nc; i++) cycl[hbuf[(size_t)i * 64]].push_back(std::string((char *)&hbuf[(size_t)i * 64 + 1]));
            CK(cudaMemset(dncyc, 0, 4));
        }
        rounds++;
        if (verbose) fprintf(stderr, "round %ld took %llu spilled %llu ms %.0f pool %llu\n", rounds, used, no, ms, P);
        double el = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
        if (el - lastRep > 60) { lastRep = el; unsigned long long nn1; Cnt g1[16]; CK(cudaMemcpyFromSymbol(&nn1, dNodes, 8)); CK(cudaMemcpy(g1, dtot, sizeof g1, cudaMemcpyDeviceToHost));
            unsigned long long cy1 = 0; for (int xy = 0; xy < 16; xy++) cy1 += g1[xy].cyc;
            fprintf(stderr, "%.0f s: rounds %ld, pool %llu (max %llu), last kernel %.0f ms, nodes %.4e, cycles %llu\n", el, rounds, P, maxP, ms, (double)nn1, cy1); fflush(stderr); }
    }
    unsigned nc; CK(cudaMemcpy(&nc, dncyc, 4, cudaMemcpyDeviceToHost));
    if (nc) { hbuf.resize((size_t)nc * 64); CK(cudaMemcpy(hbuf.data(), dcyc, (size_t)nc * 64, cudaMemcpyDeviceToHost));
        for (unsigned i = 0; i < nc; i++) cycl[hbuf[(size_t)i * 64]].push_back(std::string((char *)&hbuf[(size_t)i * 64 + 1])); }
    Cnt gt[16]; CK(cudaMemcpy(gt, dtot, sizeof gt, cudaMemcpyDeviceToHost));
    Cnt all = {0, 0, 0, 0, 0};
    for (int xy = 0; xy < 16; xy++) {
        Cnt T = gt[xy]; T.pos += htot[xy].pos; T.sml += htot[xy].sml;
        if (!T.pos) continue;
        printf("U %c%c %llu %llu %llu %llu %llu\n", courts[xy / 4], courts[xy % 4], T.pos, T.cyc, T.sml, T.end, T.cap);
        for (auto &l : cycl[xy]) printf("C %s\n", l.c_str());
        all.pos += T.pos; all.cyc += T.cyc; all.sml += T.sml; all.end += T.end; all.cap += T.cap;
    }
    double el = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    printf("TOTAL n=%d positions %llu cycles %llu smaller %llu end %llu cap %llu; %.1f s\n", n, all.pos, all.cyc, all.sml, all.end, all.cap, el);
    int mcp, mtp; unsigned long long nn, ntr, nem;
    CK(cudaMemcpyFromSymbol(&mcp, dMaxCp, 4)); CK(cudaMemcpyFromSymbol(&mtp, dMaxTp, 4)); CK(cudaMemcpyFromSymbol(&nn, dNodes, 8));
    CK(cudaMemcpyFromSymbol(&ntr, dTricks, 8)); CK(cudaMemcpyFromSymbol(&nem, dEmits, 8));
    { unsigned long long ls, lc; CK(cudaMemcpyFromSymbol(&ls, dLaneSum, 8)); CK(cudaMemcpyFromSymbol(&lc, dLaneCnt, 8)); if (lc) fprintf(stderr, "card-loop active lanes per warp step: %.2f of 32\n", (double)ls / lc); }
    { unsigned long long a, b, l, r; CK(cudaMemcpyFromSymbol(&a, dWcalls, 8)); CK(cudaMemcpyFromSymbol(&b, dWcyc, 8)); CK(cudaMemcpyFromSymbol(&l, dLeaves, 8)); CK(cudaMemcpyFromSymbol(&r, dRunCyc, 8));
      if (l) fprintf(stderr, "leaves %.3e, weight_raw calls %.3e (%.1f%%), weight cycles %.3e, run cycles (incl. weight) %.3e = %.1f%% weight\n", (double)l, (double)a, 100.0 * a / l, (double)b, (double)r, 100.0 * b / (r ? r : 1)); }
    { unsigned long long m[6]; CK(cudaMemcpyFromSymbol(m, dM, sizeof m)); if (m[0]) fprintf(stderr, "per warp pass: live %.2f, play %.2f, backtrack %.2f, fetch %.2f lanes; modes present %.2f\n", (double)m[1]/m[0], (double)m[2]/m[0], (double)m[3]/m[0], (double)m[4]/m[0], (double)m[5]/m[0]); }
    fprintf(stderr, "done: %.1f s, rounds %ld, max pool %llu, max choice depth %d, max trail %d, nodes %.3e, tricks %.3e, emits %.3e\n",
            el, rounds, maxP, mcp, mtp, (double)nn, (double)ntr, (double)nem);
    return 0;
}

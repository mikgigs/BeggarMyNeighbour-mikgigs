/* lcbal: the exact lazy census (lazycensus_skel.c, no learned cut) cut into numbered pieces, for long shared runs.
   Usage: env M0MIN=18 SPLITK=14 NOWEIGHT=1 UFIRST=a ULAST=b OMP_NUM_THREADS=t ./lcbal N > out
   Runs the start pieces a..b (inclusive; numbering fixed by N and the flags); with USTEP=s UOFF=k only the pieces
   q with q % s == k (an interleaved chunk). Writes, as each piece ends:
     D <piece> <m0> <positions> <cycles> <seconds>      (piece done)
     C <piece> <cycle start>                            (a cycle, in its census start form)
   UNITOF="TAIL0 TAIL1 A F0 F1": print the piece numbers with these values and stop (used to find the piece of a known start).
   SUB=bccb...: only one subpiece of one piece (UFIRST = ULAST): the letters fix the next places of the first hand after the SPLITK preset ones, b = blank, c = court.
   All words of the same length together are the whole piece.
   Build: gcc -O3 -march=native -fopenmp -o lcbal lcbal.c -lm
   Original header follows. */
/* lazycensus22f = lazycensus21f + TAILJ + GRAM. Build: gcc -O3 -march=native -fopenmp -o lazycensus22f lazycensus22f.c -lm
   Flags (m0 >= 3): PRE3=1 GRAM=2 TAILJ=1 J0CUT=1 JSEQ=1 JRUN=1 JALL=1 JCC=1 CC2=3 M0MIN=3 M0MAX=40 SPLITK=14 NOWEIGHT=1
   TAILJ (every smallest hand of m0 >= 3 ends in J-: bank 9.48 M cycles, 28-40, no exception;
   so a unit whose smallest hand has a Queen/King/Ace tail is skipped; at a tie both tails must be Jacks).
   lazycensus21f = lazycensus21 + FOLLOW (class switch: the follower hand is fixed, e.g. H-HJ--J- for m0 = 8).
   lazycensus21 = lazycensus20 + CC2 + AVX2 start-word compare.
   CC2 (class; bank 28-52, every hand at every trick boundary of every full-pack m0 = 2 J0-free cycle): no "- - C C - C C",
   C = any court J/Q/K/A or open H (rank-blind, so open courts are safe). CC2=1: long hand of the start word (bit masks of
   revealed blanks / courts, updated at each reveal); CC2=2: every pile append (pile masks built during play, plus the
   last 6 cards of the old hand); CC2=3: both (production). AVX2 compare: exact engineering, ~3%.
   Build: gcc -O3 -march=native -fopenmp -o lazycensus21 lazycensus21.c   (needs AVX2)
   lazycensus5 = lazycensus4 (lazy cards, mid-trick cut, leader cut) + LAZY RANKS.
   A revealed card is blank, J or H (a Q/K/A whose rank is not yet fixed, with a lower bound lb on its penalty, start 2).
   Its rank is fixed only when the rules ask "is its penalty paid in full?" (paid == lb: yes -> rank of penalty lb;
   no -> lb+1) or a string comparison needs it. A leaf counts every completion: every rank assignment to the open H
   courts that respects the bounds and the remaining 4 Q / 4 K / 4 A, times the orders of the unrevealed cards.
   Build: gcc -O3 -march=native -fopenmp -o lazycensus5 lazycensus5.c     Usage: lazycensus5 N */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
#include <immintrin.h>
typedef unsigned long long u64;
#define CAP 200000
static int pen(char c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
static const char RBYPEN[5] = {0, 'J', 'Q', 'K', 'A'};
typedef struct { unsigned char c[64]; int h, n; } Hand;
/* counts: nB, nJ unrevealed blanks / Jacks; rQ rK rA = Q/K/A not yet FIXED (unrevealed or open H); u[2..4] open H by lb */
typedef struct { Hand H[2]; int p; long t; unsigned char val[64], lb[64]; int nB, rJ, rQ, rK, rA, u[5]; u64 mb, mc; } St;   /* v21: long-hand class bits (blank / court), positions 0..L-1 */
typedef struct { u64 pos, cyc, sml, end, cap; } Cnt;
static u64 C[64][64];
static double tm0[64], cm0[64]; static int M0MAX = 99; static int PREFIX = 0; static int QSHORT = 1; static int MIDCUT = 1, LEADCUT = 1, CC = 4, J0CUT = 0, ONLYJJ = 0, A3CUT = 0, J0LEAD = 0;
static inline unsigned char pop(Hand *x) { unsigned char v = x->c[x->h]; x->h = (x->h + 1) & 63; x->n--; return v; }
static inline void push(Hand *x, unsigned char v) { x->c[(x->h + x->n) & 63] = v; x->n++; }
static inline int res(const St *s, unsigned char tk) { return tk < 128 ? tk : s->val[tk - 128]; }   /* 0 unknown, 'H' open */
static inline int feasible(const St *s) {
    if (s->rJ < 0 || s->rQ < 0 || s->rK < 0 || s->rA < 0) return 0;
    int a = s->u[4], b = a + s->u[3], c = b + s->u[2], d = c + s->u[1];
    if (a > s->rA) return 0; if (b > s->rK + s->rA) return 0; if (c > s->rQ + s->rK + s->rA) return 0;
    if (d > s->rJ + s->rQ + s->rK + s->rA) return 0; return 1;
}
static u64 mult5(int a, int b, int c, int d, int e) { int t = a; u64 w = 1; t += b; w *= C[t][b]; t += c; w *= C[t][c]; t += d; w *= C[t][d]; t += e; w *= C[t][e]; return w; }
static u64 weight_raw(const St *s) {   /* completions: rank assignments of the open courts x orders of the unrevealed cards */
    int u1 = s->u[1], u2 = s->u[2], u3 = s->u[3], u4 = s->u[4];
    if (!u1 && !u2 && !u3 && !u4) return mult5(s->nB, s->rJ, s->rQ, s->rK, s->rA);
    u64 w = 0; int A0 = s->rA - u4; if (A0 < 0) return 0;
    for (int k3 = 0; k3 <= u3; k3++) { int K1 = s->rK - k3, A1 = A0 - (u3 - k3); if (K1 < 0 || A1 < 0) continue;
      for (int q2 = 0; q2 <= u2; q2++) for (int k2 = 0; k2 + q2 <= u2; k2++) { int a2 = u2 - q2 - k2;
        int Q2 = s->rQ - q2, K2 = K1 - k2, A2 = A1 - a2; if (Q2 < 0 || K2 < 0 || A2 < 0) continue;
        u64 c23 = C[u3][k3] * C[u2][q2] * C[u2 - q2][k2];
        for (int j1 = 0; j1 <= u1 && j1 <= s->rJ; j1++) for (int q1 = 0; q1 + j1 <= u1 && q1 <= Q2; q1++) for (int k1 = 0; k1 + q1 + j1 <= u1 && k1 <= K2; k1++) {
            int a1 = u1 - j1 - q1 - k1; if (a1 > A2) continue;
            w += c23 * C[u1][j1] * C[u1 - j1][q1] * C[u1 - j1 - q1][k1] * mult5(s->nB, s->rJ - j1, Q2 - q1, K2 - k1, A2 - a1); } } }
    return w;
}
/* per-thread cache of weights, keyed by the counters only */
#define WC_BITS 20
static __thread u64 *wc_key, *wc_val;
static u64 weight(const St *s) {
    u64 key = 1 + ((u64)s->nB | (u64)s->rJ << 6 | (u64)s->rQ << 9 | (u64)s->rK << 12 | (u64)s->rA << 15
              | (u64)s->u[1] << 18 | (u64)s->u[2] << 23 | (u64)s->u[3] << 28 | (u64)s->u[4] << 33);
    if (!wc_key) { wc_key = calloc(1UL << WC_BITS, 8); wc_val = calloc(1UL << WC_BITS, 8); }
    u64 h = (key * 0x9E3779B97F4A7C15ULL) >> (64 - WC_BITS);
    if (wc_key[h] == key) return wc_val[h];
    u64 w = weight_raw(s); wc_key[h] = key; wc_val[h] = w; return w;
}
typedef struct { int N, m0, a, ls, gb[2], ge[2], gt[2]; unsigned char start[72]; Cnt cnt; int trunc; char *cyc; size_t cycn, cyccap;
              int q, dep, wantn, nfr; const char *want; char path[1024]; char *fr; size_t frn, frcap; } Job;   /* split: choice path, frontier */
/* v16 JSEQ (J0 class): every hand at the start is a pile remainder + whole piles, and in the J0 class a Jack in a pile is
   always "J -" at the pile end; so in each start hand every Jack is directly followed by a blank. Lazy tokens 0..a-1 are
   hand 0 (then its tail court), a..ls-1 hand 1 (then its tail court). */
static int JSEQ = 0;
static inline int nxt(const Job *j, int k) { int e = k < j->a ? j->a : j->ls; return k + 1 < e ? k + 1 : -1; }
static inline int prv(const Job *j, int k) { int b = k < j->a ? 0 : j->a; return k > b ? k - 1 : -1; }
static inline int jbad(const Job *j, const St *s, int k) { int q = nxt(j, k); if (q < 0) return 1; int v = s->val[q]; return v && v != '-'; }
/* v17 JRUN (class, from the bank: every full-pack m0 = 2 J0-free canonical cycle 28-52): in the long hand (hand 0) the
   run of blanks after a Jack, up to the next court or the tail court, has length 2 mod 3 (2, 5, 8; 2 only below 44).
   jrun_fix: for the court at i (a Jack, or an open court that may still be a Jack), if its run is complete and not
   2 mod 3: a Jack -> 1 (leaf), an open court -> not a Jack (lb 2; 2 if that is infeasible, else 0).
   JRUNV=2: runs of 1 and 3 are allowed too (the second J0 family has them; no other cycle of the census at 34, m0 >= 3).
   JRUNV=1: only a run of 0 is cut. */
static int JRUN = 0, JALL = 0, JRUNV = 0;
static int jrun_fix(const Job *j, St *s, int i) {
    if (i < 0 || i >= j->a) return 0;
    int v = s->val[i]; if (!(v == 'J' || (v == 'H' && s->lb[i] == 1))) return 0;
    int e = i + 1, b = 0; while (e < j->a && s->val[e] == '-') { e++; b++; }
    if (e < j->a && s->val[e] == 0) return 0;                     /* run not complete yet */
    if (b % 3 == 2) return 0;
    if (JRUNV == 1 && b > 0) return 0;
    if (JRUNV == 2 && b <= 3 && b > 0) return 0;
    if (v == 'J') return 1;
    s->lb[i] = 2; s->u[1]--; s->u[2]++; return feasible(s) ? 0 : 2;
}
static inline int backcourt(const Job *j, const St *s, int k) {   /* the court whose run card k (hand 0) extends or ends */
    if (k >= j->a) return -1; int i = k - 1; while (i >= 0 && s->val[i] == '-') i--; return (i < 0 || s->val[i] == 0) ? -1 : i; }
/* v20 JCC (class; bank 28-52: every hand at every trick boundary of every full-pack m0 = 2 J0-free cycle): no
   "J - - C C" (a Jack, two blanks, two courts in a row). In the long hand: tokens 0..a-1, then its tail court and
   blanks (start[a..]). jcc_fix(i): if i (a Jack, or an open court that may be one) starts the pattern -> 1 (leaf) for a
   Jack; an open court is not a Jack (lb 2; 2 if infeasible). */
static int JCC = 0;
static inline int getv(const Job *j, const St *s, int i) { if (i < j->a) return s->val[i]; unsigned char c = j->start[i]; return c == '/' ? 0 : c; }
static inline int iscourt(int v) { return v && v != '-'; }
static int jcc_fix(const Job *j, St *s, int i) {
    if (i < 0 || i >= j->a) return 0;
    int v = s->val[i]; if (!(v == 'J' || (v == 'H' && s->lb[i] == 1))) return 0;
    if (getv(j, s, i + 1) != '-' || getv(j, s, i + 2) != '-' || !iscourt(getv(j, s, i + 3)) || !iscourt(getv(j, s, i + 4))) return 0;
    if (v == 'J') return 1;
    s->lb[i] = 2; s->u[1]--; s->u[2]++; return feasible(s) ? 0 : 2;
}
/* v21 CC2: pattern "--CC-CC" (0 blank, 1 court). Rank-blind, so open courts count as courts. A window with an
   unrevealed card does not match. Long hand (tokens 0..a-1 + tail) at every reveal; every hand after a pile append. */
static int CC2 = 0; static int DIP = 0; static unsigned long long BUDGET = 0; static int SPLIT = 0;
static const char P7[7] = {0, 0, 1, 1, 0, 1, 1};
static inline int cls(int v) { return !v ? -1 : v == '-' ? 0 : 1; }
static inline int pat7(u64 B, u64 Cm) { return (B & B >> 1 & Cm >> 2 & Cm >> 3 & B >> 4 & Cm >> 5 & Cm >> 6) != 0; }
static inline int cc2_long(const St *s) { return pat7(s->mb, s->mc); }
static int cc2_app(const St *s, const Hand *w, int n0, u64 qb, u64 qc) {   /* windows touching the pile appended at n0 */
    int t = n0 < 6 ? n0 : 6; u64 B = 0, Cm = 0;
    for (int i = 0; i < t; i++) { int v = res(s, w->c[(w->h + n0 - t + i) & 63]); if (v == '-') B |= 1ULL << i; else if (v) Cm |= 1ULL << i; }
    B |= qb << t; Cm |= qc << t; return pat7(B, Cm); }
/* v21f FOLLOW (class switch): the follower's hidden cards are exactly FOLLOW ('-' blank, 'J', 'H' = an open Q/K/A,
   lb 2), then its tail court (a Jack, as in the "J-" class) and blank; e.g. FOLLOW=H-HJ-- gives the smallest hand H-HJ--J-. */
static const char *FOLLOW = NULL; static int M0MIN = 0, TAILJ = 0, PRE3 = 0;
static int NOW = 0;
/* v22f GRAM=1 (bank 30-40, every smallest hand of m0 >= 3 at every trick boundary, and the 148 new 36/38 cycles; fails only
   at 28, CCC-JCC-J-): the smallest hand reads as  C then '-' or 'J';  an inner J then '--';  the end 'J-'.  Region
   gb..ge-1 = the smallest hand's lazy tokens, then its tail court gt and blanks. Prune only when certain: a court followed
   by a known non-Jack (Q/K/A or open with lb >= 2), or a known Jack followed by a court within two cards. */
static int GRAM = 0;
static inline int gv(const Job *j, const St *s, int r, int i) { if (i < j->ge[r]) return s->val[i]; return i == j->ge[r] ? j->gt[r] : '-'; }
static inline int nonj(const St *s, int v, int i) { return v == 'Q' || v == 'K' || v == 'A' || (v == 'H' && i >= 0 && s->lb[i] >= 2); }
static int gbad(const Job *j, const St *s) {
    for (int r = 0; r < 2; r++) for (int i = j->gb[r]; i < j->ge[r]; i++) { int v = s->val[i]; if (!v) continue;
        if (v == '-') { if (GRAM < 2) continue;   /* GRAM=2: a blank follows a court, or is the second blank after a Jack; never first */
            if (i == j->gb[r]) return 1; int p1 = s->val[i - 1]; if (p1 != '-') continue;
            if (i - 2 < j->gb[r]) return 1; int p2 = s->val[i - 2]; if (!p2 || p2 == 'J' || (p2 == 'H' && s->lb[i - 2] == 1)) continue; return 1; }
        int n1 = gv(j, s, r, i + 1); if (nonj(s, n1, i + 1 < j->ge[r] ? i + 1 : -1)) return 1;
        if (v == 'J') { if (n1 && n1 != '-') return 1; int n2 = gv(j, s, r, i + 2); if (n2 && n2 != '-') return 1; } }
    return 0; }
static __thread unsigned long long LT[5][40], ST[8]; static unsigned long long STALL[8]; static unsigned long long LTALL[5][40];
static void leaf(Job *j, const St *s, int kind) {
    LT[kind][s->t < 39 ? s->t : 39]++;
    u64 w = (NOW && kind != 2) ? 1 : weight(s); j->cnt.pos += w;
    if (kind == 0) j->cnt.end += w; else if (kind == 1) j->cnt.sml += w; else if (kind == 3) j->cnt.cap += w;
    else {
        j->cnt.cyc += w; fprintf(stderr, "FOUND at position %llu\n", (unsigned long long)j->cnt.pos); char line[80]; int k = 0; line[k++] = 'C'; line[k++] = ' ';
        for (int i = 0; i <= j->N; i++) { unsigned char tk = j->start[i]; int r = tk == '/' ? '/' : res(s, tk); line[k++] = r ? r : '?'; }
        line[k++] = '\n'; line[k] = 0;
        if (j->cycn + k + 1 > j->cyccap) { j->cyccap = j->cyccap * 2 + 4096; j->cyc = realloc(j->cyc, j->cyccap); }
        memcpy(j->cyc + j->cycn, line, k + 1); j->cycn += k;
    }
}
/* SPLIT (2026-12-29): every choice point numbers its branches (0, 1, ...; a rank fix uses the penalty 1-4). A unit is a
   piece plus a path of branch numbers from its root. With SPLIT=1 and BUDGET=n, once a unit has counted n positions it
   does not enter any further branch that would search: it writes the branch as a new unit ("S piece path") instead.
   Leaf-only branches are still counted. Running a unit replays its path (only the branches on it) and then searches in
   full, so the units of a piece partition its search tree: their D/E positions and cycles add up to the unsplit run. */
static inline int ch_skip(Job *j, int idx) {         /* 1 = not this branch (replaying a path) */
    if (j->dep < j->wantn && j->want[j->dep] - '0' != idx) return 1;
    if (j->dep >= (int)sizeof j->path - 1) { fprintf(stderr, "path too deep\n"); exit(1); }
    j->path[j->dep] = (char)('0' + idx); return 0; }
static int ch_go(Job *j) {                           /* before searching the current branch: 1 = go (depth + 1), 0 = written out */
    if (SPLIT && BUDGET && j->dep >= j->wantn && j->cnt.pos >= BUDGET) {
        size_t need = j->frn + j->dep + 32;
        if (need > j->frcap) { j->frcap = need * 2 + 4096; j->fr = realloc(j->fr, j->frcap); }
        j->frn += sprintf(j->fr + j->frn, "S %d %.*s\n", j->q, j->dep + 1, j->path); j->nfr++; j->trunc = 1; return 0; }
    j->dep++; return 1; }
/* SKEL (2026-12-11): start hands must follow a court skeleton, e.g. AJQ**Q*JQ/***J*QJ ('*' = K or A; last court of each
   side = the tail court). Sound pruning only: a token's place in the court order is used only when every earlier token
   of its hand is revealed; the cycle list is filtered by the full skeleton afterwards. */
static char SK[2][32]; static int SKN[2] = {0, 0}, SKON = 0; static int SKANY = 0;   /* SKANY=1: '*' = any of Q, K, A (default: K or A) */
static int skel_bad(const Job *j, St *s, int k) {   /* 1 = prune */
    int h = k < j->a ? 0 : 1, b = h ? j->a : 0, e = h ? j->ls : j->a, c = 0;
    for (int i = b; i < k; i++) { int v = s->val[i]; if (!v) return 0; if (v != '-') c++; }
    int v = s->val[k]; if (!v) return 0;
    if (v == '-') return SKN[h] - c > e - 1 - k;          /* not enough tokens left for the remaining courts */
    if (c >= SKN[h]) return 1;
    if (SKN[h] - c - 1 > e - 1 - k) return 1;
    if (v != 'H') { char r = SK[h][c]; return r == '*' ? (SKANY ? (v != 'Q' && v != 'K' && v != 'A') : (v != 'K' && v != 'A')) : v != r; }
    char r = SK[h][c]; int pe = r == 'J' ? 1 : r == 'Q' ? 2 : r == 'K' ? 3 : r == 'A' ? 4 : (SKANY ? 4 : 3);
    if (s->lb[k] > pe) return 1;
    if (r == '*') { if (!SKANY && s->lb[k] < 3) { s->u[s->lb[k]]--; s->lb[k] = 3; s->u[3]++; } return !feasible(s); }
    s->u[s->lb[k]]--; s->val[k] = r; if (r == 'J') s->rJ--; else if (r == 'Q') s->rQ--; else if (r == 'K') s->rK--; else s->rA--;
    return !feasible(s);
}
/* No replay: the search state includes the trick in progress, and every branch resumes where it split.
   phase 0: start a trick; 1: inside the trick; 3: after the trick (checks and comparison, repeatable). */
typedef struct { St s; u64 qb, qc; unsigned char pile[64]; int ph, np, battle, paid, p, curk, curpen, sz0, sz1, pl0, pl1; } TS;
static void run(Job *j, TS *T);
/* v19: the last branch of a choice point reuses the caller's state in place (the caller never reads it again). */
static u64 SEED = 0;   /* SEED=n: another order of the branches (same tree); 0 = the usual order. Not with SPLIT / ITEMS. */
static inline int coinj(const Job *j) { u64 z = (j->cnt.pos + 1) * 0x9E3779B97F4A7C15ULL ^ SEED * 0xD1B54A32D192ED03ULL; z = (z ^ z >> 30) * 0xBF58476D1CE4E5B9ULL; z = (z ^ z >> 27) * 0x94D049BB133111EBULL; return (z ^ z >> 31) & 1; }
#define coin(k) coinj((k)->j)
static void br_rev(Job *j, TS *T, int k, int play, int w);
static void br_reveal(Job *j, TS *T, int k, int play) {
    if (SEED && coinj(j)) { TS t = *T; br_rev(j, &t, k, play, 2); br_rev(j, T, k, play, 1); } else br_rev(j, T, k, play, 3); }
static void br_rev(Job *j, TS *T, int k, int play, int w) {   /* w: 1 = the blank, 2 = the court, 3 = both */
    St *v = &T->s;
    int canH = v->rJ + v->rQ + v->rK + v->rA > v->u[1] + v->u[2] + v->u[3] + v->u[4];
    if ((w & 1) && v->nB && !ch_skip(j, 0)) {
        TS tmp, *y; if (canH) { tmp = *T; y = &tmp; } else y = T;
        y->s.val[k] = '-'; y->s.nB--; if (k < j->a) y->s.mb |= 1ULL << k;
        int r = JRUN ? jrun_fix(j, &y->s, backcourt(j, &y->s, k)) : 0;
        if (r == 0 && SKON && skel_bad(j, &y->s, k)) r = 2;
        if (r == 0 && (CC2 & 1) && k < j->a && cc2_long(&y->s)) r = 1;
        if (r == 0 && GRAM && gbad(j, &y->s)) r = 1;
        if (r == 1) leaf(j, &y->s, 1); else if (r == 0 && ch_go(j)) { run(j, y); j->dep--; } }
    if ((w & 2) && canH && !ch_skip(j, 1)) {
        /* v16: the card about to be played answers a known Jack at once: a court here is a J0 leaf, counted without play */
        if (play && J0CUT && T->battle && T->paid == 0 && (!J0LEAD || __builtin_popcountll(T->qc) == 1) && (T->curk < 0 ? T->curpen == 1 : v->val[T->curk] == 'J')) {
            v->u[1]++; if (feasible(v)) leaf(j, v, 1); return; }
        TS *y = T; y->s.val[k] = 'H'; y->s.lb[k] = 1; y->s.u[1]++; if (k < j->a) y->s.mc |= 1ULL << k;
        if (SKON && (!feasible(&y->s) || skel_bad(j, &y->s, k))) return;
        if (JSEQ) { int pq = prv(j, k), q = nxt(j, k);
            if (pq >= 0 && y->s.val[pq] == 'J') { if (feasible(&y->s)) leaf(j, &y->s, 1); return; }          /* after a Jack: blank only */
            if (pq >= 0 && y->s.val[pq] == 'H' && y->s.lb[pq] == 1) { y->s.lb[pq] = 2; y->s.u[1]--; y->s.u[2]++; }  /* a court before it: not a Jack */
            if (q < 0 || (y->s.val[q] && y->s.val[q] != '-')) {                                          /* a court after it: not a Jack */
                if (y->s.val[k] == 'H' && y->s.lb[k] == 1) { y->s.lb[k] = 2; y->s.u[1]--; y->s.u[2]++; }
                else if (y->s.val[k] == 'J') { if (feasible(&y->s)) leaf(j, &y->s, 1); return; } } }   /* rank already fixed (SKEL): a Jack here is cut, nothing else changes */
        if (!feasible(&y->s)) return;
        if (JRUN) { int r = jrun_fix(j, &y->s, backcourt(j, &y->s, k)); if (r == 1) { leaf(j, &y->s, 1); return; } if (r == 2) return;
            if (jrun_fix(j, &y->s, k) == 2) return; }
        if (JCC && k < j->a) for (int i = k - 4; i <= k - 3; i++) { int r = jcc_fix(j, &y->s, i); if (r == 1) { leaf(j, &y->s, 1); return; } if (r == 2) return; }
        if ((CC2 & 1) && k < j->a && cc2_long(&y->s)) { leaf(j, &y->s, 1); return; }
        if (GRAM && gbad(j, &y->s)) { leaf(j, &y->s, 1); return; }
        if (ch_go(j)) { run(j, y); j->dep--; } }
}
static void setrank(St *y, int k, int pe) { y->u[y->lb[k]]--; char r = RBYPEN[pe]; y->val[k] = r;
    if (r == 'J') y->rJ--; else if (r == 'Q') y->rQ--; else if (r == 'K') y->rK--; else y->rA--; }
static void br_fix(Job *j, TS *T, int k) {
    const int lo = T->s.lb[k], rv = SEED && coinj(j);
    for (int z = lo; z <= 4; z++) { int pe = rv ? lo + 4 - z : z; if (ch_skip(j, pe)) continue; TS tmp, *y; if (z < 4) { tmp = *T; y = &tmp; } else y = T;
        setrank(&y->s, k, pe); if (feasible(&y->s)) { if ((JSEQ && pe == 1 && jbad(j, &y->s, k)) || (JRUN && pe == 1 && jrun_fix(j, &y->s, k) == 1) || (JCC && pe == 1 && jcc_fix(j, &y->s, k) == 1) || (GRAM && gbad(j, &y->s))) leaf(j, &y->s, 1); else if (ch_go(j)) { run(j, y); j->dep--; } } }
}
static void run(Job *j, TS *T) {
    if (BUDGET && !SPLIT && j->cnt.pos >= BUDGET) { j->trunc = 1; return; }
    St *s = &T->s; unsigned char cur[72];   /* N <= 63 assumed for the AVX2 compare (cur and start read as 64 bytes) */
    for (;;) {
        if (T->ph == 0) { T->np = 0; T->qb = T->qc = 0; T->battle = 0; T->paid = 0; T->p = s->p; T->curk = -1; T->curpen = 0;
            T->sz0 = s->H[0].n; T->sz1 = s->H[1].n; T->pl0 = 0; T->pl1 = 0; T->ph = 1; }
        if (T->ph == 1) {
            int done = 0;
            while (!done) {
                int p = T->p; Hand *h = &s->H[p]; if (!h->n) { leaf(j, s, 0); return; }   /* a hand ran out */
                int pl0 = T->pl0 + (p == 0), pl1 = T->pl1 + (p == 1);
                if (MIDCUT && T->sz0 - pl0 < j->m0 && T->sz1 - pl1 < j->m0) { ST[0]++; leaf(j, s, 1); return; }
                if (DIP && (T->sz0 - pl0 < j->m0 - (DIP > 0 ? DIP : (j->m0 + 2) / 3) || T->sz1 - pl1 < j->m0 - (DIP > 0 ? DIP : (j->m0 + 2) / 3))) { ST[4]++; leaf(j, s, 1); return; }
                unsigned char tk = h->c[h->h]; int c = res(s, tk);
                if (!c) { br_reveal(j, T, tk - 128, 1); return; }
                if (A3CUT && c != '-' && T->battle && T->paid == 3) {   /* an Ace answered by a court after 3 blanks */
                    int isA = T->curk < 0 ? T->curpen == 4 : (s->val[T->curk] == 'A' || (s->val[T->curk] == 'H' && s->lb[T->curk] == 4));
                    if (isA) {
                        if (c == 'A') { leaf(j, s, 1); return; }
                        if (c == 'H') { int k = tk - 128;                 /* the answer must not be an Ace: fix it J/Q/K */
                            for (int pe = s->lb[k]; pe <= 3; pe++) { if (ch_skip(j, pe)) continue; TS y = *T; setrank(&y.s, k, pe); if (feasible(&y.s) && ch_go(j)) { run(j, &y); j->dep--; } }
                            return; }
                    }
                }
                pop(h); T->pl0 = pl0; T->pl1 = pl1; if (c == '-') T->qb |= 1ULL << T->np; else T->qc |= 1ULL << T->np; T->pile[T->np++] = tk;
                if (c == '-') {
                    if (!T->battle) { T->p ^= 1; continue; }
                    T->paid++;
                    if (T->curpen) { if (T->paid == T->curpen) done = 1; continue; }
                    int k = T->curk, cv = s->val[k];
                    if (cv != 'H') { T->curpen = pen((char)cv); if (T->paid == T->curpen) done = 1; continue; }
                    if (T->paid == s->lb[k]) {                       /* is the penalty paid in full? */
                        int l = s->lb[k];
                        if (!ch_skip(j, 0)) { TS y = *T; setrank(&y.s, k, l); y.curpen = l;
                          if (feasible(&y.s)) {
                              int la = T->p ? T->sz1 - T->pl1 : T->sz0 - T->pl0;   /* payer loses */
                              if ((JSEQ && l == 1 && jbad(j, &y.s, k)) || (JRUN && l == 1 && jrun_fix(j, &y.s, k) == 1) || (JCC && l == 1 && jcc_fix(j, &y.s, k) == 1) || (GRAM && gbad(j, &y.s))) leaf(j, &y.s, 1);
                              else if (QSHORT && la < j->m0) { ST[1]++; leaf(j, &y.s, la == 0 ? 0 : 1); }
                              else { y.ph = 2; if (ch_go(j)) { run(j, &y); j->dep--; } } } }
                        if (l < 4 && !ch_skip(j, 1)) { s->u[l]--; s->u[l + 1]++; s->lb[k] = l + 1; if (feasible(s)) { if (GRAM && gbad(j, s)) leaf(j, s, 1); else if (ch_go(j)) { run(j, T); j->dep--; } } }   /* v19: in place */
                        return;
                    }
                    continue;
                }
                if (J0CUT && T->battle && T->paid == 0 && (!J0LEAD || __builtin_popcountll(T->qc) == 2)) {   /* the previous court was answered at once: not a Jack */
                    if (T->curk < 0) { if (T->curpen == 1) { leaf(j, s, 1); return; } }
                    else { int pk = T->curk; if (s->val[pk] == 'J') { leaf(j, s, 1); return; }
                        if (s->val[pk] == 'H' && s->lb[pk] == 1) { s->lb[pk] = 2; s->u[1]--; s->u[2]++;
                            if (!feasible(s)) return; } }
                }
                T->battle = 1; T->paid = 0; T->p ^= 1;
                if (c == 'H') { T->curk = tk - 128; T->curpen = 0; } else { T->curk = -1; T->curpen = pen((char)c); }
            }
            T->ph = 2;
        }
        if (T->ph == 2) {                                            /* the trick is over: the pile goes to the winner */
            int p = T->p ^ 1;
            if (JALL) {   /* v18 (class): a hand ending "J -" gets a pile that starts with 1 mod 3 blanks (the Jack run is 2 mod 3) */
                Hand *w = &s->H[p];
                if (w->n >= 2) {
                    int v1 = res(s, w->c[(w->h + w->n - 1) & 63]), v2 = res(s, w->c[(w->h + w->n - 2) & 63]);
                    if (v1 == '-' && v2 == 'J') {
                        int b = 0; while (b < T->np && res(s, T->pile[b]) == '-') b++;
                        if (b % 3 != 1) { leaf(j, s, 1); return; }
                        if (JCC && b == 1 && T->np > 2 && iscourt(res(s, T->pile[2]))) { leaf(j, s, 1); return; } } } }   /* v20: no "J - - C C" */
            { int n0 = s->H[p].n; for (int i = 0; i < T->np; i++) push(&s->H[p], T->pile[i]); s->p = p; s->t++; T->ph = 3;
              if ((CC2 & 2) && cc2_app(s, &s->H[p], n0, T->qb, T->qc)) { leaf(j, s, 1); return; } }
        }
        /* ph 3: checks after the trick */
        if (!s->H[0].n || !s->H[1].n) { leaf(j, s, 0); return; }
        int m = s->H[0].n < s->H[1].n ? s->H[0].n : s->H[1].n;
        if (m < j->m0) { ST[2]++; leaf(j, s, 1); return; }
        if (m == j->m0) {
            int k = 0, p = s->p; const Hand *a = &s->H[p], *b = &s->H[p ^ 1];
            /* v20x: ring copies in at most two blocks per hand, then a 2x32-byte AVX2 compare with start: only the
               token positions that differ are visited, in order (same logic as v20 on them) */
            { int f = 64 - a->h; if (f >= a->n) memcpy(cur, a->c + a->h, a->n); else { memcpy(cur, a->c + a->h, f); memcpy(cur + f, a->c, a->n - f); } }
            k = a->n; cur[k++] = '/';
            { int f = 64 - b->h; if (f >= b->n) memcpy(cur + k, b->c + b->h, b->n); else { memcpy(cur + k, b->c + b->h, f); memcpy(cur + k + f, b->c, b->n - f); } }
            int r = 0;
            __m256i c0 = _mm256_loadu_si256((const __m256i *)cur), c1 = _mm256_loadu_si256((const __m256i *)(cur + 32));
            __m256i s0 = _mm256_loadu_si256((const __m256i *)j->start), s1 = _mm256_loadu_si256((const __m256i *)(j->start + 32));
            u64 neq = ~(((u64)(unsigned)_mm256_movemask_epi8(_mm256_cmpeq_epi8(c0, s0))) | ((u64)(unsigned)_mm256_movemask_epi8(_mm256_cmpeq_epi8(c1, s1)) << 32));
            neq &= (j->N >= 63) ? ~0ULL : ((1ULL << (j->N + 1)) - 1);
            while (neq) {
                int i = __builtin_ctzll(neq); neq &= neq - 1;
                unsigned char x = cur[i], y = j->start[i];
                int vx = x == '/' ? '/' : res(s, x), vy = y == '/' ? '/' : res(s, y);
                if (!vx) { br_reveal(j, T, x - 128, 0); return; }
                if (!vy) { br_reveal(j, T, y - 128, 0); return; }
                if (vx == 'H' || vy == 'H') {
                    int other = vx == 'H' ? vy : vx;
                    if (vx == 'H' && vy == 'H') { br_fix(j, T, x - 128); return; }
                    if (other == '-' || other == '/') { r = vx == 'H' ? 1 : -1; break; }
                    br_fix(j, T, (vx == 'H' ? x : y) - 128); return;
                }
                if (vx != vy) { r = vx < vy ? -1 : 1; break; }
            }
            if (r == 0) {
                for (int i = 0; i <= j->N; i++) { unsigned char y = j->start[i]; if (y < 128) continue;
                    int v = s->val[y - 128]; if (!v) { br_reveal(j, T, y - 128, 0); return; } if (v == 'H') { br_fix(j, T, y - 128); return; } }
                leaf(j, s, 2); return;
            }
            if (r < 0) { ST[3]++; leaf(j, s, 1); return; }
        }
        if (s->t > CAP) { leaf(j, s, 3); return; }
        T->ph = 0;
    }
}
static void __attribute__((unused)) szprint(void) { fprintf(stderr, "sizeof St %zu TS %zu\n", sizeof(St), sizeof(TS)); }
static int cmpstr(const void *a, const void *b) { return strcmp(*(char *const *)a, *(char *const *)b); }
static void dfs(Job *j, St *s) { TS T; T.s = *s; T.ph = 0; run(j, &T); }

/* COMPACT (2026-12-30, engineering only, exact): the same search as run() on a small state, played court by court instead of card by card.
   A hand = its length, court bits and hidden bits from the top, and the numbers of its known courts in order (4 bits each).
   The start word is kept the same way. Same branches in the same order, so the D and C lines are identical to run()'s.
   Used when only the cuts J0CUT, J0LEAD, JSEQ are on and nothing needs branch paths (SPLIT, ITEMS); NOCOMPACT=1 switches it off. */
static int COMPACT = 0;
typedef struct { u64 b[2], h[2], q[2], pb, pq, sb, sh, sq, lb, bad[2]; int t; unsigned short open; signed char n[2], pop[2], u[5], r[5], nB, nid, p, np, pc, x, cur, paid; } CS;
typedef struct { Job *j; const St *s0; int L0, m0, off[2]; u64 *pt[2][72]; } CJ;
/* PATTERNS=file: a start is searched only if every window of PATW places of its blank / court word (with '/' and the ends) occurs in the file. */
/* Up to two lists, PATTERNS and PATTERNS2. PMISS, PMISS2 (default 0): a start may have that many windows that are not in the list. */
/* OPENINGS=file (learned, not exact): the first cards of every trick, up to 6, as a word of _ (blank), J and c (Q, K or A). A line ends as soon as a trick begins with a word of the file.
   patterns/openings_full_6.txt: the words that occur in no known cycle of the full pack (four J, Q, K, A). Only for the full pack. */
static unsigned char FB[7][4096]; static int OPN = 0;
static void opnload(const char *f) { FILE *h = fopen(f, "r"); char w[32]; static unsigned char m[7][4096]; if (!h) exit(3); while (fscanf(h, "%31s", w) == 1) { int L = strlen(w); if (L > 6) continue; int x = 0; for (int i = 0; i < L; i++) x |= (w[i] == '_' ? 0 : w[i] == 'J' ? 1 : 2) << (2 * i); m[L][x] = 1; }
    for (int L = 1; L < 7; L++) for (int x = 0; x < 1 << (2 * L); x++) { int all = 1, or = 0; for (int i = 0; i < L; i++) if ((x >> (2 * i) & 3) == 3) or |= 1 << i; for (int q = or;; q = (q - 1) & or) { int y = x; for (int i = 0; i < L; i++) if (or >> i & 1) y = (y & ~(3 << (2 * i))) | (q >> i & 1 ? 1 : 2) << (2 * i); int bad = 0; for (int P = 1; P <= L; P++) bad |= m[P][y & ((1 << (2 * P)) - 1)]; if (!bad) { all = 0; break; } if (!q) break; } FB[L][x] = all; }
    OPN = 1; fclose(h); }
/* 1 = the first cards of the pile are an opening that is never seen, whatever the open ranks are */
static inline int opnbad(u64 pb, u64 pq, int np, u64 lb, unsigned open) { int L = np < 6 ? np : 6, x = 0; for (u64 m = pb & ((1ULL << L) - 1); m; m &= m - 1) { int i = __builtin_ctzll(m), c = pq & 15, l = lb >> (4 * c) & 15; pq >>= 4; x |= (l > 1 ? 2 : open >> c & 1 ? 3 : 1) << (2 * i); } return FB[L][x]; }
/* HANDWORDS=file (learned, not exact): every word of HW cards at the end of the winner's hand that holds the join between the old hand and the won pile, as _ (blank), J and c (Q, K or A).
   A line ends as soon as such a word is not in the file. patterns/handwords_full_8.txt (and _6): all words that occur in the known cycles of the full pack. Only for the full pack. */
static unsigned char *HWT; static int HW = 0;
static void hwload(const char *f) { FILE *h = fopen(f, "r"); char w[32]; if (!h) exit(3); while (fscanf(h, "%31s", w) == 1) { int L = strlen(w); if (!HW) { HW = L; HWT = calloc(1 << (2 * L), 1); } if (L != HW || L > 9) exit(3); int x = 0; for (int i = 0; i < L; i++) x |= (w[i] == '_' ? 0 : w[i] == 'J' ? 1 : 2) << (2 * i); HWT[x] = 1; } fclose(h);
    for (int x = 0; x < 1 << (2 * HW); x++) for (int i = 0; i < HW; i++) if ((x >> (2 * i) & 3) == 3) { HWT[x] = HWT[x ^ (2 << (2 * i))] | HWT[x ^ (1 << (2 * i))]; break; } }       /* 3 = an open rank: J or c */
/* ob, on, oq, oc: the winner's hand before the pile pb, pq, np is put under it. 1 = a word over the join is not in the file, whatever the open ranks are */
static inline int hwbad(u64 ob, int on, u64 oq, int oc, u64 pb, u64 pq, int np, u64 lb, unsigned open) { const int V = HW - 1, a = on < V ? on : V, p = np < V ? np : V; if (a + p < HW) return 0; unsigned x = 0;
    #define KIND(c) ((lb >> (4 * (c)) & 15) > 1 ? 2u : open >> (c) & 1 ? 3u : 1u)
    unsigned m = (ob >> (on - a)) & ((1u << a) - 1); int z = __builtin_popcount(m); if (z) for (oq >>= 4 * (oc - z); m; m &= m - 1) { x |= KIND(oq & 15) << (2 * __builtin_ctz(m)); oq >>= 4; }
    for (m = pb & ((1u << p) - 1); m; m &= m - 1) { x |= KIND(pq & 15) << (2 * (a + __builtin_ctz(m))); pq >>= 4; }
    const unsigned M = (1u << (2 * HW)) - 1; for (int i = 0; i + HW <= a + p; i++) if (!HWT[x >> (2 * i) & M]) return 1; return 0; }
static int PATW = 0, NLIST = 0, PW[2], PMAX[2]; static u64 (*PATS[2])[25][2][256];      /* [places before the word][place of '/'][ends with the word][bits] */
static void patload(const char *f, int miss) { int q = NLIST++; FILE *h = fopen(f, "r"); int a, b, c, d; if (!h || fscanf(h, "W %d", &PW[q]) != 1 || PW[q] < 2 || PW[q] > 14) { fprintf(stderr, "cannot read PATTERNS\n"); exit(1); }
    PATW = PW[q]; PMAX[q] = miss; PATS[q] = calloc(24, sizeof *PATS[q]); while (fscanf(h, "%d %d %d %d", &a, &b, &c, &d) == 4) PATS[q][a][b][c][d >> 6] |= 1ULL << (d & 63); fclose(h); }
static u64 *PT3[2][24][25][2]; static unsigned T3[1 << 14]; static int PART = 0;
/* Early window check (default; PART=0 switches it off): a window with hidden cards counts as unknown when no window of the file agrees with its known places.
   It loses no cycle that the check of complete windows keeps. Table index: base 3 (0 blank, 1 court, 2 hidden). */
static void ppinit(void) { for (int x = 0; x < 1 << 14; x++) { unsigned t = 0; for (int i = 13; i >= 0; i--) t = 3 * t + (x >> i & 1); T3[x] = t; }
    for (int l = 0; l < NLIST; l++) { int n = 1 << PW[l]; long z = 1; for (int i = 0; i < PW[l]; i++) z *= 3; for (int a = 0; a < 24; a++) for (int b = 0; b < 25; b++) for (int c = 0; c < 2; c++) { int any = 0; for (int q = 0; q < 256; q++) any |= PATS[l][a][b][c][q] != 0; u64 *T = calloc(z / 64 + 1, 8); PT3[l][a][b][c] = T; if (!any) continue;
        for (int w = 0; w < n; w++) if (PATS[l][a][b][c][w >> 6] >> (w & 63) & 1) for (int h = 0; h < n; h++) { unsigned t = T3[w & ~h] + 2 * T3[h]; T[t >> 6] |= 1ULL << (t & 63); } } } }
static __thread u64 *pt3[2][72];
static void patinit(CJ *k) { for (int q = 0; q < NLIST; q++) for (int i = 0; i <= k->j->N + 1; i++) { int w = PW[q], e = i - w + 1, lp = e < 0 ? -e : 0, sl = k->L0 >= e && k->L0 <= i ? k->L0 - e : w, en = i == k->j->N + 1; pt3[q][i] = PT3[q][lp][sl][en]; k->pt[q][i] = PATS[q][lp][sl][en]; } }
/* 1 = too many of the windows are not in the list. s->bad keeps the unknown windows found so far; the windows ending at the places a..b are looked at again. An unknown window stays unknown when more cards are turned over. */
static inline int patbad(const CJ *k, CS *s, int a, int b0) { const int top = k->j->N + 1; for (int q = 0; q < NLIST; q++) { const int W = PW[q]; int b = b0 == 99 ? 99 : a + W - 1; if (b > top) b = top; const u64 m = (1ULL << W) - 1; u64 B = b0 == 99 ? 0 : s->bad[q];
    for (int i = a; i <= b; i++) { if (B >> i & 1) continue; int e = i - W + 1; u64 h = e < 0 ? s->sh << -e : s->sh >> e; h &= m; u64 w = (e < 0 ? s->sb << -e : s->sb >> e) & m; int no = 0;
        if (h) { if (PART) { unsigned t = T3[w & ~h] + 2 * T3[h]; no = !(pt3[q][i][t >> 6] >> (t & 63) & 1); } } else no = !(k->pt[q][i][w >> 6] >> (w & 63) & 1);
        if (no) { B |= 1ULL << i; if (__builtin_popcountll(B) > PMAX[q]) return 1; } } s->bad[q] = B; } return 0; }
#define PATALL(k, s) (PATW && patbad(k, s, 0, 99))
#define PATAT(k, s, wp) (PATW && patbad(k, s, wp, 0))
static inline int cfeas(const CS *s) { if ((s->r[1] | s->r[2] | s->r[3] | s->r[4]) < 0) return 0; int a = s->u[4], b = a + s->u[3], c = b + s->u[2], d = c + s->u[1], R = s->r[4];
    if (a > R) return 0; R += s->r[3]; if (b > R) return 0; R += s->r[2]; if (c > R) return 0; return d <= R + s->r[1]; }
static inline int clb(const CS *s, int c) { return s->lb >> (4 * c) & 15; }
static inline void cset(CS *s, int c, int pe) { int l = clb(s, c); s->u[l]--; s->r[pe]--; s->lb += (u64)(pe - l) << (4 * c); s->open &= ~(1 << c); }
static inline void cup(CS *s, int c, int l) { s->u[l]--; s->u[l + 1]++; s->lb += 1ULL << (4 * c); }                 /* lower bound l -> l + 1 */
static inline u64 cins(u64 q, int i, int c) { u64 m = (1ULL << (4 * i)) - 1; return (q & m) | (u64)c << (4 * i) | (q & ~m) << 4; }
static inline void cleaf(CJ *k) { k->j->cnt.pos++; k->j->cnt.sml++; }
static void ccycle(CJ *k, const CS *s) { St t = *k->s0; t.nB = t.rJ = t.rQ = t.rK = t.rA = 0; memset(t.u, 0, sizeof t.u); int c = 0; for (int i = 0; i <= k->j->N; i++) { unsigned char tk = k->j->start[i]; if (tk == '/') continue; int v = '-'; if (s->sb >> i & 1) v = RBYPEN[clb(s, s->sq >> (4 * c++) & 15)]; if (tk >= 128) t.val[tk - 128] = v; } leaf(k->j, &t, 2); }
static void crun(CJ *k, CS *s, int stage);                                     /* stage 0: new trick, 1: s->x answers s->cur, 2: compare after a trick, 3: inside the lead */

/* FULL LAYOUT: every court is placed, only ranks are open. The same tree as crun() on a smaller state, and the comparison with the start is done on
   whole words: the first place where the kinds of card differ, then the first court before it with another number. */
typedef struct { u64 b[2], q[2], pb, pq, lb; unsigned short open; short t; signed char n[2], u[5], r[5]; unsigned char p, np, pc, x, cur, paid; } FS;
typedef struct { CJ *k; u64 sb, sq; int m0, L0, N; } FK;
static inline int flb(const FS *s, int c) { return s->lb >> (4 * c) & 15; }
/* RANKS (2026-12-30, exact): the comparison with the start opens cards and ranks early. If the position cannot equal the start, it can also go on undecided;
   a cycle found that way is played once more at the end and dropped if another position of it is smaller than its start.
   RANKS=1 (default): in a complete layout, a rank is opened only when more than half of its answers would be cut.
   RANKS=2: also while cards are hidden, and a hidden card is opened only when one of its answers would be cut (good for light pieces, worse for some heavy ones).
   RANKS=0: the earlier tree and its position counts. The cycles are the same in all three. */
static int RANKS = 1; static char PLAY[5][2][5][2];      /* 1 = leave the ranks open */
static void playtab(void) { for (int a = 1; a < 5; a++) for (int x = 0; x < 2; x++) for (int b = 1; b < 5; b++) for (int y = 0; y < 2; y++) { int cut = 0, all = 0; for (int i = a; i <= (x ? 4 : a); i++) for (int k = b; k <= (y ? 4 : b); k++) all++, cut += RBYPEN[i] < RBYPEN[k]; PLAY[a][x][b][y] = RANKS && 100 * cut <= 51 * all; } }
/* 1 = no position of this cycle is smaller than its start (all ranks known) */
static int fmin_ok(const FK *K, u64 lb) { FS s; memset(&s, 0, sizeof s); u64 lo = (1ULL << K->L0) - 1; int z = __builtin_popcountll(K->sb & lo); s.b[0] = K->sb & lo; s.b[1] = K->sb >> (K->L0 + 1); s.q[0] = z < 16 ? K->sq & ((1ULL << (4 * z)) - 1) : K->sq; s.q[1] = z < 16 ? K->sq >> (4 * z) : 0; s.n[0] = K->L0; s.n[1] = K->N - K->L0;
    for (long t = 0; t < CAP; t++) { u64 pb = 0, pq = 0; int np = 0, pc = 0, x = s.p, pay = 0, own = -1;
        for (;;) { if (!s.n[x]) return 0; int c = s.b[x] & 1, id = s.q[x] & 15; s.b[x] >>= 1; s.n[x]--; if (c) { s.q[x] >>= 4; pq |= (u64)id << (4 * pc++); pb |= 1ULL << np; np++; pay = lb >> (4 * id) & 15; own = x; x ^= 1; continue; } np++; if (own >= 0) { if (!--pay) break; } else x ^= 1; }
        int w = own; s.q[w] |= pq << (4 * __builtin_popcountll(s.b[w])); s.b[w] |= pb << s.n[w]; s.n[w] += np; s.p = w; int m = s.n[0] < s.n[1] ? s.n[0] : s.n[1]; if (m < K->m0) return 0; if (m > K->m0) continue;
        int p = s.p, o = p ^ 1, L = s.n[p]; char u[72], v[72]; u64 cb = s.b[p] | s.b[o] << (L + 1), cq = s.q[p]; np = __builtin_popcountll(s.b[p]); if (np < 16) cq |= s.q[o] << (4 * np); int g = 0, h = 0;
        for (int i = 0; i <= K->N; i++) { u[i] = i == L ? '/' : cb >> i & 1 ? RBYPEN[lb >> (4 * (cq >> (4 * g++) & 15)) & 15] : '-'; v[i] = i == K->L0 ? '/' : K->sb >> i & 1 ? RBYPEN[lb >> (4 * (K->sq >> (4 * h++) & 15)) & 15] : '-'; }
        int r = memcmp(u, v, K->N + 1); if (r < 0) return 0; if (!r) return 1; }
    return 0; }
/* COMPLETE LAYOUTS in registers. A = the player who must act, B = the other one; which of them is player 0 does not matter, because the start word begins with the
   hand that leads. One hand = court bits, court numbers (4 bits each, in order), cards, courts. u (courts with an open rank, by lower bound) and r (ranks not yet given away)
   are four bytes each, rank 4 in the lowest byte: one multiplication gives the sums from above, one subtraction compares all four. No recursion: a branch stores the rest
   of its answers on a small stack. Same order, same tree, same counts as before. */
typedef struct { u64 Ab, Bb, Aq, Bq, pb, pq, lb; unsigned U, R; int t; unsigned short open; unsigned char An, Bn, Ac, Bc, np, pc, cur, paid, stage; } FR;
#define SH(l) (32 - 8 * (l))
static inline int rfeas(unsigned U, unsigned R) { return ((((R * 0x01010101u) | 0x80808080u) - U * 0x01010101u) & 0x80808080u) == 0x80808080u; }
#ifdef __BMI__
#define TZ(x) ((int)__builtin_ia32_tzcnt_u64(x))
#else
#define TZ(x) ((x) ? __builtin_ctzll(x) : 64)
#endif
#define PUT(y) { (y)->Ab = Ab; (y)->Bb = Bb; (y)->Aq = Aq; (y)->Bq = Bq; (y)->pb = pb; (y)->pq = pq; (y)->lb = lb; (y)->U = U; (y)->R = R; (y)->t = t; (y)->open = open; (y)->An = An; (y)->Bn = Bn; (y)->Ac = Ac; (y)->Bc = Bc; (y)->np = np; (y)->pc = pc; (y)->cur = cur; (y)->paid = paid; }
#define SWAP { u64 z_ = Ab; Ab = Bb; Bb = z_; z_ = Aq; Aq = Bq; Bq = z_; int y_ = An; An = Bn; Bn = y_; y_ = Ac; Ac = Bc; Bc = y_; }
#define LB(c) ((int)(lb >> (4 * (c))) & 15)
static void full(CJ *k, const CS *c, int stage) {
    static __thread FR st[52]; int ns = 0; Job *j = k->j; const int m0 = k->m0, L0 = k->L0; const u64 sb = c->sb, sq = c->sq, s0 = 1ULL << L0; u64 pos = 0; const int j0 = J0CUT, j0l = J0LEAD; const u64 lim = BUDGET ? (BUDGET > j->cnt.pos ? BUDGET - j->cnt.pos : 0) : ~0ULL;
    int x = c->x; if (stage == 0 || stage == 2) x = c->p;                  /* A: who acts next; stage 0 / 2: who leads */
    u64 Ab = c->b[x], Bb = c->b[x ^ 1], Aq = c->q[x], Bq = c->q[x ^ 1], pb = c->pb, pq = c->pq, lb = c->lb; int An = c->n[x], Bn = c->n[x ^ 1], Ac = __builtin_popcountll(Ab), Bc = __builtin_popcountll(Bb);
    int np = c->np, pc = c->pc, cur = c->cur, paid = c->paid, t = c->t; unsigned open = c->open, U = 0, R = 0; for (int i = 1; i < 5; i++) { U |= (unsigned)c->u[i] << SH(i); if (c->r[i] < 0) return; R |= (unsigned)c->r[i] << SH(i); }
    if (stage == 1) goto answer; if (stage == 2) goto compare; if (stage == 3) goto lead; goto trick;
leaf: pos++;
next: if (!ns || pos >= lim) { if (ns) j->trunc = 1; j->cnt.pos += pos; j->cnt.sml += pos; return; }
    { FR *y = &st[--ns]; Ab = y->Ab; Bb = y->Bb; Aq = y->Aq; Bq = y->Bq; pb = y->pb; pq = y->pq; lb = y->lb; U = y->U; R = y->R; t = y->t; open = y->open; An = y->An; Bn = y->Bn; Ac = y->Ac; Bc = y->Bc; np = y->np; pc = y->pc; cur = y->cur; paid = y->paid; if (y->stage == 4) goto fix; }
answer:
    for (;;) { int l = LB(cur), need = l - paid, b = TZ(Ab);
        if (__builtin_expect(b < need, 1)) { Ab >>= b; An -= b; np += b; paid += b; if (An <= m0 && Bn < m0) goto leaf;
            if (j0 && paid == 0 && l == 1 && (!j0l || pc == 1)) { if (!(open >> cur & 1)) goto leaf; U += (1u << SH(2)) - (1u << SH(1)); lb += 1ULL << (4 * cur); if (!rfeas(U, R)) goto next; }
            int d = Aq & 15; Aq >>= 4; Ab >>= 1; An--; Ac--; pb |= 1ULL << np++; pq |= (u64)d << (4 * pc++); cur = d; paid = 0; if (OPN && np < 12 && opnbad(pb, pq, np, lb, open)) goto leaf; SWAP; continue; }
        if (An < need) goto leaf;
        Ab >>= need; An -= need; np += need; paid = l; if (An < m0 && Bn < m0) goto leaf;
        if (open >> cur & 1) { unsigned one = 1u << SH(l);
            if (l == 4) { if (!(R & 0xff)) goto next; U -= one; R -= one; open &= ~(1u << cur); if (!rfeas(U, R)) goto next; }
            else { unsigned U1 = U - one, R1 = R - one, U2 = U1 + (one >> 8); int ok = (R & (0xffu << SH(l))) && rfeas(U1, R1), hi = rfeas(U2, R);
                if (ok && An < m0) { pos++; ok = 0; }
                if (!ok) { if (!hi) goto next; if (pos >= lim) { j->trunc = 1; j->cnt.pos += pos; j->cnt.sml += pos; return; } U = U2; lb += 1ULL << (4 * cur); continue; }
                if (hi) { FR *y = &st[ns++]; PUT(y); y->U = U2; y->lb += 1ULL << (4 * cur); y->stage = 1; }
                U = U1; R = R1; open &= ~(1u << cur); } }
        break; }
    if (OPN && opnbad(pb, pq, np, lb, open)) goto leaf;
    if (HW && hwbad(Bb, Bn, Bq, Bc, pb, pq, np, lb, open)) goto leaf;
    if (Bc < 16) Bq |= pq << (4 * Bc); Bb |= pb << Bn; Bn += np; Bc += pc; t++; SWAP;       /* B wins the trick and leads: A = leader */
compare:
    { int m = An < Bn ? An : Bn; if (m < m0) goto leaf;
      if (m == m0) { u64 cb = Ab | Bb << (An + 1), sl = 1ULL << An, D = (cb ^ sb) | (sl ^ s0), cq = Aq | (Ac < 16 ? Bq << (4 * Ac) : 0), B = D & -D, X = cq ^ sq; int r = 0;
        if (D) { int g = __builtin_popcountll(cb & (B - 1)); if (g < 16) X &= (1ULL << (4 * g)) - 1; }
        while (X) { int g = TZ(X) >> 2, a = cq >> (4 * g) & 15, e = sq >> (4 * g) & 15, oa = open >> a & 1, oe = open >> e & 1, la = LB(a), le = LB(e);
            if (oa | oe) { if (D && PLAY[la][oa][le][oe]) { r = 2; break; } cur = oa ? a : e; goto fix; }
            if (la != le) { r = RBYPEN[la] < RBYPEN[le] ? -1 : 1; break; } X &= ~(15ULL << (4 * g)); }
        if (!r && D) { int xx = cb & B ? 2 : (sl & B) != 0, yy = sb & B ? 2 : (s0 & B) != 0; r = xx < yy ? -1 : 1; }
        if (!r) { for (int g = 0, z = __builtin_popcountll(sb); g < z; g++) { int e = sq >> (4 * g) & 15; if (open >> e & 1) { cur = e; goto fix; } }
            if (RANKS) { FK K = { k, sb, sq, m0, L0, j->N }; if (!fmin_ok(&K, lb)) goto leaf; }
            CS q; memset(&q, 0, sizeof q); q.sb = sb; q.sq = sq; q.lb = lb; ccycle(k, &q); goto next; }
        if (r < 0) goto leaf; } }
    if (t > CAP) { leaf(j, k->s0, 3); goto next; }
trick: np = 0; pb = 0; pc = 0; pq = 0;
lead: { int ix = TZ(Ab), io = TZ(Bb);
        if (ix <= io) { if (An <= ix || Bn < ix) goto leaf; Ab >>= ix; An -= ix; Bb >>= ix; Bn -= ix; np += 2 * ix; if (An <= m0 && Bn < m0) goto leaf; }
        else { if (An < io + 1 || Bn <= io) goto leaf; Ab >>= io + 1; An -= io + 1; Bb >>= io; Bn -= io; np += 2 * io + 1; if (Bn <= m0 && An < m0) goto leaf; SWAP; }
        pb = 1ULL << np++; pq = cur = Aq & 15; pc = 1; Aq >>= 4; Ab >>= 1; An--; Ac--; paid = 0; SWAP; goto answer; }
fix: { int l = LB(cur); unsigned one = 1u << SH(l); if (l < 4) { FR *y = &st[ns++]; PUT(y); y->U = U - one + (one >> 8); y->lb += 1ULL << (4 * cur); y->stage = 4; }
       if (!(R & (0xffu << SH(l)))) goto next; U -= one; R -= one; open &= ~(1u << cur); if (!rfeas(U, R)) goto next; goto compare; }
}
/* TWO WAYS (2026-12-31, exact): in a complete layout the game is played on from the start and also undone before it, on the same open ranks.
   Undoing: on a cycle every hand at a trick boundary ends with a complete won pile, i.e. with its last court and exactly that court's penalty in blanks. So the last
   pile of the leader's hand is determined: going up from its last court, an earlier court belongs to the same pile exactly when fewer blanks follow it than its
   penalty. A position before the start must obey the same rules: no hand below m0, and not smaller than the start.
   Both sides stop at the same kind of question: is the rank of an open court equal to its lower bound, or higher? The next question is the one of the undone side,
   unless the smaller hand of the played side is smaller by more than TWBIAS cards. TWOWAY=0: the earlier engine and its position counts. */
static int TWOWAY = 1; static __thread u64 TWF, TWB, TWS; static u64 TWA[3];
/* the ways to go: 0 the earlier engine, 1 the played side asks, 2 / 3 / 4 the undone side asks unless the played hand is smaller by more than 0 / 7 / 99 cards.
   After the first 1,023 layouts of a piece every 128th one (later, if the earlier engine is the best, every 2,048th) is measured with all of them; the others take the one with the least work so far (the earlier engine unless another needs less than 3/4 of its work).
   The cycles do not depend on the choice, the position counts do. ARM=0..4 fixes it. */
#define NARM 5
static const int ARMB[NARM] = {0, -99, 0, 7, 99}; static int ARM = -1; static __thread u64 ARMW[NARM], ARMN; static __thread int ARMA; static u64 ARMU[NARM];
typedef struct { u64 Ab, Bb, Aq, Bq, pb, pq, lb, b[2], q[2]; unsigned U, R; int t; unsigned short open; signed char An, Bn, Ac, Bc, np, pc, cur, paid, stage, n[2], z[2], p, c, r, st; } TW;   /* stage 1 answer, 2 compare, 4 the comparison asks, 0 trick, 3 lead, 5 paid in full? */
#define TLB(c) ((int)(s->lb >> (4 * (c))) & 15)
static inline u64 qlow(u64 q, int z) { return z < 16 ? q & ((1ULL << (4 * z)) - 1) : q; }
static inline u64 qup(u64 q, int z) { return z < 16 ? q << (4 * z) : 0; }
/* the word (cb, sl, cq) of a position against the start: -1 smaller, 0 equal, 1 larger, 2 may stay open, 3 needs the rank of *ask */
static inline int twcmp(const CJ *k, u64 sb, u64 sq, const TW *s, u64 cb, u64 sl, u64 cq, int *ask) {
    const u64 s0 = 1ULL << k->L0, D = (cb ^ sb) | (sl ^ s0), B = D & -D; u64 X = cq ^ sq; if (D) X = qlow(X, __builtin_popcountll(cb & (B - 1)));
    while (X) { int g = TZ(X) >> 2, a = cq >> (4 * g) & 15, e = sq >> (4 * g) & 15, oa = s->open >> a & 1, oe = s->open >> e & 1, la = TLB(a), le = TLB(e);
        if (oa | oe) { if (D && PLAY[la][oa][le][oe]) return 2; *ask = oa ? a : e; return 3; }
        if (la != le) return RBYPEN[la] < RBYPEN[le] ? -1 : 1; X &= ~(15ULL << (4 * g)); }
    if (!D) return 0; int x = cb & B ? 2 : (sl & B) != 0, y = sb & B ? 2 : (s0 & B) != 0; return x < y ? -1 : 1; }
/* undo tricks until a rank is asked (0) or the start is on no cycle (1). Here a hand is kept from its end: bit 0 is its last card, q the same way.
   The pile is taken from the end of the winner's hand, card by card, and every card goes back to the front of the hand it came from. */
static inline u64 rev64(u64 x) { x = (x >> 1 & 0x5555555555555555ULL) | (x & 0x5555555555555555ULL) << 1; x = (x >> 2 & 0x3333333333333333ULL) | (x & 0x3333333333333333ULL) << 2; x = (x >> 4 & 0x0f0f0f0f0f0f0f0fULL) | (x & 0x0f0f0f0f0f0f0f0fULL) << 4; return __builtin_bswap64(x); }
static inline u64 rnib(u64 x) { x = __builtin_bswap64(x); return (x >> 4 & 0x0f0f0f0f0f0f0f0fULL) | (x & 0x0f0f0f0f0f0f0f0fULL) << 4; }
static int twbcmp(const CJ *k, const TW *s, u64 rb, u64 rq, u64 cb, u64 sl, u64 cq, int nc) {    /* as twcmp, words from the end */
    const int zs = __builtin_popcountll(rb); const u64 s0 = 1ULL << (k->j->N - k->L0), D = (cb ^ rb) | (sl ^ s0), B = D ? 1ULL << (63 - __builtin_clzll(D)) : 0; u64 X; (void)zs; (void)nc;
    X = cq ^ rq; if (D) { int low = __builtin_popcountll(cb & (B | (B - 1))); X = low < 16 ? X >> (4 * low) << (4 * low) : 0; }
    while (X) { int g = (63 - __builtin_clzll(X)) >> 2, a = cq >> (4 * g) & 15, e = rq >> (4 * g) & 15, la = TLB(a), le = TLB(e); if ((s->open >> a | s->open >> e) & 1) return 2; if (la != le) return RBYPEN[la] < RBYPEN[le] ? -1 : 1; X &= ~(15ULL << (4 * g)); }
    if (!D) return 0; int x = cb & B ? 2 : (sl & B) != 0, y = rb & B ? 2 : (s0 & B) != 0; return x < y ? -1 : 1; }
static int twback(const CJ *k, u64 rb, u64 rq, TW *s) {
    if (s->st == 2) return 0; if (s->st == 1) { if ((s->open >> s->c & 1) && TLB(s->c) <= s->r) return 0; s->st = 0; }
    const u64 lb = s->lb; const unsigned open = s->open; const int m0 = k->m0; int w = s->p; u64 X = s->b[w], Y = s->b[w ^ 1], P = s->q[w], Q = s->q[w ^ 1]; int nx = s->n[w], ny = s->n[w ^ 1], cx = s->z[w], cy = s->z[w ^ 1];
    /* X: the hand of w, the winner; Y: the other hand */
    for (;;) { const int i = __builtin_ctzll(X); u64 T = X >> i >> 1, PT = P >> 4, U = Y, QU = Q; int nt = nx - i - 1, ct = cx - 1, nu = ny + i, cu = cy, own = 1, c = P & 15, bl;
        /* T, PT, nt, ct: what is left of X plus the cards given back to it; own = 1: the court c in hand belongs to w */
        int left = nt;                                     /* cards of T that are not given back */
        for (;;) {
            { T |= 1ULL << nt++; PT |= (u64)c << (4 * ct++);
            int r = TZ(T); if (r >= left) { if (left < i) return 1; own = 1; bl = left - i; left = i; T >>= bl; nt -= bl; break; }
            int d = PT & 15, l = LB(d);
            if (r >= l) { if (open >> d & 1) { s->st = 1; s->c = d; s->r = r; goto out; } own = 1; bl = r - l; T >>= bl; nt -= bl; break; }
            T >>= r; T >>= 1; PT >>= 4; ct--; nt -= r + 1; left -= r + 1; nt += r; c = d; }
            { U |= 1ULL << nu++; QU |= (u64)c << (4 * cu++);
            int r = TZ(T); if (r >= left) { if (left < i) return 1; own = 0; bl = left - i; left = i; T >>= bl; nt -= bl; break; }
            int d = PT & 15, l = LB(d);
            if (r >= l) { if (open >> d & 1) { s->st = 1; s->c = d; s->r = r; goto out; } own = 0; bl = r - l; T >>= bl; nt -= bl; break; }
            T >>= r; T >>= 1; PT >>= 4; ct--; nt -= r + 1; left -= r + 1; nu += r; c = d; }
        }
        { int a = (bl + 1) >> 1, b = bl >> 1; { const int v = -own & (bl & 1); nu += b + v; nt += b + (bl & 1) - v; } (void)a; } TWB++;
        X = T; Y = U; P = PT; Q = QU; nx = nt; ny = nu; cx = ct; cy = cu; { const u64 h = -(u64)(1 ^ own ^ (bl & 1)); const int hi = (int)h; u64 z = (X ^ Y) & h; X ^= z; Y ^= z; z = (P ^ Q) & h; P ^= z; Q ^= z; int y = (nx ^ ny) & hi; nx ^= y; ny ^= y; y = (cx ^ cy) & hi; cx ^= y; cy ^= y; w ^= hi & 1; }
        const int m = nx < ny ? nx : ny; if (m < m0) return 1; if (m > m0) continue;
        const int z = twbcmp(k, s, rb, rq, X << ny << 1 | Y, 1ULL << ny, qup(P, cy) | Q, 0); if (z < 0) return 1; if (!z) { s->st = 2; goto out; } }
out: s->p = w; s->b[w] = X; s->b[w ^ 1] = Y; s->q[w] = P; s->q[w ^ 1] = Q; s->n[w] = nx; s->n[w ^ 1] = ny; s->z[w] = cx; s->z[w ^ 1] = cy; return 0; }
/* play tricks until a rank is asked (0), the path ends (1), or a cycle is found (2) */
static int twplay(const CJ *k, u64 sb, u64 sq, TW *s) {
    const int m0 = k->m0; u64 Ab = s->Ab, Bb = s->Bb, Aq = s->Aq, Bq = s->Bq, pb = s->pb, pq = s->pq; const u64 lb = s->lb; const unsigned open = s->open, U = s->U, R = s->R; int An = s->An, Bn = s->Bn, Ac = s->Ac, Bc = s->Bc, np = s->np, pc = s->pc, cur = s->cur, paid = s->paid, t = s->t, stage;
    switch (s->stage) { case 1: case 5: goto answer; case 2: case 4: goto compare; case 3: goto lead; default: goto trick; }
answer:
    for (;;) { int l = LB(cur), need = l - paid, b = TZ(Ab);
        if (b < need) { Ab >>= b; An -= b; np += b; paid += b; if (An <= m0 && Bn < m0) return 1;
            int d = Aq & 15; Aq >>= 4; Ab >>= 1; An--; Ac--; pb |= 1ULL << np++; pq |= (u64)d << (4 * pc++); cur = d; paid = 0; if (OPN && np < 12 && opnbad(pb, pq, np, lb, open)) return 1; SWAP; continue; }
        if (An < need) return 1; Ab >>= need; An -= need; np += need; paid = l; if (An < m0 && Bn < m0) return 1;
        if (open >> cur & 1) { stage = 5; goto out; } break; }
    if (OPN && opnbad(pb, pq, np, lb, open)) return 1;
    if (HW && hwbad(Bb, Bn, Bq, Bc, pb, pq, np, lb, open)) return 1;
    if (Bc < 16) Bq |= pq << (4 * Bc); Bb |= pb << Bn; Bn += np; Bc += pc; t++; TWF++; SWAP;
compare:
    { int m = An < Bn ? An : Bn; if (m < m0) return 1; if (m == m0) { int ask, z = twcmp(k, sb, sq, s, Ab | Bb << (An + 1), 1ULL << An, Aq | qup(Bq, Ac), &ask); if (z < 0) return 1;
        if (z == 3) { cur = ask; stage = 4; goto out; }
        if (z == 0) { for (int g = 0, zz = __builtin_popcountll(sb); g < zz; g++) { int e = sq >> (4 * g) & 15; if (open >> e & 1) { cur = e; stage = 4; goto out; } } return 2; } } }
    if (t > CAP) return 1;
trick: np = 0; pb = 0; pc = 0; pq = 0;
lead: { int ix = TZ(Ab), io = TZ(Bb);
        if (ix <= io) { if (An <= ix || Bn < ix) return 1; Ab >>= ix; An -= ix; Bb >>= ix; Bn -= ix; np += 2 * ix; if (An <= m0 && Bn < m0) return 1; }
        else { if (An < io + 1 || Bn <= io) return 1; Ab >>= io + 1; An -= io + 1; Bb >>= io; Bn -= io; np += 2 * io + 1; if (Bn <= m0 && An < m0) return 1; SWAP; }
        pb = 1ULL << np++; pq = cur = Aq & 15; pc = 1; Aq >>= 4; Ab >>= 1; An--; Ac--; paid = 0; SWAP; goto answer; }
out: PUT(s); s->stage = stage; return 0; }
static u64 twlay(CJ *k, const CS *c, int stage, int arm, int dry) {   /* dry: measure only */
    const int TWBIAS = ARMB[arm]; const u64 w0 = TWF + TWB + TWS;
    static __thread TW st[52]; int ns = 0; Job *j = k->j; const u64 sb = c->sb, sq = c->sq; TW w, *s = &w; int x = stage == 0 || stage == 2 ? c->p : c->x; const u64 lim = BUDGET && !dry ? (BUDGET > j->cnt.pos ? BUDGET - j->cnt.pos : 0) : ~0ULL; u64 pos = 0;
    s->Ab = c->b[x]; s->Bb = c->b[x ^ 1]; s->Aq = c->q[x]; s->Bq = c->q[x ^ 1]; s->pb = c->pb; s->pq = c->pq; s->lb = c->lb; s->An = c->n[x]; s->Bn = c->n[x ^ 1]; s->Ac = __builtin_popcountll(s->Ab); s->Bc = __builtin_popcountll(s->Bb);
    s->np = c->np; s->pc = c->pc; s->cur = c->cur; s->paid = c->paid; s->t = c->t; s->open = c->open; s->stage = stage; s->U = s->R = 0; for (int i = 1; i < 5; i++) { s->U |= (unsigned)c->u[i] << SH(i); if (c->r[i] < 0) return 0; s->R |= (unsigned)c->r[i] << SH(i); }
    const u64 rb = rev64(sb) >> (63 - j->N), rq = rnib(sq);      /* 16 courts */
    { const int n1 = j->N - k->L0, z1 = __builtin_popcountll(rb & ((1ULL << n1) - 1)); s->b[1] = rb & ((1ULL << n1) - 1); s->b[0] = rb >> n1 >> 1; s->q[1] = qlow(rq, z1); s->q[0] = z1 < 16 ? rq >> (4 * z1) : 0; s->n[0] = k->L0; s->n[1] = n1; s->z[1] = z1; s->z[0] = 16 - z1; s->p = 0; s->st = 0; s->c = s->r = 0; }
    for (;;) { int r = arm ? twback(k, rb, rq, s) : 0; if (!r) r = twplay(k, sb, sq, s);
        if (r) { if (r == 2) { FK K = { k, sb, sq, k->m0, k->L0, j->N }; if (RANKS && !fmin_ok(&K, s->lb)) pos++; else if (!dry) { CS q; memset(&q, 0, sizeof q); q.sb = sb; q.sq = sq; q.lb = s->lb; ccycle(k, &q); } } else pos++;
        next: if (!ns || pos >= lim) { if (!dry) { if (ns) j->trunc = 1; j->cnt.pos += pos; j->cnt.sml += pos; } return TWF + TWB + TWS - w0; } w = st[--ns]; continue; }
        TWS++; int cq = s->cur; if (s->st == 1) { int mf = s->An < s->Bn ? s->An : s->Bn, mb = s->n[0] < s->n[1] ? s->n[0] : s->n[1]; if (mb <= mf + TWBIAS) cq = s->c; }
        { int l = TLB(cq); unsigned one = 1u << SH(l); int hi = l < 4 && rfeas(s->U - one + (one >> 8), s->R), ok = (s->R & (0xffu << SH(l))) && rfeas(s->U - one, s->R - one);
          if (hi && ok) st[ns++] = w; else if (!hi && !ok) goto next;
          if (hi) { TW *y = ok ? &st[ns - 1] : s; y->U += (one >> 8) - one; y->lb += 1ULL << (4 * cq); }
          if (ok) { s->U -= one; s->R -= one; s->open &= ~(1u << cq); } } } }
static void twrun(CJ *k, const CS *c, int stage) { int a = ARM;
    if (a < 0) { if (++ARMN < 1024) a = 0; else if ((ARMN & (ARMN > 32768 && ARMA == 0 ? 2047 : 127)) == 0) for (int i = 0; i < NARM; i++) ARMW[i] += twlay(k, c, stage, i, 1); a = 0; for (int i = 1; i < NARM; i++) if (ARMW[i] < (a ? ARMW[a] : ARMW[0] / 4 * 3)) a = i; ARMA = a; }
    __atomic_fetch_add(&ARMU[a], 1, __ATOMIC_RELAXED); if (a) twlay(k, c, stage, a, 0); else full(k, c, stage); }
static void cfix(CJ *k, CS *s, int c) { if (SEED && coin(k)) { int l = clb(s, c); for (int pe = 4; pe >= l; pe--) { CS y = *s; cset(&y, c, pe); if (cfeas(&y)) crun(k, &y, 2); } return; } for (int pe = clb(s, c); pe <= 4; pe++) { if (pe == 4) { cset(s, c, 4); if (cfeas(s)) crun(k, s, 2); return; } CS y = *s; cset(&y, c, pe); if (cfeas(&y)) crun(k, &y, 2); } }
static void creveal(CJ *k, CS *s, int h, int i, int stage);
static void ccourt(CJ *k, CS *s, int h, int i, int stage);
/* all courts are placed: every hidden card is a blank, filled in at once */
static inline void sall(CS *s) { if (s->r[1] + s->r[2] + s->r[3] + s->r[4] <= s->u[1] + s->u[2] + s->u[3] + s->u[4]) { s->h[0] = s->h[1] = 0; s->sh = 0; s->nB = 0; } }
static void creveal(CJ *k, CS *s, int h, int i, int stage) {                     /* the hidden card at place i of hand h: a blank, then a court */
    int wp = k->off[h] + s->pop[h] + i; u64 wb = 1ULL << wp, bb = 1ULL << i; int can = s->r[1] + s->r[2] + s->r[3] + s->r[4] > s->u[1] + s->u[2] + s->u[3] + s->u[4];
    if (SEED && s->nB && can && coin(k)) { CS y = *s; ccourt(k, &y, h, i, stage); s->h[h] ^= bb; s->sh ^= wb; s->nB--; crun(k, s, stage); return; }
    if (s->nB) { if (!can) { s->h[h] ^= bb; s->sh ^= wb; s->nB--; crun(k, s, stage); return; } CS y = *s; y.h[h] ^= bb; y.sh ^= wb; y.nB--; if (!PATAT(k, &y, wp)) crun(k, &y, stage); }
    if (!can) return;
    ccourt(k, s, h, i, stage); }
static void ccourt(CJ *k, CS *s, int h, int i, int stage) { int wp = k->off[h] + s->pop[h] + i; u64 wb = 1ULL << wp, bb = 1ULL << i;
    if (stage == 1 && J0CUT && s->paid == 0 && (!J0LEAD || s->pc == 1) && !(s->open >> s->cur & 1) && clb(s, s->cur) == 1) { s->u[1]++; if (cfeas(s)) cleaf(k); return; }
    int c = s->nid++; s->h[h] ^= bb; s->sh ^= wb; s->q[h] = cins(s->q[h], __builtin_popcountll(s->b[h] & (bb - 1)), c); s->b[h] |= bb; int si = __builtin_popcountll(s->sb & (wb - 1)); s->sq = cins(s->sq, si, c); s->sb |= wb;
    s->open |= 1 << c; s->lb |= 1ULL << (4 * c); s->u[1]++; sall(s);
    if (JSEQ) { if (wp > k->off[h] && (s->sb & wb >> 1)) { int a = s->sq >> (4 * (si - 1)) & 15; if (clb(s, a) == 1) { if (!(s->open >> a & 1)) { if (cfeas(s)) cleaf(k); return; } cup(s, a, 1); } }
        if (s->sb & wb << 1) cup(s, c, 1); }
    if (cfeas(s) && !(PATW && (s->sh ? patbad(k, s, wp, wp + PATW - 1) : patbad(k, s, 0, 99)))) crun(k, s, stage); }
/* The hidden card at place i of hand h: the court is searched on a copy, then the card becomes a blank in place and the caller goes on (1), or
   nothing is left to do (0). */
static inline int inplace(CJ *k, CS *s, int h, int i, int stage) {
    int can = s->r[1] + s->r[2] + s->r[3] + s->r[4] > s->u[1] + s->u[2] + s->u[3] + s->u[4];
    if (!s->nB) { if (can) ccourt(k, s, h, i, stage); return 0; }
    if (can) { CS y = *s; ccourt(k, &y, h, i, stage); if (k->j->trunc) return 0; }
    s->h[h] ^= 1ULL << i; s->sh ^= 1ULL << (k->off[h] + s->pop[h] + i); s->nB--; return !PATAT(k, s, k->off[h] + s->pop[h] + i); }
/* the same test in the lazy search: not made while a card near the end of the hand is hidden */
static inline int HWC(const CS *s, int w) { int a = s->n[w] < HW - 1 ? s->n[w] : HW - 1; if (s->n[w] && s->h[w] >> (s->n[w] - a)) return 0; return hwbad(s->b[w], s->n[w], s->q[w], __builtin_popcountll(s->b[w]), s->pb, s->pq, s->np, s->lb, s->open); }
static void crun(CJ *k, CS *s, int stage) {
    if (!SEED && !(s->h[0] | s->h[1])) { if (TWOWAY) twrun(k, s, stage); else full(k, s, stage); return; }
    Job *j = k->j; const int m0 = k->m0; if (BUDGET && j->cnt.pos >= BUDGET) { j->trunc = 1; return; }
    if (stage == 1) goto answer; if (stage == 2) goto compare; if (stage == 3) goto lead;
    for (;;) {
        s->np = 0; s->pb = 0; s->pc = 0; s->x = s->p;
    lead: { int x = s->x, o = x ^ 1; u64 ex = s->b[x] | s->h[x], eo = s->b[o] | s->h[o]; int ix = ex ? __builtin_ctzll(ex) : 98, io = eo ? __builtin_ctzll(eo) : 98, f, kx, ko; if (ix <= io) f = x, kx = ko = ix; else f = o, kx = io + 1, ko = io;
          if (s->n[x] < kx || s->n[o] < ko || !s->n[f]) { cleaf(k); return; }
          s->b[x] >>= kx; s->h[x] >>= kx; s->n[x] -= kx; s->pop[x] += kx; s->b[o] >>= ko; s->h[o] >>= ko; s->n[o] -= ko; s->pop[o] += ko; s->np += kx + ko; s->x = f;
          if (s->n[f] - 1 < m0 && s->n[f ^ 1] < m0) { cleaf(k); return; }
          if (s->h[f] & 1) { if (SEED) { creveal(k, s, f, 0, 3); return; } if (!inplace(k, s, f, 0, 3)) return; goto lead; }
          s->pb = 1ULL << s->np++; s->pq = s->cur = s->q[f] & 15; s->pc = 1; s->q[f] >>= 4; s->b[f] >>= 1; s->h[f] >>= 1; s->n[f]--; s->pop[f]++; s->x = f ^ 1; s->paid = 0; }
    answer:
        for (;;) { int x = s->x, c = s->cur, l = clb(s, c), op = s->open >> c & 1, need = l - s->paid; u64 e = s->b[x] | s->h[x]; int b = e ? __builtin_ctzll(e) : 99;     /* need: blanks until the penalty l is paid */
            if (b >= need) { if (s->n[x] < need) { cleaf(k); return; }
                s->b[x] >>= need; s->h[x] >>= need; s->n[x] -= need; s->pop[x] += need; s->np += need; s->paid = l; if (s->n[0] < m0 && s->n[1] < m0) { cleaf(k); return; }
                if (!op) break;
                if (l == 4) { cset(s, c, 4); if (!cfeas(s)) return; break; }
                if (s->n[x] < m0) { s->u[l]--; s->r[l]--; int ok = cfeas(s); s->u[l]++; s->r[l]++; if (ok) cleaf(k); }       /* paid in full: the payer is too short */
                else { CS y = *s; cset(&y, c, l); if (cfeas(&y) && !(OPN && opnbad(y.pb, y.pq, y.np, y.lb, y.open) && (cleaf(k), 1)) && !(HW && HWC(&y, x ^ 1) && (cleaf(k), 1))) { int w = x ^ 1; y.b[w] |= y.pb << y.n[w]; y.q[w] |= y.pq << (4 * __builtin_popcountll(s->b[w])); y.n[w] += y.np; y.p = w; y.t++; crun(k, &y, 2); } }
                cup(s, c, l); if (!cfeas(s)) return; if (BUDGET && j->cnt.pos >= BUDGET) { j->trunc = 1; return; } continue; }
            s->b[x] >>= b; s->h[x] >>= b; s->n[x] -= b; s->pop[x] += b; s->np += b; s->paid += b;
            if (s->n[x] - 1 < m0 && s->n[x ^ 1] < m0) { cleaf(k); return; }
            if (s->h[x] & 1) { if (SEED) { creveal(k, s, x, 0, 1); return; }
                if (!op && l - s->paid == 1 && s->n[x] <= m0 && s->nB) {                  /* last chance: a blank here ends the trick with a hand below m0 */
                    int can = s->r[1] + s->r[2] + s->r[3] + s->r[4] > s->u[1] + s->u[2] + s->u[3] + s->u[4]; int cut = 0; if (PATW) { CS y = *s; int wp = k->off[x] + s->pop[x]; y.sh ^= 1ULL << wp; cut = patbad(k, &y, wp, wp + PATW - 1); } if (!cut) cleaf(k); if (can) ccourt(k, s, x, 0, 1); return; }
                if (!inplace(k, s, x, 0, 1)) return; continue; }
            if (J0CUT && s->paid == 0 && l == 1 && (!J0LEAD || s->pc == 1)) { if (!op) { cleaf(k); return; } cup(s, c, 1); if (!cfeas(s)) return; }
            int d = s->q[x] & 15; s->q[x] >>= 4; s->b[x] >>= 1; s->h[x] >>= 1; s->n[x]--; s->pop[x]++; s->pb |= 1ULL << s->np++; s->pq |= (u64)d << (4 * s->pc); s->pc++; s->cur = d; s->x = x ^ 1; s->paid = 0; if (OPN && s->np < 12 && opnbad(s->pb, s->pq, s->np, s->lb, s->open)) { cleaf(k); return; } }
        if (OPN && opnbad(s->pb, s->pq, s->np, s->lb, s->open)) { cleaf(k); return; }
        if (HW && HWC(s, s->x ^ 1)) { cleaf(k); return; }
        { int w = s->x ^ 1; s->q[w] |= s->pq << (4 * __builtin_popcountll(s->b[w])); s->b[w] |= s->pb << s->n[w]; s->n[w] += s->np; s->p = w; s->t++; }
    compare:
        { int m = s->n[0] < s->n[1] ? s->n[0] : s->n[1]; if (m < m0) { cleaf(k); return; }
          if (m == m0) { int p = s->p, o = p ^ 1, L = s->n[p], np = __builtin_popcountll(s->b[p]); u64 cb = s->b[p] | s->b[o] << (L + 1), ch = s->h[p] | s->h[o] << (L + 1), sl = 1ULL << L, s0 = 1ULL << k->L0, M = cb | s->sb | ch | s->sh | sl | s0, cq = s->q[p] | (np < 16 ? s->q[o] << (4 * np) : 0); int r = 0;
            const int ne = RANKS > 1 && !SEED && (((cb ^ s->sb) & ~ch & ~s->sh) | (sl ^ s0));      /* 1 = this position cannot equal the start, whatever is hidden */
            while (M) { int i = __builtin_ctzll(M); u64 B = 1ULL << i; M &= M - 1;
                if (ch & B) { int h = i < L ? p : o, a = i < L ? i : i - L - 1; if (k->off[h] + s->pop[h] + a == i) continue; if (ne && !(s->sh & B) && !(s->sb & B) && i != k->L0) { r = 2; break; } if (SEED) { creveal(k, s, h, a, 2); return; } if (!inplace(k, s, h, a, 2)) return; goto compare; }
                if (s->sh & B) { if (ne && (cb & B)) { r = 2; break; } int h = i > k->L0, a = i - k->off[h] - s->pop[h]; if (SEED) { creveal(k, s, h, a, 2); return; } if (!inplace(k, s, h, a, 2)) return; goto compare; }
                int x = cb & B ? 2 : i == L, y = s->sb & B ? 2 : i == k->L0;
                if (x == 2 && y == 2) { int a = cq >> (4 * __builtin_popcountll(cb & (B - 1))) & 15, b = s->sq >> (4 * __builtin_popcountll(s->sb & (B - 1))) & 15; if (a == b) continue; if (ne && ((s->open >> a | s->open >> b) & 1) && PLAY[clb(s, a)][s->open >> a & 1][clb(s, b)][s->open >> b & 1]) { r = 2; break; } if (s->open >> a & 1) { cfix(k, s, a); return; } if (s->open >> b & 1) { cfix(k, s, b); return; }
                    int va = RBYPEN[clb(s, a)], vb = RBYPEN[clb(s, b)]; if (va != vb) { r = va < vb ? -1 : 1; break; } continue; }
                if (x == y) continue; r = x < y ? -1 : 1; break; }
            if (!r) { int i = s->sh ? __builtin_ctzll(s->sh) : 99; for (int g = 0, z = __builtin_popcountll(s->sb); g < z; g++) { int c = s->sq >> (4 * g) & 15; if (!(s->open >> c & 1)) continue; u64 v = s->sb; for (int q = 0; q < g; q++) v &= v - 1; if (__builtin_ctzll(v) < i) { cfix(k, s, c); return; } break; }
                if (i < 99) { int h = i > k->L0, a = i - k->off[h] - s->pop[h]; if (SEED) { creveal(k, s, h, a, 2); return; } if (!inplace(k, s, h, a, 2)) return; goto compare; } if (RANKS) { FK K = { k, s->sb, s->sq, k->m0, k->L0, j->N }; if (!fmin_ok(&K, s->lb)) { cleaf(k); return; } } ccycle(k, s); return; }
            if (r < 0) { cleaf(k); return; } } }
        if (s->t > CAP) { leaf(j, k->s0, 3); return; }
    }
}
static void compact(Job *j, const St *s) { CJ k; CS c; memset(&c, 0, sizeof c); k.j = j; k.s0 = s; k.m0 = j->m0; k.off[0] = 0; int h = 0, i0 = 0;
    for (int i = 0; i <= j->N; i++) { unsigned char tk = j->start[i]; if (tk == '/') { k.L0 = i; k.off[1] = i + 1; h = 1; i0 = i + 1; continue; } c.n[h]++; int v = res(s, tk); if (v == '-') continue; if (!v) { c.sh |= 1ULL << i; c.h[h] |= 1ULL << (i - i0); continue; }
        int d = c.nid++, l = v == 'H' ? s->lb[tk - 128] : pen((char)v); c.sq |= (u64)d << (4 * __builtin_popcountll(c.sb)); c.sb |= 1ULL << i; c.q[h] |= (u64)d << (4 * __builtin_popcountll(c.b[h])); c.b[h] |= 1ULL << (i - i0); if (v == 'H') c.open |= 1 << d; c.lb |= (u64)l << (4 * d); }
    c.nB = s->nB; for (int i = 1; i <= 4; i++) c.u[i] = s->u[i]; c.r[1] = s->rJ; c.r[2] = s->rQ; c.r[3] = s->rK; c.r[4] = s->rA; c.p = s->p; sall(&c); memset(ARMW, 0, sizeof ARMW); ARMN = 0; ARMA = 0; patinit(&k); if (!PATALL(&k, &c)) crun(&k, &c, 0); }
int main(int argc, char **argv) {
    if (getenv("SIZES")) szprint();
    int n = atoi(argv[1]); MIDCUT = getenv("NOMIDCUT") == NULL; QSHORT = getenv("NOQSHORT") == NULL; if (getenv("COURTS")) CC = atoi(getenv("COURTS")); LEADCUT = getenv("NOLEADCUT") == NULL;
    /* J0LEAD (2026-12-29, as in skel_j0/lazycensus_skel_j0lead.c): J0 only for a Jack that OPENS the trick (the first court in the
       pile) answered at once by a court; a Jack played while paying an earlier court may be answered at once (the two J0
       families of the full pack break J0 only that way). JSEQ, JRUN, JCC stay separate switches. */
    J0LEAD = getenv("J0LEAD") != NULL; J0CUT = J0LEAD || getenv("J0CUT") != NULL; JSEQ = J0CUT && getenv("JSEQ") != NULL; JRUN = JSEQ && getenv("JRUN") != NULL; JRUNV = getenv("JRUNV") ? atoi(getenv("JRUNV")) : 0; JALL = J0CUT && getenv("JALL") != NULL; JCC = JSEQ && getenv("JCC") != NULL; CC2 = getenv("CC2") ? atoi(getenv("CC2")) : 0; fprintf(stderr, "CC2 %d\n", CC2); fprintf(stderr, "JCC %d\n", JCC); fprintf(stderr, "JALL %d\n", JALL); fprintf(stderr, "JRUN %d\n", JRUN); ONLYJJ = getenv("ONLYJJ") != NULL; A3CUT = getenv("A3CUT") != NULL; PREFIX = getenv("PREFIX") ? atoi(getenv("PREFIX")) : 0; if (getenv("M0MAX")) M0MAX = atoi(getenv("M0MAX"));
    fprintf(stderr, "J0LEAD %d\n", J0LEAD); fprintf(stderr, "class cuts: J0CUT %d ONLYJJ %d (not proved; cut positions are counted as 'smaller')\n", J0CUT, ONLYJJ);
    for (int i = 0; i < 64; i++) { C[i][0] = 1; for (int k = 1; k <= i; k++) C[i][k] = C[i - 1][k - 1] + (k < i ? C[i - 1][k] : 0); }
    const char courts[4] = {'J', 'Q', 'K', 'A'}; const char F3[2] = {'-', 'H'};
    NOW = getenv("NOWEIGHT") != NULL; FOLLOW = getenv("FOLLOW"); if (getenv("M0MIN")) M0MIN = atoi(getenv("M0MIN")); TAILJ = getenv("TAILJ") != NULL; PRE3 = getenv("PRE3") != NULL; GRAM = getenv("GRAM") ? atoi(getenv("GRAM")) : 0; if (FOLLOW) fprintf(stderr, "FOLLOW %s\n", FOLLOW);
    if (getenv("SEED")) SEED = strtoull(getenv("SEED"), 0, 10);
    if (SEED && (getenv("SPLIT") || getenv("ITEMS"))) { fprintf(stderr, "SEED does not work with SPLIT or ITEMS\n"); return 1; }
    if (getenv("OPENINGS")) opnload(getenv("OPENINGS")); if (getenv("HANDWORDS")) hwload(getenv("HANDWORDS"));
    if (getenv("PATTERNS")) { patload(getenv("PATTERNS"), getenv("PMISS") ? atoi(getenv("PMISS")) : 0); if (getenv("PATTERNS2")) patload(getenv("PATTERNS2"), getenv("PMISS2") ? atoi(getenv("PMISS2")) : 0); PART = !(getenv("PART") && atoi(getenv("PART")) == 0); if (PART) ppinit(); }
    if (getenv("TWOWAY")) TWOWAY = atoi(getenv("TWOWAY")); if (J0CUT || J0LEAD) TWOWAY = 0; if (getenv("ARM")) ARM = atoi(getenv("ARM")); RANKS = getenv("RANKS") ? atoi(getenv("RANKS")) : 1; playtab(); DIP = getenv("DIP") ? atoi(getenv("DIP")) : 0; BUDGET = getenv("BUDGET") ? (strpbrk(getenv("BUDGET"), "eE.") ? (u64)atof(getenv("BUDGET")) : strtoull(getenv("BUDGET"), 0, 10)) : 0; SPLIT = getenv("SPLIT") != NULL; int SPLITK = getenv("SPLITK") ? atoi(getenv("SPLITK")) : 0; COMPACT = getenv("NOCOMPACT") == NULL && NOW && !SPLIT && !DIP && !JRUN && !JCC && !CC2 && !JALL && !GRAM && !A3CUT && MIDCUT && QSHORT && !getenv("SKEL") && !getenv("ITEMS") && CC == 4 && n <= 62;
    char SKT[2] = {0, 0};
    SKANY = getenv("SKANY") != NULL; if (getenv("SKEL")) { const char *w = getenv("SKEL"); const char *sl = strchr(w, '/'); SKON = 1;
        int l0 = sl - w, l1 = strlen(sl + 1); memcpy(SK[0], w, l0 - 1); SKN[0] = l0 - 1; SKT[0] = w[l0 - 1];
        memcpy(SK[1], sl + 1, l1 - 1); SKN[1] = l1 - 1; SKT[1] = sl[l1]; fprintf(stderr, "SKEL %s|%c / %s|%c\n", SK[0], SKT[0], SK[1], SKT[1]); }
    size_t jcap = 1 << 16; int (*jobs)[6] = malloc(jcap * sizeof *jobs); int nj = 0;
    for (int x = 0; x < 4; x++) for (int y = 0; y < 4; y++) {
        if (ONLYJJ && (x || y)) continue;
        if (SKON && (courts[x] != SKT[0] || courts[y] != SKT[1])) continue;
        int bl = n - 4 * CC - pen(courts[x]) - pen(courts[y]); if (bl < 0) continue;
        int ls = n - 2 - pen(courts[x]) - pen(courts[y]);
        for (int a = 0; a <= ls; a++) {
            int h0 = a + 1 + pen(courts[x]), h1 = ls - a + 1 + pen(courts[y]), m0 = h0 < h1 ? h0 : h1;
            if (m0 > M0MAX || m0 < M0MIN) continue;                                   /* class switch: skipped, not counted */
            if (PRE3 && m0 >= 3 && h0 <= h1) continue;   /* v22f PRE3: canonical m0 >= 3 starts have hand 0 long (census 34-40) */
            if (TAILJ && m0 >= 3 && ((h0 <= h1 && courts[x] != 'J') || (h1 <= h0 && courts[y] != 'J'))) continue;   /* v22f tail cut */
            if (FOLLOW && (ls - a != (int)strlen(FOLLOW) || courts[y] != 'J' || h0 < h1)) continue;
            int K0 = (LEADCUT && h0 <= h1) ? (a > 0) : (a < SPLITK ? a : SPLITK); if (K0 < 1 && a > 0) K0 = 1;
            for (int f0 = (a > 0 ? 0 : -1); f0 < (a > 0 ? (1 << K0) : 0); f0++) for (int f1 = (a < ls && !FOLLOW ? 0 : -1); f1 < (a < ls && !FOLLOW ? 2 : 0); f1++) {
                if (PRE3 && m0 >= 3) {   /* v22f PRE3 (census 34-42 canonical starts): hand 0 starts with a blank run 2 mod 3, a court,
                                            a blank run 1 mod 3, a court (42: 1,552 "--C-C" + 38 "--C-------C") */
                    int st = 0, run = 0, bad = 0, L0 = a + 1 + pen(courts[x]);
                    for (int i = 0; i < L0 && st < 2; i++) { int v = i < a ? (i < K0 && f0 >= 0 ? (f0 >> i) & 1 : -1) : (i == a ? 1 : 0);
                        if (v < 0) break; if (v == 0) { run++; continue; }
                        if (run % 3 != (st == 0 ? 2 : 1)) { bad = 1; break; } st++; run = 0; }
                    if (bad) continue; }
                if (PREFIX && f0 >= 0 && h0 > h1) { int r = 0; while (r < K0 && !((f0 >> r) & 1)) r++;
                    if (r < K0 && (r < 2 || (PREFIX != 9 && r % 3 != 2))) continue;     /* PREFIX=9: only r >= 2 */          /* first court inside the preset: r is known */
                    if (r == K0 && K0 < 2) continue;
                    if (PREFIX >= 2 && PREFIX != 9 && r < K0) { int r2 = 0, i = r + 1; while (i < K0 && !((f0 >> i) & 1)) { r2++; i++; }
                        if (i < K0) { static const char *ok2[21] = {[2] = "1235", [5] = "012", [8] = "1248", [14] = "1", [17] = "01", [20] = "2"};
                            int good = 0; const char *o = r < 21 ? ok2[r] : 0;
                            if (r == 8 && (r2 == 9 || r2 == 10)) good = 1;
                            if (o) for (; *o; o++) if (*o - '0' == r2) good = 1;
                            if (!good) continue; } } }
                if ((size_t)nj == jcap) { jcap *= 2; jobs = realloc(jobs, jcap * sizeof *jobs); }
                jobs[nj][0] = x; jobs[nj][1] = y; jobs[nj][2] = a; jobs[nj][3] = f0; jobs[nj][4] = f1; jobs[nj][5] = K0; nj++; }
        }
    }
    static Cnt tot[4][4]; static char *cycall[4][4]; static size_t cyclen[4][4];
    double t0 = omp_get_wtime(); int doneJ = 0; double Wd = 0; int skipped = 0; double W = 0; (void)W;
    fprintf(stderr, "size %d: %d units\n", n, nj);
    if (getenv("UNITOF")) { char t0, t1; int ua, uf0, uf1; if (sscanf(getenv("UNITOF"), " %c %c %d %d %d", &t0, &t1, &ua, &uf0, &uf1) == 5)
        for (int q = 0; q < nj; q++) if (courts[jobs[q][0]] == t0 && courts[jobs[q][1]] == t1 && jobs[q][2] == ua && jobs[q][3] == uf0 && jobs[q][4] == uf1) printf("piece %d\n", q);
        return 0; }
    const char *SUB = getenv("SUB"); const int KSUB = SUB ? (int)strlen(SUB) : 0;      /* a subpiece: the next places of the first hand after the SPLITK preset ones */
    if (SUB) { if (KSUB < 1 || KSUB > 30 || strspn(SUB, "bc") != (size_t)KSUB || !getenv("UFIRST") || !getenv("ULAST") || atoi(getenv("UFIRST")) != atoi(getenv("ULAST"))) { fprintf(stderr, "SUB needs 1 to 30 letters b or c, and one piece (UFIRST = ULAST)\n"); return 1; } fprintf(stderr, "SUB %s\n", SUB); }
    int USTEP = getenv("USTEP") ? atoi(getenv("USTEP")) : 1;
    int UOFF = getenv("UOFF") ? atoi(getenv("UOFF")) : 0;
    int UF = getenv("UFIRST") ? atoi(getenv("UFIRST")) : 0, UL = getenv("ULAST") ? atoi(getenv("ULAST")) : nj - 1;
    fprintf(stderr, "pieces %d..%d of %d\n", UF, UL, nj);
    /* RESUME=file: skip the pieces that already have a D line in that file (an earlier, interrupted run) */
    char *skip = calloc(nj, 1);
    if (getenv("RESUME")) { FILE *rf = fopen(getenv("RESUME"), "r"); char ln[4096]; int sk = 0;
        if (rf) { while (fgets(ln, sizeof ln, rf)) { int pq; if (ln[0] == 'D' && sscanf(ln + 1, "%d", &pq) == 1 && pq >= 0 && pq < nj && !skip[pq]) { skip[pq] = 1; sk++; } } fclose(rf); }
        fprintf(stderr, "resume: %d pieces already done\n", sk); }
    /* RETRY=file: run only the pieces whose D line in that file ends in T (stopped by the budget); give a larger BUDGET.
       Combines with RESUME (the output file of the retry run). */
    if (getenv("RETRY")) { FILE *rf = fopen(getenv("RETRY"), "r"); char ln[4096]; char *want = calloc(nj, 1); int nw = 0;
        if (rf) { while (fgets(ln, sizeof ln, rf)) { int pq; size_t L = strlen(ln); while (L && (ln[L-1] == '\n' || ln[L-1] == '\r' || ln[L-1] == ' ')) L--;
            if (ln[0] == 'D' && L >= 2 && ln[L-1] == 'T' && ln[L-2] == ' ' && sscanf(ln + 1, "%d", &pq) == 1 && pq >= 0 && pq < nj && !want[pq]) { want[pq] = 1; nw++; } } fclose(rf); }
        for (int q = 0; q < nj; q++) if (!want[q]) skip[q] = 1;
        free(want); fprintf(stderr, "retry: %d pieces stopped by the budget\n", nw); }
    /* PIECES=file: run only the pieces in that file, one number per line (tasks of the cycle map) */
    if (getenv("PIECES")) { FILE *rf = fopen(getenv("PIECES"), "r"); int pq, nw = 0; char *want = calloc(nj, 1); if (!rf) { fprintf(stderr, "cannot read PIECES\n"); return 1; }
        while (fscanf(rf, "%d", &pq) == 1) if (pq >= 0 && pq < nj && !want[pq]) { want[pq] = 1; nw++; } fclose(rf);
        for (int q = 0; q < nj; q++) if (!want[q]) skip[q] = 1;
        free(want); fprintf(stderr, "pieces from a file: %d\n", nw); }
    /* units: whole pieces, or (ITEMS=file) the "S piece path" lines written by a split run; RESUME skips the units that
       already have a D line (pieces) or an E line (items) in that file */
    typedef struct { int q; char *path; } Unit; Unit *units = malloc(sizeof(Unit) * (size_t)(nj + 1)); size_t nu = 0, ucap = nj + 1;
    if (getenv("ITEMS")) {
        char **dn = 0; size_t ndn = 0, cdn = 0; static char ln[8192];
        if (getenv("RESUME")) { FILE *rf = fopen(getenv("RESUME"), "r");
            if (rf) { while (fgets(ln, sizeof ln, rf)) { int pq; char pa[2048]; if (ln[0] == 'E' && sscanf(ln + 1, "%d %2047s", &pq, pa) == 2) {
                if (ndn == cdn) { cdn = cdn * 2 + 1024; dn = realloc(dn, cdn * sizeof *dn); }
                char *key = malloc(strlen(pa) + 16); sprintf(key, "%d %s", pq, pa); dn[ndn++] = key; } } fclose(rf); }
            qsort(dn, ndn, sizeof *dn, cmpstr); }
        FILE *f = fopen(getenv("ITEMS"), "r"); if (!f) { fprintf(stderr, "cannot read ITEMS\n"); return 1; }
        size_t sk = 0;
        while (fgets(ln, sizeof ln, f)) { int pq; char pa[2048]; if (ln[0] != 'S' || sscanf(ln + 1, "%d %2047s", &pq, pa) != 2 || pq < 0 || pq >= nj) continue;
            if (pq < UF || pq > UL || (USTEP > 1 && pq % USTEP != UOFF)) continue;
            if (ndn) { char key[2100]; sprintf(key, "%d %s", pq, pa); char *kp = key; if (bsearch(&kp, dn, ndn, sizeof *dn, cmpstr)) { sk++; continue; } }
            if (nu == ucap) { ucap *= 2; units = realloc(units, ucap * sizeof *units); }
            units[nu].q = pq; units[nu].path = strdup(pa); nu++; }
        fclose(f); fprintf(stderr, "items: %zu to run, %zu already done\n", nu, sk);
    } else for (int q = 0; q < nj; q++) {
        if (q < UF || q > UL) continue;
        if (USTEP > 1 && q % USTEP != UOFF) continue;
        if (skip[q]) continue;
        units[nu].q = q; units[nu].path = NULL; nu++; }
    #pragma omp parallel for schedule(dynamic, 1)
    for (size_t ui = 0; ui < nu; ui++) {
        int q = units[ui].q; const char *upath = units[ui].path;
        int x = jobs[q][0], y = jobs[q][1], a = jobs[q][2], f0 = jobs[q][3], f1 = jobs[q][4], K0 = jobs[q][5]; char c1 = courts[x], c2 = courts[y];
        St s; memset(&s, 0, sizeof s);
        s.nB = n - 4 * CC - pen(c1) - pen(c2); s.rJ = CC - (c1 == 'J') - (c2 == 'J');
        s.rQ = CC - (c1 == 'Q') - (c2 == 'Q'); s.rK = CC - (c1 == 'K') - (c2 == 'K'); s.rA = CC - (c1 == 'A') - (c2 == 'A');
        int ls = s.nB + s.rJ + s.rQ + s.rK + s.rA;
        Job j; memset(&j, 0, sizeof j); j.N = n; j.a = a; j.ls = ls; int k = 0; j.q = q; j.want = upath; j.wantn = upath ? (int)strlen(upath) : 0;
        for (int i = 0; i < a; i++) { push(&s.H[0], 128 + i); j.start[k++] = 128 + i; }
        push(&s.H[0], c1); j.start[k++] = c1; for (int i = 0; i < pen(c1); i++) { push(&s.H[0], '-'); j.start[k++] = '-'; }
        j.start[k++] = '/';
        for (int i = a; i < ls; i++) { push(&s.H[1], 128 + i); j.start[k++] = 128 + i; }
        push(&s.H[1], c2); j.start[k++] = c2; for (int i = 0; i < pen(c2); i++) { push(&s.H[1], '-'); j.start[k++] = '-'; }
        int ok = 1;
        if (f0 >= 0) for (int i = 0; i < K0 + (KSUB < a - K0 ? KSUB : a - K0); i++) { char v = i < K0 ? F3[(f0 >> i) & 1] : F3[SUB[i - K0] == 'c']; s.val[i] = v;
            if (v == '-') { if (!s.nB--) ok = 0; } else { s.lb[i] = 1; s.u[1]++; if (!feasible(&s)) ok = 0; } }
        if (f1 >= 0) { char v = F3[f1]; s.val[a] = v;
            if (v == '-') { if (!s.nB--) ok = 0; } else { s.lb[a] = 1; s.u[1]++; if (!feasible(&s)) ok = 0; } }
        if (FOLLOW) for (int i = a; i < ls; i++) { char v = FOLLOW[i - a]; s.val[i] = v;
            if (v == '-') { if (!s.nB--) ok = 0; } else if (v == 'J') { if (!s.rJ--) ok = 0; } else { s.val[i] = 'H'; s.lb[i] = 2; s.u[2]++; if (!feasible(&s)) ok = 0; } }
        if (s.nB < 0) ok = 0;
        if (SKON && ok) for (int i = 0; i < ls && ok; i++) if (s.val[i] && skel_bad(&j, &s, i)) ok = 0;
        if (JSEQ) for (int i = 0; i < ls; i++) if (s.val[i] == 'H' && s.lb[i] == 1) { int q = nxt(&j, i);   /* preset courts before a court: not Jacks */
            if (q < 0 || (s.val[q] && s.val[q] != '-')) { s.lb[i] = 2; s.u[1]--; s.u[2]++; if (!feasible(&s)) ok = 0; } }
        if (JRUN && ok) for (int i = 0; i < a; i++) if (jrun_fix(&j, &s, i)) ok = 0;   /* preset courts: run rule */
        if (JCC && ok) for (int i = 0; i < a; i++) if (jcc_fix(&j, &s, i)) ok = 0;
        { int L = a + 1 + pen(c1); for (int i = 0; i < L; i++) { int v = i < a ? s.val[i] : j.start[i]; if (v == '-') s.mb |= 1ULL << i; else if (v) s.mc |= 1ULL << i; } }
        if ((CC2 & 1) && ok && cc2_long(&s)) ok = 0;
        j.m0 = s.H[0].n < s.H[1].n ? s.H[0].n : s.H[1].n;
        if (GRAM && j.m0 >= 3) { if (s.H[0].n == j.m0) { j.gb[0] = 0; j.ge[0] = a; j.gt[0] = c1; } if (s.H[1].n == j.m0) { j.gb[1] = a; j.ge[1] = ls; j.gt[1] = c2; }
            if ((s.H[0].n == j.m0 && c1 != 'J') || (s.H[1].n == j.m0 && c2 != 'J') || gbad(&j, &s)) ok = 0; }
        double tu0 = omp_get_wtime();
        u64 w0 = ok ? weight(&s) : 0;
        if (ok) { if (LEADCUT && s.H[0].n <= s.H[1].n) leaf(&j, &s, 1); else if (COMPACT && !upath) compact(&j, &s); else dfs(&j, &s); }
        #pragma omp critical
        {
            TWA[0] += TWF; TWA[1] += TWB; TWA[2] += TWS; TWF = TWB = TWS = 0; Cnt *T = &tot[x][y]; T->pos += j.cnt.pos; T->cyc += j.cnt.cyc; T->sml += j.cnt.sml; T->end += j.cnt.end; T->cap += j.cnt.cap;
            if (j.cycn) { cycall[x][y] = realloc(cycall[x][y], cyclen[x][y] + j.cycn + 1); memcpy(cycall[x][y] + cyclen[x][y], j.cyc, j.cycn + 1); cyclen[x][y] += j.cycn; }
            if (j.cycn) { const char *c = j.cyc; while (*c) { const char *e = strchr(c, '\n'); int L = e ? (int)(e - c) : (int)strlen(c);
                    if (L > 2 && c[0] == 'C' && c[1] == ' ') printf("C %d %.*s\n", q, L - 2, c + 2); c += L + (e ? 1 : 0); } }
            for (int u = 0; u < 5; u++) for (int v = 0; v < 40; v++) { LTALL[u][v] += LT[u][v]; LT[u][v] = 0; } for (int u = 0; u < 8; u++) { STALL[u] += ST[u]; ST[u] = 0; }
            if (upath) printf("E %d %s %d %llu %llu %.1f%s\n", q, upath, j.m0, (unsigned long long)j.cnt.pos, (unsigned long long)j.cnt.cyc, omp_get_wtime() - tu0, j.trunc ? " T" : "");
            else printf("D %d %d %llu %llu %.1f%s\n", q, j.m0, (unsigned long long)j.cnt.pos, (unsigned long long)j.cnt.cyc, omp_get_wtime() - tu0, j.trunc ? " T" : "");
            if (j.frn) fwrite(j.fr, 1, j.frn, stdout);
            fflush(stdout);
            doneJ++; Wd += (double)w0; if (!ok) skipped++; tm0[j.m0] += omp_get_wtime() - tu0; cm0[j.m0] += j.cnt.cyc;
            if (doneJ % (nj / 20 + 1) == 0 || doneJ == nj) { fprintf(stderr, "%d/%d units, positions %.4e, %.0f s\n", doneJ, nj, Wd, omp_get_wtime() - t0); fflush(stderr); }
        }
        free(j.cyc); free(j.fr);
    }
    for (int m = 0; m < 64; m++) if (tm0[m] > 0.01) fprintf(stderr, "m0=%d thread-time %.1f s cycles %.0f\n", m, tm0[m], cm0[m]);
    Cnt all = {0};
    for (int x = 0; x < 4; x++) for (int y = 0; y < 4; y++) {
        Cnt *T = &tot[x][y]; if (!T->pos) continue;
        printf("U %c%c %llu %llu %llu %llu %llu\n", courts[x], courts[y], T->pos, T->cyc, T->sml, T->end, T->cap);
        if (cyclen[x][y]) fputs(cycall[x][y], stdout);
        all.pos += T->pos; all.cyc += T->cyc; all.sml += T->sml; all.end += T->end; all.cap += T->cap;
    }
    if (getenv("PROFILE")) fprintf(stderr, "BACK tricks played %llu undone %llu asked %llu arms %llu %llu %llu %llu %llu\n", TWA[0], TWA[1], TWA[2], ARMU[0], ARMU[1], ARMU[2], ARMU[3], ARMU[4]);
    if (getenv("PROFILE")) fprintf(stderr, "SITE midcut %llu payer %llu tricklow %llu compare %llu\n", STALL[0], STALL[1], STALL[2], STALL[3]);
    if (getenv("PROFILE")) for (int u = 0; u < 5; u++) for (int v = 0; v < 40; v++) if (LTALL[u][v]) fprintf(stderr, "LEAF kind %d tricks %d: %llu\n", u, v, LTALL[u][v]);
    printf("TOTAL n=%d positions %llu cycles %llu smaller %llu end %llu cap %llu; %.1f s\n", n, all.pos, all.cyc, all.sml, all.end, all.cap, omp_get_wtime() - t0);
    return 0;
}

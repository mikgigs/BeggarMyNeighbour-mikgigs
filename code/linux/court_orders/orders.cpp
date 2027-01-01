// All full-pack cycles that return after p tricks, at every pack size at once. No learned cut.
// The court order and the winner of each trick are enumerated; ranks and blank runs stay unknown and are solved at the end
// (linear conditions, after C. D. Long, "The unique shortest rank-state cycle in Beggar-My-Neighbour", 2026).
// 1. Both halves of the period are listed apart and joined court by court. Courts on one chain of the return have equal rank,
//    so a chain longer than 4 is impossible. Exact.
// 2. Balance: follow the blank run in front of a court. It grows (by at least 1) when the court opens a trick; it shrinks (by at
//    least 1) when the loser of a trick pays from it, or when the follower opens a trick and it is the leader's run; it may
//    shrink when it is the follower's run and the leader opens; else it is unchanged. Round a closed chain the changes add up
//    to 0, so growth needs a shrink and a strict shrink needs a growth. Exact.
// usage: orders p Bmin Bmax [COUNT]     B = number of blanks (pack = 16 + B); COUNT: count court orders only
// env:   MIRROR=1    the return has the players exchanged (real period 2p)
//        PART=i/n    only the winner words number i, i+n, i+2n, ... (i from 0); FROM=k: only words from number k on
//        NOBALANCE=1 without cut 2;  NOLP=1: without the linear feasibility test
// output: C size cycle tricks   (cycle = smallest position, hand of the player to move first)
#include <cstddef>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#include <algorithm>
#include <set>
#include <map>
#include <omp.h>
using namespace std;
enum { NG = 18, NR = 16, K = 34, W = 40, MR = 512 };
static int p, Bmin, Bmax; static bool nogap = false; static int MIR = 0;   // MIR=1: the return after p tricks has the players exchanged
struct Root { int w, a, FA, FB; };
struct St {
    int r[MR][W]; int lo[W], hi[W]; signed char kind[MR]; int top;      // kind 0 free, 1 plain expression, 2 constraint >= 0
    int gap[2][300]; signed char lab[2][300]; int head[2], end[2]; signed char uf[16], sz[16];
};
struct Ctx { const Root *R; int F[2], a[2], b[2], E[2]; long long nodes, leaves, sols, feas; vector<string> out; };
static int find(const St &s, int x) { while (s.uf[x] != x) x = s.uf[x]; return x; }
static int newrow(St &s, int kind) { for (int i = 36; i < s.top; i++) if (!s.kind[i]) { s.kind[i] = kind; return i; }
    if (s.top >= MR) { fprintf(stderr, "too many rows\n"); exit(1); } s.kind[s.top] = kind; return s.top++; }
static inline void cpy(int *d, const int *a) { memcpy(d, a, W * 4); }
static bool prop(St &s) {
    for (int round = 0; round < 12; round++) { bool ch = false;
        for (int i = 0; i < s.top; i++) if (s.kind[i] == 2) { const int *e = s.r[i]; int mx = e[K], mn = e[K];
            for (int j = 0; j < K; j++) { int u = e[j] * s.hi[j], v = e[j] * s.lo[j]; mx += u > v ? u : v; mn += u > v ? v : u; }
            if (mx < 0) return false; if (mn >= 0) { if (i >= 36) s.kind[i] = 0; continue; }
            for (int j = 0; j < K; j++) if (e[j] && s.hi[j] > s.lo[j]) { int c = abs(e[j]), w = mx / c; if (s.hi[j] - s.lo[j] > w) { if (e[j] > 0) s.lo[j] = s.hi[j] - w; else s.hi[j] = s.lo[j] + w; ch = true; } } }
        if (!ch) break; } return true; }
static bool ge(St &s, const int *e) { bool z = true; for (int j = 0; j < K; j++) if (e[j]) { z = false; break; } if (z) return e[K] >= 0; int i = newrow(s, 2); cpy(s.r[i], e); return true; }
static bool eq(St &s, const int *a, const int *b) { int e[W]; int g = 0, piv = -1; for (int j = 0; j < W; j++) e[j] = a[j] - b[j];
    for (int j = 0; j < K; j++) if (e[j]) { g = __gcd(g, abs(e[j])); if (piv < 0 && abs(e[j]) == 1) piv = j; }
    if (!g) return e[K] == 0; if (e[K] % g) return false;
    if (g > 1) for (int j = 0; j <= K; j++) e[j] /= g; if (piv < 0) for (int j = 0; j < K; j++) if (abs(e[j]) == 1) { piv = j; break; }
    if (piv < 0) { if (!ge(s, e)) return false; for (int j = 0; j < W; j++) e[j] = -e[j]; return ge(s, e); }
    if (e[piv] > 0) for (int j = 0; j < W; j++) e[j] = -e[j];                                // now x_piv = e without x_piv
    e[piv] = 0; int lo[W]; cpy(lo, e); lo[K] -= s.lo[piv]; int hi[W]; for (int j = 0; j < W; j++) hi[j] = -e[j]; hi[K] += s.hi[piv];
    for (int i = 0; i < s.top; i++) if (s.kind[i] && s.r[i][piv]) { int c = s.r[i][piv]; s.r[i][piv] = 0; int big = 0; for (int j = 0; j < W; j++) { s.r[i][j] += c * e[j]; big |= abs(s.r[i][j]); } if (big > 1000000) { fprintf(stderr, "coefficient too large\n"); exit(1); } }
    s.lo[piv] = s.hi[piv] = 0; return ge(s, lo) && ge(s, hi); }
static bool join(St &s, int x, int y) { int u = find(s, x), v = find(s, y); if (u == v) return true; if (s.sz[u] + s.sz[v] > 4) return false; s.uf[u] = v; s.sz[v] += s.sz[u];
    return nogap || eq(s, s.r[NG + x], s.r[NG + y]); }
static bool bins(const St &s) { int c[5] = {0}; for (int i = 0; i < 16; i++) if (s.uf[i] == i) c[(int)s.sz[i]]++;   // sizes into 4 groups of 4
    c[1] -= c[3]; if (c[1] < 0) return false; return (c[2] % 2 == 0) || c[1] >= 2; }
static bool play(string &P, string &Q) { string h[2] = {P, Q}, pile; size_t i[2] = {0, 0}; int t = 0, need = 0, last = -1;
    while (1) { if (i[t] >= h[t].size()) return false; char c = h[t][i[t]++]; pile += c;
        if (c != '-') { need = c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : 4; last = t; t ^= 1; } else if (last >= 0) { if (--need == 0) break; } else t ^= 1; }
    P = h[last].substr(i[last]) + pile; Q = h[last ^ 1].substr(i[last ^ 1]); return true; }
static void emit(Ctx &c, St &s) { int x[34]; for (int i = 0; i < 34; i++) { int v = s.r[i][K]; for (int j = 0; j < K; j++) v += s.r[i][j] * s.lo[j]; x[i] = v; }
    int cnt[5] = {0}; for (int i = 0; i < 16; i++) if (x[NG + i] < 1 || x[NG + i] > 4 || ++cnt[x[NG + i]] > 4) return; int tot = 0; for (int i = 0; i < NG; i++) { if (x[i] < 0) return; tot += x[i]; } if (tot < Bmin || tot > Bmax) return;
    string h[2]; int g = 0, f = 0; for (int q = 0; q < 2; q++) { for (int i = 0; i <= c.a[q]; i++) { h[q] += string(x[g++], '-'); if (i < c.a[q]) h[q] += " JQKA"[x[NG + f++]]; } }
    string P = h[0], Q = h[1], a = P, b = Q; int T = 0; while (T < 4 * p) { if (!play(P, Q)) { fprintf(stderr, "REPLAY FAILS %s/%s\n", h[0].c_str(), h[1].c_str()); exit(1); } T++; int d = P.compare(a); if (d < 0 || (!d && Q < b)) a = P, b = Q; if (P == h[0] && Q == h[1]) break; }
    if (T > p) { fprintf(stderr, "NOT PERIOD p %s/%s\n", h[0].c_str(), h[1].c_str()); exit(1); } c.sols++; c.out.push_back(to_string(tot + 16) + " " + a + "/" + b + " " + to_string(T)); }
// Linear relaxation: is there a real point with all conditions >= 0? Least violation t by simplex; "no" only if t is clearly > 0.
static bool nolp = getenv("NOLP") != NULL;
static bool lpok(const St &s) { int v[K], n = 0; for (int j = 0; j < K; j++) if (s.hi[j] > s.lo[j]) v[n++] = j; if (n < 2) return true;
    static thread_local double A[MR + 48][48]; static thread_local int B[MR + 48]; int N[48], m = 0;
    for (int i = 0; i < s.top; i++) if (s.kind[i] == 2) { const int *e = s.r[i]; double b = e[K]; bool any = false; for (int j = 0; j < K; j++) b += (double)e[j] * s.lo[j]; for (int q = 0; q < n; q++) { A[m][q] = -e[v[q]]; any |= e[v[q]] != 0; } if (!any) continue; A[m][n] = -1; A[m][n + 1] = b; m++; }
    for (int q = 0; q < n; q++) { for (int j = 0; j <= n; j++) A[m][j] = j == q; A[m][n + 1] = s.hi[v[q]] - s.lo[v[q]]; m++; }
    int w = 0; for (int i = 1; i < m; i++) if (A[i][n + 1] < A[w][n + 1]) w = i; if (A[w][n + 1] >= 0) return true;        // all variables at their low end
    for (int i = 0; i < m; i++) B[i] = n + 1 + i; for (int j = 0; j <= n; j++) N[j] = j; double *z = A[m]; for (int j = 0; j <= n + 1; j++) z[j] = 0; z[n] = 1;      // minimise t (column n)
    auto pivot = [&](int r, int c) { double p = 1 / A[r][c]; for (int j = 0; j <= n + 1; j++) A[r][j] *= p; A[r][c] = p; for (int i = 0; i <= m; i++) if (i != r && A[i][c] != 0) { double f = A[i][c]; for (int j = 0; j <= n + 1; j++) A[i][j] -= f * A[r][j]; A[i][c] = -f * p; } swap(B[r], N[c]); };
    pivot(w, n);
    for (int it = 0; it < 400; it++) { int c = -1; for (int j = 0; j <= n; j++) if (z[j] < -1e-9 && (c < 0 || (it < 200 ? z[j] < z[c] : N[j] < N[c]))) c = j; if (c < 0) return -z[n + 1] < 1e-4;       // optimum t = -z
        int r = -1; double best = 0; for (int i = 0; i < m; i++) if (A[i][c] > 1e-9) { double q = A[i][n + 1] / A[i][c]; if (r < 0 || q < best - 1e-12 || (q < best + 1e-12 && B[i] < B[r])) r = i, best = q; } if (r < 0) return true; pivot(r, c); if (-z[n + 1] < 1e-7) return true; }
    return true; }
static thread_local long long SN;
static void copy(St &d, const St &s) { memcpy(d.r, s.r, sizeof(s.r[0]) * s.top); memcpy((char *)&d + offsetof(St, lo), (const char *)&s + offsetof(St, lo), sizeof(St) - offsetof(St, lo)); }
static thread_local vector<St *> POOL;                                    // one working copy per depth, kept off the stack
static void solve(Ctx &c, const St &s0, int dep = 0) { SN++; if ((int)POOL.size() <= dep) POOL.push_back(new St); St &s = *POOL[dep]; copy(s, s0); if (!prop(s)) return;
    int cnt[5] = {0}; for (int i = NG; i < K; i++) { int v = s.r[i][K]; bool fx = true; for (int j = 0; j < K; j++) if (s.r[i][j]) { if (s.lo[j] != s.hi[j]) { fx = false; break; } v += s.r[i][j] * s.lo[j]; } if (fx && (v < 1 || v > 4 || ++cnt[v] > 4)) return; }
    int b = -1; for (int j = K - 1; j >= 0; j--) if (s.hi[j] > s.lo[j] && (b < 0 || s.hi[j] - s.lo[j] < s.hi[b] - s.lo[b])) b = j;
    if (b < 0) { emit(c, s); return; } if (!nolp && !lpok(s)) return; int lo = s.lo[b], hi = s.hi[b], mid = lo + (hi - lo) / 2; s.hi[b] = mid; solve(c, s, dep + 1); s.lo[b] = mid + 1; s.hi[b] = hi; solve(c, s, dep + 1); }
static inline int win(const Ctx &c, int t) { return c.R->w >> (p - 1 - t) & 1; }
static int xrow(const Ctx &c, int q, int i) { return q ? c.a[0] + 1 + i : i; }
static int lrow(const Ctx &c, int q, int i) { return q ? c.a[0] + i : i; }
static bool place(Ctx &c, St &s, int q, int idx) { int pos = idx - c.F[q]; return pos <= 0 || pos >= c.b[q] || eq(s, s.r[s.gap[q][idx]], s.r[xrow(c, q ^ MIR, pos)]); }
// ---- light search: courts only. A trick with m courts won by q: q lays (m+1)/2 of them, the other m/2, alternating, q last.
struct Li { signed char lab[2][300]; int head[2], end[2]; int m[24]; };
struct UF { signed char u[16], z[16]; };
static inline bool uni(UF &f, int x, int y) { while (f.u[x] != x) x = f.u[x]; while (f.u[y] != y) y = f.u[y]; if (x == y) return true; if (f.z[x] + f.z[y] > 4) return false; f.u[x] = y; f.z[y] += f.z[x]; return true; }
static thread_local St *TS;
static void blanks(Ctx &c, const Li &l) {                              // one court order: all conditions on blanks and ranks
    St &s = *TS; memset(&s, 0, sizeof(int) * 2 * W); s.top = 36; memset(s.kind, 0, sizeof s.kind); memset(s.lo, 0, sizeof s.lo); memset(s.hi, 0, sizeof s.hi);
    for (int i = 0; i < 36; i++) memset(s.r[i], 0, W * 4);
    for (int i = 0; i < K; i++) { s.r[i][i] = 1; s.kind[i] = i < NG ? 2 : 1; s.lo[i] = i < NG ? 0 : 1; s.hi[i] = i < NG ? Bmax : 4; }
    s.kind[34] = s.kind[35] = 2; for (int i = 0; i < NG; i++) s.r[34][i] = -1, s.r[35][i] = 1; s.r[34][K] = Bmax; s.r[35][K] = -Bmin;
    for (int i = 0; i < 16; i++) s.uf[i] = i, s.sz[i] = 1;
    for (int h = 0; h < 2; h++) { s.head[h] = 0; s.end[h] = c.a[h]; for (int i = 0; i <= c.a[h]; i++) { if (i < c.a[h]) s.lab[h][i] = lrow(c, h, i); int g = newrow(s, 1); cpy(s.r[g], s.r[xrow(c, h, i)]); s.gap[h][i] = g; } }
    for (int h = 0; h < 2; h++) for (int i = c.F[h]; i < c.a[h]; i++) if (!join(s, s.lab[h][i], lrow(c, h ^ MIR, i - c.F[h])) || !place(c, s, h, i)) return;
    int L = 0; for (int t = 0; t < p; t++) { int w = win(c, t), m = l.m[t], X = (m & 1) ? w : w ^ 1, d = X != L; int pg[16], pl[16];
        int x = s.gap[X][s.head[X]], y = s.gap[X ^ 1][s.head[X ^ 1]]; pl[0] = s.lab[X][s.head[X]++];
        for (int j = 0; j < W; j++) s.r[y][j] -= s.r[x][j]; s.r[y][K] -= d; if (!ge(s, s.r[y])) return; for (int j = 0; j < W; j++) s.r[x][j] *= 2; s.r[x][K] += d; pg[0] = x;
        for (int i = 1; i < m; i++) { X ^= 1; int h = s.head[X]++; pl[i] = s.lab[X][h]; pg[i] = s.gap[X][h]; int e[W]; for (int j = 0; j < W; j++) e[j] = s.r[NG + pl[i - 1]][j] - s.r[pg[i]][j]; e[K]--; if (!ge(s, e)) return; }
        int Y = w ^ 1, z = NG + pl[m - 1], g = s.gap[Y][s.head[Y]]; for (int j = 0; j < W; j++) s.r[g][j] -= s.r[z][j]; if (!ge(s, s.r[g])) return;
        g = s.gap[w][s.end[w]]; for (int j = 0; j < W; j++) s.r[g][j] += s.r[pg[0]][j]; s.kind[pg[0]] = 0; int tl = newrow(s, 1); cpy(s.r[tl], s.r[z]);
        for (int i = 0; i < m; i++) { int idx = s.end[w]; if (i) s.gap[w][idx] = pg[i]; s.lab[w][idx] = pl[i]; s.end[w]++; if (!place(c, s, w, idx)) return; if (idx >= c.F[w] && !join(s, pl[i], lrow(c, w ^ MIR, idx - c.F[w]))) return; }
        s.gap[w][s.end[w]] = tl; L = w; if (!prop(s)) return; }
    for (int q = 0; q < 2; q++) if (!eq(s, s.r[s.gap[q][c.F[q]]], s.r[xrow(c, q ^ MIR, 0)]) || !eq(s, s.r[s.gap[q][s.end[q]]], s.r[xrow(c, q ^ MIR, c.b[q])])) return;
    c.feas++; SN = 0; solve(c, s); if (SN > 200000) { string z; for (int t = 0; t < p; t++) z += to_string(l.m[t]) + " "; fprintf(stderr, "hard order: word %d a %d courts %s nodes %lld\n", c.R->w, c.a[0], z.c_str(), SN); } }
typedef unsigned char u8;
struct Half { u8 P[16], m[8], a, z; };                                  // P: slot after -> slot before; a, z: courts of A before / after
enum { INC = 16, DEC = 32, STR = 64 };
static void halves(vector<Half> &v, int w, int n, int L, int t, Li &l, int a, bool swp, const u8 *ev) {       // all legal n-trick pieces, winners w
    if (t == n) { Half h; memset(&h, 0, sizeof h); int k = 0; for (int q = 0; q < 2; q++) { int o = q ^ swp; for (int i = l.head[o]; i < l.end[o]; i++) { int c = l.lab[o][i]; h.P[k++] = c | ev[c]; } }
        for (int i = 0; i < n; i++) h.m[i] = l.m[i]; h.a = a; h.z = swp ? 16 - (l.end[0] - l.head[0]) : l.end[0] - l.head[0]; v.push_back(h); return; }
    int W_ = w >> (n - 1 - t) & 1, o = W_ ^ 1, hw = l.end[W_] - l.head[W_], ho = l.end[o] - l.head[o], hi = min(15, min(2 * ho - 1, 2 * hw)), e0 = l.end[W_], a0 = l.head[W_], b0 = l.head[o];
    for (int m = 1; m <= hi; m++) { int x = (m & 1) ? W_ : o, hh[2]; hh[W_] = a0; hh[o] = b0; u8 e2[16]; memcpy(e2, ev, 16);
        e2[(int)l.lab[x][hh[x]]] |= INC; e2[(int)l.lab[x ^ 1][hh[x ^ 1]]] |= x != L ? DEC | STR : DEC; e2[(int)l.lab[o][b0 + m / 2]] |= DEC | STR; for (int i = 0; i < m; i++) { l.lab[W_][e0 + i] = l.lab[x][hh[x]++]; x ^= 1; }
        l.head[W_] = a0 + (m + 1) / 2; l.head[o] = b0 + m / 2; l.end[W_] = e0 + m; l.m[t] = m; halves(v, w, n, W_, t + 1, l, a, swp, e2); }
    l.head[W_] = a0; l.head[o] = b0; l.end[W_] = e0; }
static void make(vector<Half> &v, int w, int n, int a, bool swp, int L) { Li l; for (int h = 0; h < 2; h++) { int c = h ? 16 - a : a; l.head[h] = 0; l.end[h] = c; for (int i = 0; i < c; i++) l.lab[h][i] = h ? a + i : i; } u8 ev[16] = {0}; halves(v, w, n, L, 0, l, a, swp, ev); }
static bool nocut = getenv("NOBALANCE") != NULL;
static int OR_[16]={0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15};
struct Trie { vector<int> b[17]; vector<u8> val[17]; };                   // level k: nodes with k slots fixed; children of node i: b[k][i] .. b[k][i+1]
static void build(Trie &T, const vector<Half> &v) {                       // v sorted by P; level 16 node i holds v[b[16][i]..b[16][i+1])
    int n = v.size(); vector<int> cut(n); for (int i = 1; i < n; i++) { int k = 0; while (k < 16 && v[i].P[OR_[k]] == v[i - 1].P[OR_[k]]) k++; cut[i] = k; }   // common prefix
    for (int k = 0; k <= 16; k++) { T.b[k].clear(); T.val[k].clear(); }
    for (int i = 0; i < n; i++) { int c = i ? cut[i] : -1; for (int k = 0; k <= 16; k++) if (c < k) { T.b[k].push_back(k < 16 ? (int)T.b[k + 1].size() : i); T.val[k].push_back(k ? v[i].P[OR_[k - 1]] : 0); } }
    for (int k = 0; k <= 16; k++) T.b[k].push_back(k < 16 ? (int)T.b[k + 1].size() : n); }
struct Join { const Trie *T; const u8 *P1; u8 tail[16], start[16], len[16], ev[16]; long long nodes; vector<int> hit; };   // chains: tail[head], start[tail], len[head]
static void walk(Join &J, int k, int nd, int c1, int c2, int c3) {       // c1..c3: closed cycles of that length
    if (k == 16) { int o = c1 - c3; if (o < 0 || (c2 % 2 && o < 2)) return; J.hit.push_back(nd); return; }
    const Trie &T = *J.T; for (int i = T.b[k][nd]; i < T.b[k][nd + 1]; i++) { int v2 = T.val[k + 1][i], x = J.P1[v2 & 15], e_ = (v2 | x) & 112; x &= 15; J.nodes++;   // court k comes back as court x
        int kk = OR_[k], h = J.start[kk]; if (h == x) { int L = J.len[h]; e_ |= J.ev[h]; if (!nocut && (((e_ & INC) && !(e_ & DEC)) || ((e_ & STR) && !(e_ & INC)))) continue; walk(J, k + 1, i, c1 + (L == 1), c2 + (L == 2), c3 + (L == 3)); continue; }
        int L = J.len[h] + J.len[x]; if (L > 4) continue; int e = J.tail[x], ol = J.len[h], ot = J.tail[h]; u8 oe = J.ev[h]; J.ev[h] |= e_ | J.ev[x]; J.tail[h] = e; J.start[e] = h; J.len[h] = L;
        walk(J, k + 1, i, c1, c2, c3); J.tail[h] = ot; J.start[e] = x; J.len[h] = ol; J.ev[h] = oe; } }
static bool nohalf = getenv("NOHALF") != NULL;
static bool halfok(const Half &h, int w, int n, int L0) { if (!TS) TS = new St; St &s = *TS; memset(&s, 0, sizeof(int) * 2 * W); s.top = 36; memset(s.kind, 0, sizeof s.kind); memset(s.lo, 0, sizeof s.lo); memset(s.hi, 0, sizeof s.hi); int a[2] = {h.a, 16 - h.a};
    for (int i = 0; i < 36; i++) memset(s.r[i], 0, W * 4);
    for (int i = 0; i < K; i++) { s.r[i][i] = 1; s.kind[i] = i < NG ? 2 : 1; s.lo[i] = i < NG ? 0 : 1; s.hi[i] = i < NG ? Bmax : 4; }
    s.kind[34] = s.kind[35] = 2; for (int i = 0; i < NG; i++) s.r[34][i] = -1, s.r[35][i] = 1; s.r[34][K] = Bmax; s.r[35][K] = -Bmin;
    for (int q = 0; q < 2; q++) { s.head[q] = 0; s.end[q] = a[q]; for (int i = 0; i <= a[q]; i++) { if (i < a[q]) s.lab[q][i] = q ? a[0] + i : i; int g = newrow(s, 1); cpy(s.r[g], s.r[q ? a[0] + 1 + i : i]); s.gap[q][i] = g; } }
    int L = L0; for (int t = 0; t < n; t++) { int w_ = w >> (n - 1 - t) & 1, m = h.m[t], X = (m & 1) ? w_ : w_ ^ 1, d = X != L; int pg[16], pl[16];
        int x = s.gap[X][s.head[X]], y = s.gap[X ^ 1][s.head[X ^ 1]]; pl[0] = s.lab[X][s.head[X]++];
        for (int j = 0; j < W; j++) s.r[y][j] -= s.r[x][j]; s.r[y][K] -= d; if (!ge(s, s.r[y])) return false; for (int j = 0; j < W; j++) s.r[x][j] *= 2; s.r[x][K] += d; pg[0] = x;
        for (int i = 1; i < m; i++) { X ^= 1; int hh = s.head[X]++; pl[i] = s.lab[X][hh]; pg[i] = s.gap[X][hh]; int e[W]; for (int j = 0; j < W; j++) e[j] = s.r[NG + pl[i - 1]][j] - s.r[pg[i]][j]; e[K]--; if (!ge(s, e)) return false; }
        int Y = w_ ^ 1, z = NG + pl[m - 1], g = s.gap[Y][s.head[Y]]; for (int j = 0; j < W; j++) s.r[g][j] -= s.r[z][j]; if (!ge(s, s.r[g])) return false;
        g = s.gap[w_][s.end[w_]]; for (int j = 0; j < W; j++) s.r[g][j] += s.r[pg[0]][j]; s.kind[pg[0]] = 0; int tl = newrow(s, 1); cpy(s.r[tl], s.r[z]);
        for (int i = 0; i < m; i++) { int idx = s.end[w_]; if (i) s.gap[w_][idx] = pg[i]; s.lab[w_][idx] = pl[i]; s.end[w_]++; }
        s.gap[w_][s.end[w_]] = tl; L = w_; if (!prop(s)) return false; }
    return lpok(s); }
int main(int ac, char **av) { if (getenv("ORD")) { const char *q = getenv("ORD"); for (int i = 0; i < 16; i++) OR_[i] = strtol(q, (char **)&q, 10), q += *q == ','; } p = atoi(av[1]); Bmin = atoi(av[2]); Bmax = atoi(av[3]); nogap = ac > 4; MIR = getenv("MIRROR") != NULL; vector<int> words; int N = 1 << p;
    if (!MIR) for (int w = 1; w < N - 1; w++) { int m = N; for (int sw = 0; sw < 2; sw++) for (int i = 0; i < p; i++) { int v = sw ? N - 1 - w : w; v = ((v << i) | (v >> (p - i))) & (N - 1); if (!(v & 1) && v < m) m = v; } if (m == w) words.push_back(w); }
    else for (int w = 1; w < N; w += 2) { long long full = ((long long)w << p) | (N - 1 - w), F2 = (1LL << 2 * p) - 1; long long m = F2; for (int i = 0; i < 2 * p; i++) { long long v = ((full << i) | (full >> (2 * p - i))) & F2; if ((v >> p & 1) && v < m) m = v; } if (m == full) words.push_back(w); }
    int part = 0, np = 1; if (getenv("PART")) sscanf(getenv("PART"), "%d/%d", &part, &np); int n1 = p / 2, n2 = p - n1; double t0 = omp_get_wtime(); long long nodes = 0, leaves = 0, sols = 0, feas = 0; vector<long long> lw(N); set<string> out; int wi = 0, from = getenv("FROM") ? atoi(getenv("FROM")) : 0;   // FROM=k: start at winner word k
   
    for (int w : words) { if (wi++ % np != part || wi < from) continue; int w1 = w >> n2, w2 = w & ((1 << n2) - 1);                               // A = 0 leads first; the second half starts with leader w1 & 1
        vector<vector<Half>> F(16 * 16), G(16 * 16); 
        #pragma omp parallel for schedule(dynamic, 1)
        for (int a = 1; a < 16; a++) { vector<Half> v; make(v, w1, n1, a, false, 0); if (!nohalf) v.erase(remove_if(v.begin(), v.end(), [&](const Half &h) { return !halfok(h, w1, n1, 0); }), v.end()); for (auto &h : v) F[a * 16 + h.z].push_back(h); v.clear(); make(v, w2, n2, a, MIR, w1 & 1); if (!nohalf) v.erase(remove_if(v.begin(), v.end(), [&](const Half &h) { return !halfok(h, w2, n2, w1 & 1); }), v.end()); for (auto &h : v) {
                #pragma omp critical
                G[h.z * 16 + a].push_back(h); } }                          // F[start][middle], G[start again][middle]
        #pragma omp parallel for schedule(dynamic, 1)
        for (int i = 0; i < 256; i++) if (F[i].size()) { auto f = [](const Half &x, const Half &y) { return memcmp(&x, &y, 24) < 0; }; sort(F[i].begin(), F[i].end(), f); sort(G[i].begin(), G[i].end(), [](const Half &x, const Half &y) { for (int k = 0; k < 16; k++) { int u = x.P[OR_[k]], v = y.P[OR_[k]]; if (u != v) return u < v; } return memcmp(&x, &y, 24) < 0; }); }
        for (int i = 0; i < 256; i++) { auto &A = F[i], &B = G[i]; if (A.empty() || B.empty()) continue; Trie T; build(T, B); vector<int> g; for (size_t x = 0; x < A.size(); x++) if (!x || memcmp(A[x].P, A[x - 1].P, 16)) g.push_back(x); g.push_back(A.size());
            #pragma omp parallel for schedule(dynamic, 8) reduction(+ : nodes, leaves, sols, feas)
            for (size_t x = 0; x < g.size() - 1; x++) { Join J; J.T = &T; J.P1 = A[g[x]].P; J.nodes = 0; for (int k = 0; k < 16; k++) J.tail[k] = J.start[k] = k, J.len[k] = 1, J.ev[k] = 0; walk(J, 0, 0, 0, 0, 0); nodes += J.nodes; if (J.hit.empty()) continue;
                if (!TS) TS = new St; Ctx c; Root R{w, A[g[x]].a, 0, 0}; c.R = &R; c.nodes = c.leaves = c.sols = c.feas = 0; c.a[0] = R.a; c.a[1] = 16 - R.a; for (int q = 0; q < 2; q++) c.b[q] = c.a[q ^ MIR]; Li l; long long lv = 0;
                for (int nd : J.hit) for (int y = T.b[16][nd]; y < T.b[16][nd + 1]; y++) for (int z = g[x]; z < g[x + 1]; z++) { lv++; if (nogap) continue; int K_[2] = {0, 0};
                    for (int t = 0; t < p; t++) { int m = l.m[t] = t < n1 ? A[z].m[t] : B[y].m[t - n1], q = win(c, t); K_[q] += (m + 1) / 2; K_[q ^ 1] += m / 2; } for (int q = 0; q < 2; q++) { c.F[q] = K_[q]; c.E[q] = K_[q] + c.b[q]; } blanks(c, l); }
                leaves += lv; sols += c.sols; feas += c.feas;
                #pragma omp critical
                { lw[w] += lv; for (auto &z : c.out) if (out.insert(z).second) { printf("C %s\n", z.c_str()); fflush(stdout); } } } }
        fprintf(stderr, "word %d/%zu nodes %.3g orders %lld kept %lld cycles %zu %.0fs\n", wi, words.size(), (double)nodes, leaves, feas, out.size(), omp_get_wtime() - t0); }
    printf("TOTAL p=%d blanks %d-%d words %zu nodes %lld orders %lld kept_by_blanks %lld solutions %lld distinct %zu sec %.2f\n", p, Bmin, Bmax, words.size(), nodes, leaves, feas, sols, out.size(), omp_get_wtime() - t0);
    if (nogap) for (int w : words) { for (int i = p - 1; i >= 0; i--) putchar('0' + (w >> i & 1)); printf(":%lld ", lw[w]); } puts(""); }

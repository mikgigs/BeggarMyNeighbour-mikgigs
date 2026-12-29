// All full-pack cycles that return after p tricks, at every pack size at once. No learned cut.
// The court order and the winner of each trick are enumerated; ranks and blank runs stay unknown and are solved at the end
// (linear conditions, after C. D. Long, "The unique shortest rank-state cycle in Beggar-My-Neighbour", 2026).
// REFERENCE version of orders.cpp: direct search, one trick after the other, without the join and without the balance cut.
// Same results, much slower. usage: orders_ref p Bmin Bmax [COUNT]; env MIRROR=1, PART=i/n (roots), ROOTS=file
#include <cstddef>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#include <algorithm>
#include <set>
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
    c.feas++; solve(c, s); }
static void trick(Ctx &c, Li &l, const UF &f, int t, int r0, int r1) {      // r0, r1: tricks left to win
    if (t == p) { if (l.head[0] != c.F[0] || l.head[1] != c.F[1]) return; int n[5] = {0}; for (int i = 0; i < 16; i++) if (f.u[i] == i) n[(int)f.z[i]]++; n[1] -= n[3]; if (n[1] < 0 || (n[2] % 2 && n[1] < 2)) return; c.leaves++; if (!nogap) blanks(c, l); return; }
    int w = win(c, t), o = w ^ 1, left = (w ? r1 : r0) - 1, need = c.E[w] - l.end[w]; int lo = max(1, need - 15 * left), hi = min(15, need - left);   // courts w still has to collect
    int hw = l.end[w] - l.head[w], ho = l.end[o] - l.head[o]; hi = min(hi, 2 * ho - 1); hi = min(hi, 2 * hw); hi = min(hi, 2 * (c.F[w] - l.head[w])); hi = min(hi, 2 * (c.F[o] - l.head[o]) + 1);
    int e0 = l.end[w], a0 = l.head[w], b0 = l.head[o];
    for (int m = lo; m <= hi; m++) { c.nodes++; UF g = f; bool ok = true; int nw = (m + 1) / 2, no = m / 2; int x = (m & 1) ? w : o; int hh[2]; hh[w] = a0; hh[o] = b0;
        for (int i = 0; i < m; i++) { int v = l.lab[x][hh[x]++]; l.lab[w][e0 + i] = v; if (e0 + i >= c.F[w] && !uni(g, v, lrow(c, w ^ MIR, e0 + i - c.F[w]))) { ok = false; break; } x ^= 1; }
        if (!ok) continue; l.head[w] = a0 + nw; l.head[o] = b0 + no; l.end[w] = e0 + m; l.m[t] = m; trick(c, l, g, t + 1, r0 - !w, r1 - w); }
    l.head[w] = a0; l.head[o] = b0; l.end[w] = e0; }
static void run(Ctx &c) { const Root &R = *c.R; if (!TS) TS = new St; c.F[0] = R.FA; c.F[1] = R.FB; c.a[0] = R.a; c.a[1] = 16 - R.a; for (int q = 0; q < 2; q++) { c.b[q] = c.a[q ^ MIR]; c.E[q] = c.F[q] + c.b[q]; } Li l; UF f; for (int i = 0; i < 16; i++) f.u[i] = i, f.z[i] = 1; int r[2] = {0, 0}; for (int i = 0; i < p; i++) r[win(c, i)]++;
    for (int h = 0; h < 2; h++) { l.head[h] = 0; l.end[h] = c.a[h]; for (int i = 0; i < c.a[h]; i++) l.lab[h][i] = lrow(c, h, i); }
    for (int h = 0; h < 2; h++) for (int i = c.F[h]; i < c.a[h]; i++) if (!uni(f, l.lab[h][i], lrow(c, h ^ MIR, i - c.F[h]))) return;
    trick(c, l, f, 0, r[0], r[1]); }
int main(int ac, char **av) { p = atoi(av[1]); Bmin = atoi(av[2]); Bmax = atoi(av[3]); nogap = ac > 4; MIR = getenv("MIRROR") != NULL; vector<Root> R; vector<int> words; int N = 1 << p;
    if (!MIR) for (int w = 1; w < N - 1; w++) { int m = N; for (int sw = 0; sw < 2; sw++) for (int i = 0; i < p; i++) { int v = sw ? N - 1 - w : w; v = ((v << i) | (v >> (p - i))) & (N - 1); if (!(v & 1) && v < m) m = v; } if (m == w) words.push_back(w); }
    else for (int w = 1; w < N; w += 2) { long long full = ((long long)w << p) | (N - 1 - w), F2 = (1LL << 2 * p) - 1; long long m = F2; for (int i = 0; i < 2 * p; i++) { long long v = ((full << i) | (full >> (2 * p - i))) & F2; if ((v >> p & 1) && v < m) m = v; } if (m == full) words.push_back(w); }
    for (int w : words) { int nb = __builtin_popcount(w), na = p - nb; for (int a = 1; a < 16; a++) for (int x = na; x <= 15 * na; x++) for (int y = nb; y <= 15 * nb; y++) { int d = MIR ? 2 * a - 16 : 0; if (x + d >= 0 && y - d >= 0) R.push_back({w, a, x + d, y - d}); } }   // x, y courts collected
    if (getenv("ROOTS")) { set<vector<int>> S; FILE *f = fopen(getenv("ROOTS"), "r"); int a, x, y; char z[64]; while (fscanf(f, "%63s %d %d %d", z, &a, &x, &y) == 4) S.insert({(int)strtol(z, 0, 2), a, x, y});
        vector<Root> Q; for (auto &r : R) if (S.count({r.w, r.a, r.FA, r.FB})) Q.push_back(r); fprintf(stderr, "root list: %zu wanted, %zu found\n", S.size(), Q.size()); R = Q; }
    int part = 0, np = 1; if (getenv("PART")) sscanf(getenv("PART"), "%d/%d", &part, &np); double t0 = omp_get_wtime(); long long nodes = 0, leaves = 0, sols = 0, feas = 0, done = 0; vector<long long> lw(N); set<string> out;
    #pragma omp parallel for schedule(dynamic, 16) reduction(+ : nodes, leaves, sols, feas)
    for (size_t i = part; i < R.size(); i += np) { Ctx c; c.R = &R[i]; c.nodes = c.leaves = c.sols = c.feas = 0; run(c); nodes += c.nodes; leaves += c.leaves; sols += c.sols; feas += c.feas;
        #pragma omp critical
        { lw[R[i].w] += c.leaves; for (auto &z : c.out) if (out.insert(z).second) { printf("C %s\n", z.c_str()); fflush(stdout); } if (++done % 20000 == 0) fprintf(stderr, "%lld/%zu roots %.0fs\n", done, R.size() / np, omp_get_wtime() - t0); } }
    printf("TOTAL p=%d blanks %d-%d words %zu roots %zu nodes %lld orders %lld kept_by_blanks %lld solutions %lld distinct %zu sec %.2f\n", p, Bmin, Bmax, words.size(), R.size(), nodes, leaves, feas, sols, out.size(), omp_get_wtime() - t0);
    if (nogap) for (int w : words) { for (int i = p - 1; i >= 0; i--) putchar('0' + (w >> i & 1)); printf(":%lld ", lw[w]); } puts(""); }

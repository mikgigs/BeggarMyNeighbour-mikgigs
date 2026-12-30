/* bsearch_wordj: bsearch_word for words with 2 or 3 Jacks: only pieces that do not split (a lap end after the first Jack and
   before the last one is a cut, so the branch is dropped). */
/* bsearch_word: strict one-Jack blocks with a FIXED court order; only the blanks vary. WORD e.g. "KA***KA**A**J",
   * = court of any rank that never wins a trick. Usage: bsearch_word WORD BMAX. Built from bsearch_sig.c, whose notes follow.
   bsearch_sig: one-Jack strict block search with exact court counts (A K Q).
   Usage: bsearch_sig LMAX BMAX A K Q. Output: "period block" for periodic one-Jack blocks with exactly A aces,
   K kings, Q queens and <= BMAX blanks. Built from bsearch_lazy_j1.c: rank caps A/K/Q instead of 4, candidates only
   with exactly A+K+Q courts. */
/* bsearch_lazy_j1: bsearch_lazy.c (rank-blind Q/K/A) with the one-Jack rule of bsearch_j1.c: the tape search stops after
   its first Jack, candidates need exactly one Jack. Strict block map (each lap reads only its own block, in order).
   Usage: bsearch_lazy_j1 LMAX BMAX [CMAX = max courts]. Output: "period block". */
/* lapcut: stdin cycle keys (J- kind). Find a boundary where the non-mover hand is exactly "J-" (register) and the mover's
   hand (tape) ends "J-". From there run laps (until the register is "J-" again with the tape to lead); each lap's piece
   = the original tape cards it read. Output: key | pieces | rest ; then per piece "V" if valid (a lap from piece + "-"
   with register J- reads exactly the piece) else "X", and its Jack count. */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
static int pen(int c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
typedef struct { int c[2][256]; int h[2], n[2]; } G;   /* card codes: char | (id << 8), id 1.. for original tape cards */
static int MX = 0;
static int BAD = 0; /* strict: the tape must read its own cards in order (not the trailing blank, not won cards) */
static int pop(G *g, int p) { int x = g->c[p][g->h[p]]; if (p == 0) { if ((x >> 8) == MX + 1) MX++; else BAD = 1; } g->h[p] = (g->h[p] + 1) & 255; g->n[p]--; return x; }
static void push(G *g, int p, int x) { g->c[p][(g->h[p] + g->n[p]) & 255] = x; g->n[p]++; }
static int isreg(const G *g, int p) { return g->n[p] == 2 && (g->c[p][g->h[p]] & 255) == 'J' && (g->c[p][(g->h[p] + 1) & 255] & 255) == '-'; }
/* one trick from leader p; returns winner or -1 if game over */
static int trick(G *g, int p) { int pile[256], np = 0, need = 0, last = -1, q = p;
  for (;;) { if (g->n[q] == 0) return -1; int x = pop(g, q); pile[np++] = x; int v = pen(x & 255);
    if (v) { need = v; last = q; q ^= 1; continue; }
    if (need) { if (--need == 0) { for (int i = 0; i < np; i++) push(g, last, pile[i]); return last; } } else q ^= 1; } }
/* lap: tape player 0 leads, register player 1 = J-. Plays tricks until player 1 is J- again and player 0 leads.
   returns the max original id read by player 0 (ids are 1..L in order), or -1 on game over / guard */
static int lap(G *g, int *maxid) { int p = 0, guard = 0, mx = 0;
  do { int w = trick(g, p); if (w < 0) return -1;
    p = w; if (++guard > 100000) return -1; } while (!(p == 0 && isreg(g, 1)));
  *maxid = MX; (void)mx; return 0; }
static int valid(const char *s, int L) { MX = 0; G g; memset(&g, 0, sizeof g); for (int i = 0; i < L; i++) push(&g, 0, s[i] | ((i + 1) << 8)); push(&g, 0, '-' | ((L + 1) << 8));
  push(&g, 1, 'J'); push(&g, 1, '-'); int mx; if (lap(&g, &mx) < 0) return 0; return mx == L; }

/* block map: tape B + "-", register J-. Run laps until exactly |B| original cards are read (fail if a lap overshoots).
   Then the tape is B' + "-": write B' (without the final "-"). returns len(B') or -1. */
static int bmap(const char *B, int L, char *out) { MX = 0; BAD = 0; G g; memset(&g, 0, sizeof g); for (int i = 0; i < L; i++) push(&g, 0, B[i] | ((i + 1) << 8));
  push(&g, 0, '-'); push(&g, 1, 'J'); push(&g, 1, '-'); int mx;
  for (int laps = 0; laps < 64; laps++) { if (lap(&g, &mx) < 0) return -1; if (BAD || MX > L) return -1; if (MX == L) {
      int n = g.n[0]; if ((g.c[0][(g.h[0] + n - 1) & 255] & 255) != '-') return -1; for (int i = 0; i < n - 1; i++) out[i] = g.c[0][(g.h[0] + i) & 255] & 255; out[n - 1] = 0; return n - 1; }
    /* lap() resets MX each call: keep cumulative */ }
  return -1; }
static int periodic(const char *B, int L, int *per) { char cur[256], nx[256]; memcpy(cur, B, L); cur[L] = 0; int l = L;
  for (int it = 1; it <= 400; it++) { int m = bmap(cur, l, nx); if (m < 0) return 0; memcpy(cur, nx, m + 1); l = m; if (l == L && !memcmp(cur, B, L)) { *per = it; return 1; } }
  return 0; }

/* ---- block search with lazy ranks ---- cards are ids: 0..63 tape positions, 64 = register J, 65 = register blank */
static int JT = 1; static long skel = 0; static const char *WORD; static int WL; static int LMAX = 20, BMAX = 16, JMAX = 1, CMAX = 12; static int CA = 4, CK = 4, CQ = 4; static long nodes = 0, cands = 0, found = 0, fills = 0;
typedef struct { unsigned char reg[128]; int rh, rn; unsigned char pile[128]; int np, need, paid, last, turn, cur; /* cur = id of the court being paid (open) */
  char val[66]; unsigned char lb[66]; int tl, wi; int nq, nk, na, nh, nj, nb; } St;
static int pv(const St *s, int id) { char v = s->val[id]; return v == 'J' ? 1 : v == 'Q' ? 2 : v == 'K' ? 3 : v == 'A' ? 4 : 0; }
static int iscourt(const St *s, int id) { char v = s->val[id]; return v != '-'; }
static int creg(const St *s) { return s->rn == 2 && s->val[s->reg[s->rh & 127]] == 'J' && s->val[s->reg[(s->rh + 1) & 127]] == '-'; }
static int feasible(const St *s) { int o4 = 0, o3 = 0, o2 = 0; for (int i = 0; i < s->tl; i++) if (s->val[i] == 'H') { if (s->lb[i] >= 4) o4++; else if (s->lb[i] >= 3) o3++; else o2++; }
  int fa = CA - s->na, fk = CK - s->nk, fq = CQ - s->nq; if (fa < 0 || fk < 0 || fq < 0) return 0;
  return o4 <= fa && o4 + o3 <= fa + fk && o4 + o3 + o2 <= fa + fk + fq; }
static void dfs(St *s);
static void emit(St *s, int i, char *B) { /* fill open courts from position i */
  for (; i < s->tl; i++) if (B[i] == 'H') break;
  if (i >= s->tl) { fills++; int per; if (periodic(B, s->tl, &per)) { found++; printf("%d %s\n", per, B); } return; }
  const char R[3] = {'Q', 'K', 'A'}; const int cap[3] = {CQ, CK, CA}; int *cnt[3] = {&s->nq, &s->nk, &s->na};
  for (int r = 0; r < 3; r++) { if (r + 2 < s->lb[i] || *cnt[r] >= cap[r]) continue; (*cnt[r])++; B[i] = R[r]; emit(s, i + 1, B); B[i] = 'H'; (*cnt[r])--; } }
static void win(St *s, int w) {
  if (w == 1) { for (int i = 0; i < s->np; i++) { s->reg[(s->rh + s->rn) & 127] = s->pile[i]; s->rn++; } }
  s->np = 0; s->need = 0; s->paid = 0; s->cur = -1; s->last = -1; s->turn = w;
  if (w == 0 && creg(s)) { cands++; if (s->nj >= 1 && s->nj < JT) return; if (s->tl > 0 && s->val[0] == '-' && s->wi == WL) { char B[70]; for (int i = 0; i < s->tl; i++) B[i] = s->val[i]; B[s->tl] = 0; char F[70]; int p0; for (int i = 0; i <= s->tl; i++) F[i] = B[i] == 'H' ? 'A' : B[i]; /* free courts: all aces first */
      if (periodic(F, s->tl, &p0)) { skel++; St t = *s; emit(&t, 0, B); } }
    if (s->tl >= LMAX) return; }
  dfs(s); }
static void play(St *s, int id, int who);
static void paid1(St *s) { /* a non-court payment was made: check the penalty */
  s->paid++;
  if (s->cur >= 0 && s->val[s->cur] == 'H') { int c = s->cur;
    if (s->paid == s->lb[c]) { /* branch: rank = lb (trick ends) or lb+1 (go on) */
      if (s->lb[c] < 4) { St t = *s; t.lb[c]++; if (feasible(&t)) dfs(&t); }
      return; }
    dfs(s); return; }
  if (s->paid == s->need) { win(s, s->last); return; }
  dfs(s); }
static void play(St *s, int id, int who) { s->pile[s->np++] = id;
  if (iscourt(s, id)) { s->last = who; s->turn = who ^ 1; s->paid = 0; s->cur = id; s->need = s->val[id] == 'H' ? 0 : pv(s, id); dfs(s); return; }
  if (s->last >= 0) { s->turn = who; paid1(s); return; }
  s->turn = who ^ 1; dfs(s); }
static void dfs(St *s) { nodes++;
  if (s->turn == 1) { if (s->rn == 0) return; int id = s->reg[s->rh & 127]; s->rh++; s->rn--; St t = *s; play(&t, id, 1); return; }
  if (s->tl >= LMAX) return;
  if (s->nj >= JT) return;
  for (int c = 0; c < 2; c++) { St t = *s; int id = t.tl; char x = '-';
    if (c == 0) { if (t.nb >= BMAX) continue; t.nb++; }
    else { if (t.wi >= WL) continue; x = WORD[t.wi++]; if (x == 'J') t.nj++; else if (x == 'Q') t.nq++; else if (x == 'K') t.nk++; else if (x == 'A') t.na++;
      else { x = 'H'; t.nh++; t.lb[id] = 2; } }
    t.val[id] = x; t.tl++; if (c && !feasible(&t)) continue; play(&t, id, 0); } }
int main(int argc, char **argv) { WORD = argv[1]; WL = strlen(WORD); JT = 0; for (int i = 0; i < WL; i++) JT += WORD[i] == 'J'; BMAX = atoi(argv[2]); LMAX = WL + BMAX; if (LMAX > 63) return 2;
  St s; memset(&s, 0, sizeof s); s.val[64] = 'J'; s.val[65] = '-'; s.reg[0] = 64; s.reg[1] = 65; s.rn = 2; s.turn = 0; s.last = -1; s.cur = -1; dfs(&s);
  fprintf(stderr, "%s BMAX %d: nodes %ld lap-end candidates %ld fillings %ld periodic blocks %ld skeletons %ld\n", WORD, BMAX, nodes, cands, fills, found, skel); }

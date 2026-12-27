/* laps N: class cycles of size N (full pack, m0 = 2, J0-free), 1 in SAMP. A lap starts when the register (short hand) is
   exactly "J-" and the tape hand leads. Per lap: chunk = tape cards played (in order), out = piles won by the tape hand
   (written to the tape), tricks. Summary: cycles whose every boundary lies in laps (register returns to J-), laps per
   cycle, distinct rules (chunk -> out), conflicts (same chunk, different out); prints the top rules. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <omp.h>
#define MAXN 72
typedef struct { unsigned char c[2][MAXN]; int n[2], p; } S;
static int pen(int c) { return c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : c == 'A' ? 4 : 0; }
static int eq(const S *a, const S *b) { return a->p == b->p && a->n[0] == b->n[0] && !memcmp(a->c[0], b->c[0], a->n[0]) && !memcmp(a->c[1], b->c[1], a->n[1]); }
int main(int argc, char **argv) {
    int N = atoi(argv[1]), SAMP = getenv("SAMP") ? atoi(getenv("SAMP")) : 1; long seen = 0;
    enum { B = 200000 }; char **keys = malloc(B * sizeof(char *));
    long cyc = 0, nolap = 0, laps = 0; FILE *o = fopen("laps_rules.txt", "w");
    for (int f = 2; f < argc; f++) { char cmd[600]; snprintf(cmd, 600, "zcat %s", argv[f]); FILE *z = popen(cmd, "r"); char line[512]; int eof = 0;
        while (!eof) { int nb = 0;
            while (nb < B) { if (!fgets(line, 512, z)) { eof = 1; break; } char key[300], pack[40]; int n;
                if (sscanf(line, "%299s %39s %d", key, pack, &n) < 3 || strcmp(pack, "AAAAJJJJKKKKQQQQ") || n != N) continue; if (seen++ % SAMP) continue; keys[nb++] = strdup(key); }
            #pragma omp parallel for schedule(dynamic, 16) reduction(+:cyc, nolap, laps)
            for (int q = 0; q < nb; q++) { S s; memset(&s, 0, sizeof s); char *sl = strchr(keys[q], '/'); s.n[0] = sl - keys[q]; memcpy(s.c[0], keys[q], s.n[0]); s.n[1] = strlen(sl + 1); memcpy(s.c[1], sl + 1, s.n[1]);
                /* class check + find a lap start */
                S st = s; int m = 99, j0 = 0, T = 0, bad = 0, P = 0;
                do { int a = s.n[0] < s.n[1] ? 0 : 1; if (s.n[a] < m) m = s.n[a];
                    unsigned char pile[MAXN]; int np = 0, battle = 0, to = 1, p = s.p, h0[2] = {0, 0};
                    while (to > 0) { if (h0[p] >= s.n[p]) { bad = 1; break; } int c = s.c[p][h0[p]++]; pile[np++] = c; if (c == '-') { if (battle) to--; else p ^= 1; } else { if (battle && np >= 2 && pile[np - 2] == 'J') j0 = 1; battle = 1; to = pen(c); p ^= 1; } }
                    if (bad) break; int w = p ^ 1; for (int r = 0; r < 2; r++) { memmove(s.c[r], s.c[r] + h0[r], s.n[r] - h0[r]); s.n[r] -= h0[r]; } memcpy(s.c[w] + s.n[w], pile, np); s.n[w] += np; s.p = w; T++;
                } while (!eq(&s, &st) && T < 400000);
                if (bad || m != 2 || j0) { free(keys[q]); continue; } P = T; cyc++;
                /* walk to the first lap start */
                int k = 0; while (k < P) { int a = s.n[0] < s.n[1] ? 0 : 1; if (s.n[a] == 2 && s.c[a][0] == 'J' && s.p != a) break;
                    unsigned char pile[MAXN]; int np = 0, battle = 0, to = 1, p = s.p, h0[2] = {0, 0};
                    while (to > 0) { int c = s.c[p][h0[p]++]; pile[np++] = c; if (c == '-') { if (battle) to--; else p ^= 1; } else { battle = 1; to = pen(c); p ^= 1; } }
                    int w = p ^ 1; for (int r = 0; r < 2; r++) { memmove(s.c[r], s.c[r] + h0[r], s.n[r] - h0[r]); s.n[r] -= h0[r]; } memcpy(s.c[w] + s.n[w], pile, np); s.n[w] += np; s.p = w; k++; }
                if (k == P) { nolap++; free(keys[q]); continue; }
                /* one period of laps from here; the tape hand = the hand that is not the register at lap start */
                char *out = malloc(1 << 20); int ol = 0; int done = 0, nl = 0;
                while (done < P) { int R = s.n[0] < s.n[1] ? 0 : 1, Tp = R ^ 1; char chunk[400], wr[400]; int cl = 0, wl = 0, tr = 0;
                    do { unsigned char pile[MAXN]; int np = 0, battle = 0, to = 1, p = s.p, h0[2] = {0, 0}, who[MAXN];
                        while (to > 0) { int c = s.c[p][h0[p]++]; who[np] = p; pile[np++] = c; if (c == '-') { if (battle) to--; else p ^= 1; } else { battle = 1; to = pen(c); p ^= 1; } }
                        for (int i = 0; i < np; i++) if (who[i] == Tp && cl < 390) chunk[cl++] = pile[i];
                        int w = p ^ 1; if (w == Tp && wl < 380) { if (wl) wr[wl++] = '+'; memcpy(wr + wl, pile, np); wl += np; }
                        for (int r = 0; r < 2; r++) { memmove(s.c[r], s.c[r] + h0[r], s.n[r] - h0[r]); s.n[r] -= h0[r]; } memcpy(s.c[w] + s.n[w], pile, np); s.n[w] += np; s.p = w; done++; tr++;
                    } while (done < P && !(s.n[R] == 2 && s.c[R][0] == 'J' && s.c[R][1] == '-' && s.p == Tp) && !(s.n[Tp] == 2 && s.c[Tp][0] == 'J'));
                    chunk[cl] = 0; wr[wl] = 0; nl++; if (ol < (1 << 20) - 1000) ol += sprintf(out + ol, "%s %s %d\n", chunk, wl ? wr : "(none)", tr);
                    if (s.n[Tp] == 2) { /* roles swapped: stop this cycle's lap walk */ break; } }
                laps += nl;
                #pragma omp critical
                fputs(out, o);
                free(out); free(keys[q]); } }
        pclose(z); }
    fclose(o);
    printf("size %d: class cycles %ld, without a lap start %ld, laps %ld (%.1f per cycle)\n", N, cyc, nolap, laps, (double)laps / (cyc - nolap));
    return 0; }

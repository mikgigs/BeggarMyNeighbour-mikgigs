/* stdin "W tape": position tape / W with tape to move; print "C key T" if it reaches a cycle that contains this position
   ("P" if it is a cycle but this position is transient), "F" if the game ends */
#define main cyckeys_main
#include "./code/linux/cyckeys.c"
#undef main
int main(void) { static char line[512];
  while (fgets(line, sizeof line, stdin)) { char w[100], t[200]; if (sscanf(line, "%99s %199s", w, t) != 2) continue;
    S s; s.n[0] = strlen(t); s.n[1] = strlen(w); if (s.n[0] + s.n[1] > MAXN) continue; memcpy(s.c[0], t, s.n[0]); memcpy(s.c[1], w, s.n[1]); s.p = 0;
    S slow = s, fast = s; int ok = 1; long g = 0;
    for (;;) { if (!trick(&fast) || !trick(&fast)) { ok = 0; break; } trick(&slow); if (eq(&slow, &fast)) break; if (++g > 100000) { ok = 0; break; } }
    if (!ok) { printf("F %s %s\n", t, w); continue; }
    S x = slow; int onc = 0; do { if (eq(&x, &s)) { onc = 1; break; } trick(&x); } while (!eq(&x, &slow));
    printf("%c %s %s\n", onc ? 'C' : 'P', t, w); }
  return 0; }

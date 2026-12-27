"""gcensus37.cu = gcensus36 (J0LEAD) + FOLLOW (CPU lazycensus22fw v21f: the smaller hand 1 fixed to a word, '-' blank,
'J', other = H with lb 2; tail court J) + nodes/cycles in the 60-s progress line. 2026-12-26, for the post-paper HJ- runs."""
s = open("gcensus36.cu", encoding="utf-8").read()
def rep(a, b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, b)
rep("static int M0MIN = 0, TAILJ = 0, PRE3 = 0, GRAM = 0;", "static int M0MIN = 0, TAILJ = 0, PRE3 = 0, GRAM = 0; static const char *FOLLOW = NULL;")
rep('GRAM = getenv("GRAM") ? atoi(getenv("GRAM")) : 0;\n', 'GRAM = getenv("GRAM") ? atoi(getenv("GRAM")) : 0; FOLLOW = getenv("FOLLOW"); if (FOLLOW) fprintf(stderr, "FOLLOW %s\\n", FOLLOW);\n')
rep("""            int K0 = (LEADCUT && h0 <= h1) ? (a > 0) : (a < SPLITK ? a : SPLITK); if (K0 < 1 && a > 0) K0 = 1;
            for (int f0 = (a > 0 ? 0 : -1); f0 < (a > 0 ? (1 << K0) : 0); f0++) for (int f1 = (a < ls ? 0 : -1); f1 < (a < ls ? 2 : 0); f1++) {""",
"""            if (FOLLOW && (ls - a != (int)strlen(FOLLOW) || courts[y] != 'J' || h0 < h1)) continue;   /* v37 FOLLOW, as CPU v21f */
            int K0 = (LEADCUT && h0 <= h1) ? (a > 0) : (a < SPLITK ? a : SPLITK); if (K0 < 1 && a > 0) K0 = 1;
            for (int f0 = (a > 0 ? 0 : -1); f0 < (a > 0 ? (1 << K0) : 0); f0++) for (int f1 = (a < ls && !FOLLOW ? 0 : -1); f1 < (a < ls && !FOLLOW ? 2 : 0); f1++) {""")
rep("""        if (s->nB < 0) ok = 0;
        if (JSEQ)""", """        if (FOLLOW) for (int i = a; i < ls; i++) { char v = FOLLOW[i - a];   /* v37: follower hand fixed (CPU: val, lb 2 for H) */
            if (v == '-') { g.v[i] = '-'; if (!s->nB--) ok = 0; } else if (v == 'J') { g.v[i] = 'J'; if (!s->rJ--) ok = 0; }
            else { g.v[i] = 0x82; s->u[2]++; if (!feasible(s)) ok = 0; } }
        if (s->nB < 0) ok = 0;
        if (JSEQ)""")
rep("""        if (el - lastRep > 60) { lastRep = el; fprintf(stderr, "%.0f s: rounds %ld, pool %llu (max %llu), last kernel %.0f ms\\n", el, rounds, P, maxP, ms); fflush(stderr); }""",
"""        if (el - lastRep > 60) { lastRep = el; unsigned long long nn1; Cnt g1[16]; CK(cudaMemcpyFromSymbol(&nn1, dNodes, 8)); CK(cudaMemcpy(g1, dtot, sizeof g1, cudaMemcpyDeviceToHost));
            unsigned long long cy1 = 0; for (int xy = 0; xy < 16; xy++) cy1 += g1[xy].cyc;
            fprintf(stderr, "%.0f s: rounds %ld, pool %llu (max %llu), last kernel %.0f ms, nodes %.4e, cycles %llu\\n", el, rounds, P, maxP, ms, (double)nn1, cy1); fflush(stderr); }""")
s = s.replace("gcensus36 J0LEAD", "gcensus37 J0LEAD")
open("gcensus37.cu", "w", encoding="utf-8", newline="\n").write(s)
print("ok")

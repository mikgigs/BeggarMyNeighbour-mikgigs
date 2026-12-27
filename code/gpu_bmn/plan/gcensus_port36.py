"""gcensus36.cu = gcensus35.cu + J0LEAD (CPU linux/census_lazy/skel_j0/lazycensus_skel_j0lead.c, 2026-12-25): the J0 cut only for a Jack that OPENS
the trick (exactly one court in the pile before the answer = 2 courts after it); JSEQ/JRUN/JALL/JCC forced off.
The GPU keeps no court mask of the pile, so the courts in the pile are counted at the cut site (pile cards are resolved)."""
s = open("gcensus35.cu").read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a, s.count(a)); s = s.replace(a, b)
rep("/* gcensus35.cu = gcensus34", "/* gcensus36.cu = gcensus35 + J0LEAD (J0 only for a Jack that opens the trick; CPU lazycensus_skel_j0lead.c).\n   gcensus35.cu = gcensus34")
rep("__constant__ int dKSTEP; __constant__ int dMIDCUT,", "__constant__ int dKSTEP; __constant__ int dJ0LEAD; __constant__ int dMIDCUT,")
rep("static int JSEQ = 0,", "static int J0LEAD = 0; static int JSEQ = 0,")
# helper after res()
rep("__device__ __forceinline__ static inline int res(const G *g, unsigned char tk) { return tk < 128 ? tk : g->v[tk - 128]; }",
    "__device__ __forceinline__ static inline int res(const G *g, unsigned char tk) { return tk < 128 ? tk : g->v[tk - 128]; }\n"
    "__device__ __forceinline__ static int pilecourts(const G *g, const Sc *s) { int n = 0; for (int b = 0; b < s->np; b++) if (res(g, g->pile[(s->pb + b) & 63]) != '-') n++; return n; }")
# site 1 (reveal; only active with JSEQ, which J0LEAD switches off, kept consistent anyway)
rep("if (s->ph == 1 && dJ0CUT && dJSEQ && s->battle && s->paid == 0 && (",
    "if (s->ph == 1 && dJ0CUT && dJSEQ && s->battle && s->paid == 0 && (!dJ0LEAD || pilecourts(g, s) == 1) && (")
# site 2 (a court just played: tk is already in the pile)
rep("        if (dJ0CUT && s->battle && s->paid == 0) {\n",
    "        if (dJ0CUT && s->battle && s->paid == 0 && (!dJ0LEAD || pilecourts(g, s) == 2)) {\n")
rep("J0CUT = getenv(\"J0CUT\") != NULL; JSEQ = J0CUT && getenv(\"JSEQ\") != NULL; JRUN = JSEQ && getenv(\"JRUN\") != NULL; JALL = J0CUT && getenv(\"JALL\") != NULL; JCC = JRUN && getenv(\"JCC\") != NULL;",
    "J0LEAD = getenv(\"J0LEAD\") != NULL; J0CUT = J0LEAD || getenv(\"J0CUT\") != NULL; JSEQ = J0CUT && getenv(\"JSEQ\") != NULL; JRUN = JSEQ && getenv(\"JRUN\") != NULL; JALL = J0CUT && getenv(\"JALL\") != NULL; JCC = JRUN && getenv(\"JCC\") != NULL; if (J0LEAD) { JSEQ = JRUN = JALL = JCC = 0; fprintf(stderr, \"J0LEAD: J0 only for a Jack that opens the trick; JSEQ/JRUN/JALL/JCC off\\n\"); }")
rep('fprintf(stderr, "gcensus35 M0MIN', 'fprintf(stderr, "gcensus36 J0LEAD %d M0MIN')
rep('state %d B\\n", M0MIN,', 'state %d B\\n", J0LEAD, M0MIN,')
rep("CK(cudaMemcpyToSymbol(dJ0CUT, &J0CUT, 4));", "CK(cudaMemcpyToSymbol(dJ0CUT, &J0CUT, 4)); CK(cudaMemcpyToSymbol(dJ0LEAD, &J0LEAD, 4));")
open("gcensus36.cu", "w", newline="\n").write(s)
print("gcensus36.cu written")

"""Writes gpu_bmn/solve_junction.cpp from solve_blocks.cpp: the junction hand is given, for example XJ- with X any court."""
s = open("gpu_bmn/solve_blocks.cpp", newline="").read()
nl = "\r\n" if "\r\n" in s else "\n"


def rep(a, b):
    global s
    a, b = a.replace("\n", nl), b.replace("\n", nl)
    assert s.count(a) == 1, a
    s = s.replace(a, b)


rep("// Finds loops made of blocks, in any order.", "// Finds loops made of blocks, in any order, with a given junction hand instead of J-.")
rep("// Usage: solve_blocks SIZE ALPHABET MAX_TRICKS J Q K A THREADS SECONDS OUTPUT [MIN_HAND]\n", "// Usage: solve_junction SIZE ALPHABET MAX_TRICKS J Q K A THREADS SECONDS OUTPUT MIN_HAND HAND\n//   HAND       the small hand at the start and the size of hand that ends a block: - blank, J Q K A exact, X any court\n")
rep("g_courts_total, g_min_hand = 0;", "g_courts_total, g_min_hand = 0, g_small = 2;")
rep("""    int first = g_size - 2;
    if (s.len[0] != first || s.len[1] != 2) return false;
""", """    int first = g_size - g_small;
    if (s.len[0] != first || s.len[1] != g_small) return false;
""")
rep("    for (int i = 0; i < 2; i++) next[first + i] = s.h[1][(s.head[1] + i) & MASK];\n", "    for (int i = 0; i < g_small; i++) next[first + i] = s.h[1][(s.head[1] + i) & MASK];\n")
rep("    if (small < 2) return false;\n", "    if (small < g_small) return false;\n")
rep("""    if (small == 2) {
        if (!g_trie[at].ends || s.len[win] == 2) return false;
""", """    if (small == g_small) {
        if (!g_trie[at].ends || s.len[win] == g_small) return false;
""")
rep("    if (argc != 11 && argc != 12) {\n", "    if (argc != 13) {\n")
rep('"usage: solve_blocks SIZE ALPHABET MAX_TRICKS J Q K A THREADS SECONDS OUTPUT [MIN_HAND]', '"usage: solve_junction SIZE ALPHABET MAX_TRICKS J Q K A THREADS SECONDS OUTPUT MIN_HAND HAND')
rep("    if (argc == 12) g_min_hand = atoi(argv[11]);\n", "    g_min_hand = atoi(argv[11]);\n    std::string hand = argv[12];\n    g_small = (int)hand.size();\n")
rep("""    int first = g_size - 2;
    for (int i = 0; i < first; i++) s.h[0][i] = (uint8_t)i;
    s.h[1][0] = (uint8_t)first;
    s.h[1][1] = (uint8_t)(first + 1);
    s.len[0] = (uint8_t)first;
    s.len[1] = 2;
    for (int i = 0; i < 52; i++) s.val[i] = UNKNOWN;
    s.val[first] = 1;
    s.val[first + 1] = 0;
    s.exact[1] = 1;
    s.courts = 1;
    s.blanks = 1;
""", """    int first = g_size - g_small;
    for (int i = 0; i < first; i++) s.h[0][i] = (uint8_t)i;
    s.len[0] = (uint8_t)first;
    s.len[1] = (uint8_t)g_small;
    for (int i = 0; i < 52; i++) s.val[i] = UNKNOWN;
    for (int i = 0; i < g_small; i++) {
        int id = first + i;
        s.h[1][i] = (uint8_t)id;
        char c = hand[i];
        if (c == '-') {
            s.val[id] = 0;
            s.blanks++;
        } else if (c == 'X') {
            s.val[id] = OPEN;
            s.lo[id] = 1;
            s.open_lo[1]++;
            s.courts++;
        } else {
            int r = c == 'J' ? 1 : c == 'Q' ? 2 : c == 'K' ? 3 : 4;
            s.val[id] = (int8_t)r;
            s.exact[r]++;
            s.courts++;
        }
    }
""")
open("gpu_bmn/solve_junction.cpp", "w", newline="").write(s)
print("written")

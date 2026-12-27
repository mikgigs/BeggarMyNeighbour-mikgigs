"""Writes gpu_bmn/solve_free.cpp from solve_blocks.cpp: the first block comes from the alphabet and reaches MIN_HAND, the
second may be any word up to FREE_LEN tricks, and once played that word counts as one more word of the alphabet."""
s = open("gpu_bmn/solve_blocks.cpp", newline="").read()
nl = "\r\n" if "\r\n" in s else "\n"


def rep(a, b):
    global s
    a, b = a.replace("\n", nl), b.replace("\n", nl)
    assert s.count(a) == 1, a
    s = s.replace(a, b)


rep("// Finds loops made of blocks, in any order.", "// Finds loops made of blocks, in any order, where the second block is unknown: it may be any word up to FREE_LEN tricks,\n// and once played it counts as one more word of the alphabet.")
rep("// Usage: solve_blocks SIZE ALPHABET MAX_TRICKS J Q K A THREADS SECONDS OUTPUT [MIN_HAND]\n", "// Usage: solve_free SIZE ALPHABET MAX_TRICKS J Q K A THREADS SECONDS OUTPUT MIN_HAND FREE_LEN\n")
rep("g_courts_total, g_min_hand = 0;", "g_courts_total, g_min_hand = 0, g_free_len = 0;")
rep("courts, first_block, reached;\n", "courts, blocks_done, reached;\n")
rep("    int16_t t, node;\n", "    int16_t t, node;\n    int8_t word_at;      // place in the unknown block's word, or -1\n    uint8_t word_len;\n    uint8_t word[64];    // the unknown block: winner change * 3 + last court class\n")
rep("""    int at = g_trie[s.node].next[win != s.winner][court_class(rank)];
    if (at < 0) return false;
""", """    int code = (win != s.winner) * 3 + court_class(rank);
    int at = 0;
    bool word_ends = false, word_more = false;
    if (s.blocks_done == 1) {
        if (s.word_len >= g_free_len) return false;
        if (s.word_len == 0 && code < 3) return false;  // every block starts with a winner change
        s.word[s.word_len++] = (uint8_t)code;
    } else {
        at = s.node < 0 ? -1 : g_trie[s.node].next[win != s.winner][court_class(rank)];
        if (s.word_at >= 0 && s.word_at < s.word_len && s.word[s.word_at] == code) {
            s.word_at++;
            word_ends = s.word_at == s.word_len;
            word_more = s.word_at < s.word_len;
        } else {
            s.word_at = -1;
        }
        if (at < 0 && s.word_at < 0) return false;
    }
""")
rep("""        if (!g_trie[at].ends || s.len[win] == 2) return false;
        if (s.first_block && !s.reached) return false;
        s.first_block = 0;
""", """        if (s.len[win] == 2) return false;
        if (s.blocks_done != 1 && !word_ends && (at < 0 || !g_trie[at].ends)) return false;
        if (s.blocks_done == 0 && !s.reached) return false;
        if (s.blocks_done < 2) s.blocks_done++;
        s.word_at = s.blocks_done == 2 ? 0 : -1;
""")
rep("""    } else if (!g_trie[at].has_next) {
        return false;
    }
""", """    } else if (s.blocks_done != 1 && !word_more && (at < 0 || !g_trie[at].has_next)) {
        return false;
    }
""")
rep("        if (!g_trie[s.node].court[court_class(bound)]) return;\n", "        if (s.blocks_done != 1 && s.word_at < 0 && (s.node < 0 || !g_trie[s.node].court[court_class(bound)])) return;\n")
rep("    if (argc != 11 && argc != 12) {\n", "    if (argc != 13) {\n")
rep('"usage: solve_blocks SIZE ALPHABET MAX_TRICKS J Q K A THREADS SECONDS OUTPUT [MIN_HAND]', '"usage: solve_free SIZE ALPHABET MAX_TRICKS J Q K A THREADS SECONDS OUTPUT MIN_HAND FREE_LEN')
rep("    if (argc == 12) g_min_hand = atoi(argv[11]);\n", "    g_min_hand = atoi(argv[11]);\n    g_free_len = atoi(argv[12]);\n")
rep("    s.first_block = 1;\n", "    s.word_at = -1;\n")
open("gpu_bmn/solve_free.cpp", "w", newline="").write(s)
print("written")

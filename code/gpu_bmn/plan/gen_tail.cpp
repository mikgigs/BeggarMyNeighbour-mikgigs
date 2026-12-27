// Writes one chunk of the layouts --X...XJ-/X- : big hand of SIZE-2 opening with two blanks and ending court, blank, small hand X-.
// Every junction hand of a known 3-court loop has this form. COURTS is how many more courts the big hand has between those ends.
// Usage: gen_tail SIZE COURTS OUT INDEX CHUNK [FRONT [SKIP_LAST]]    exit code 3 when INDEX is past the last layout
//   FRONT blanks open the hand, default 2; the last SKIP_LAST layouts are left out, for those a narrower run already played
#include <cstdio>
#include <cstdlib>
#include <string>
typedef unsigned long long u64;
static u64 C[64][64];
int main(int argc, char **argv) {
    if (argc < 6 || argc > 8) { fprintf(stderr, "usage: gen_tail SIZE COURTS OUT INDEX CHUNK\n"); return 1; }
    int size = atoi(argv[1]), k = atoi(argv[2]);
    u64 index = strtoull(argv[4], 0, 10), chunk = strtoull(argv[5], 0, 10);
    int front = argc > 6 ? atoi(argv[6]) : 2;
    int slots = size - 2 - 2 - front;
    for (int n = 0; n < 64; n++) { C[n][0] = 1; for (int r = 1; r <= n; r++) C[n][r] = C[n - 1][r - 1] + (r < n ? C[n - 1][r] : 0); }
    u64 total = C[slots][k] - (argc > 7 ? strtoull(argv[7], 0, 10) : 0);
    if (index >= total) { printf("total %llu\n", total); return 3; }
    int p[32];
    u64 left = index;
    for (int i = 0, at = 0; i < k; i++, at++) {
        while (C[slots - at - 1][k - i - 1] <= left) { left -= C[slots - at - 1][k - i - 1]; at++; }
        p[i] = at;
    }
    FILE *o = fopen(argv[3], "wb");
    if (!o) return 1;
    std::string line(size + 1, '-');
        line[size - 4] = 'X'; line[size - 3] = '-'; line[size - 2] = '/'; line[size - 1] = 'X'; line[size] = '-';
    line += "\n";
    u64 done = 0;
    while (done < chunk && index + done < total) {
        for (int i = front; i < size - 4; i++) line[i] = '-';
        for (int i = 0; i < k; i++) line[front + p[i]] = 'X';
        fwrite(line.data(), 1, line.size(), o);
        done++;
        int i = k - 1;
        while (i >= 0 && p[i] == slots - k + i) i--;
        if (i < 0) break;
        p[i]++;
        for (int j = i + 1; j < k; j++) p[j] = p[j - 1] + 1;
    }
    fclose(o);
    printf("total %llu wrote %llu\n", total, done);
    return 0;
}

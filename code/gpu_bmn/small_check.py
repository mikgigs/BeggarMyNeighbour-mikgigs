"""Report the cycles in a hits file, and how many never pass through a 2-card hand, which no known loop does.

Usage: small_check.py HITS_FILE
"""
import collections
import sys

sys.path.insert(0, "gpu_bmn")
import process_skeleton as ps  # noqa: E402


def blind(s):
    return s.translate(str.maketrans("KA", "HH"))


def main():
    cycles = {}
    for line in open(sys.argv[1]):
        if line.strip():
            x, y = ps.real_deck(line.split()[1]).split("/")
            st = ps.loop_of((x, y, 0))
            if st:
                cycles.setdefault(min((blind(a), blind(b)) for a, b in (ps.norm(s) for s in st)), st)
    smallest = collections.Counter(min(min(len(s[0]), len(s[1])) for s in st) for st in cycles.values())
    lengths = collections.Counter(len(st) for st in cycles.values())
    fresh = sum(n for hand, n in smallest.items() if hand > 2)
    print(f"  cycles ignoring K/A {len(cycles)}, by tricks {sorted(lengths.items())}, by smallest hand {sorted(smallest.items())}; never a 2-card hand: {fresh}")


if __name__ == "__main__":
    main()

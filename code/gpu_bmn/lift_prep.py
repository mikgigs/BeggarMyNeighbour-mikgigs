"""Write the input of lift_cycles: one most lopsided position for each courts=4 loop at the given sizes.

Usage: lift_prep.py OUT SIZE [SIZE ...]
Most positions of a loop are rotations of the same blocks, so the most lopsided one reaches nearly every insertion point.
"""
import sys

sys.path.insert(0, "gpu_bmn")
import process_skeleton as ps  # noqa: E402


def blind(s):
    return s.translate(str.maketrans("KA", "HH"))


def main():
    out_path, sizes = sys.argv[1], [int(x) for x in sys.argv[2:]]
    with open(out_path, "w", newline="\n") as out:
        for size in sizes:
            seen = set()
            for line in open(f"gpu_bmn/skeleton_c4_{size}.infinite.txt"):
                if not line.strip():
                    continue
                x, y = ps.real_deck(line.split()[1]).split("/")
                st = ps.loop_of((x, y, 0))
                if not st:
                    continue
                key = min((blind(a), blind(b)) for a, b in (ps.norm(s) for s in st))
                if key in seen:
                    continue
                seen.add(key)
                a, b, p = min(st, key=lambda s: min(len(s[0]), len(s[1])))
                out.write(f"{size} {a} {b} {p}\n")
            print(size, "loops", len(seen), flush=True)


if __name__ == "__main__":
    main()

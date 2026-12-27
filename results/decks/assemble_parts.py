"""Reassemble deck files that were split into parts for GitHub (files over 100 MB).
For every NAME.txt.gz.partNN in this folder: the parts are joined in order into NAME.txt.gz and checked against
NAME.txt.gz.sha256. The parts are plain byte slices of the gzip file (split -b 45000000), so joining them restores the
original file exactly.
Usage: python assemble_parts.py [FOLDER]      (default: the folder of this script)
Same as: cat c4_n36.txt.gz.part* > c4_n36.txt.gz && sha256sum -c (see assemble_parts.sh)"""
import glob, hashlib, os, re, sys

d = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
names = sorted({re.sub(r"\.part\d+$", "", p) for p in glob.glob(os.path.join(d, "*.txt.gz.part[0-9]*"))})
if not names:
    print("no split files found"); sys.exit(0)
bad = 0
for name in names:
    parts = sorted(glob.glob(name + ".part[0-9]*"), key=lambda p: int(re.search(r"\.part(\d+)$", p).group(1)))
    h = hashlib.sha256()
    with open(name, "wb") as out:
        for p in parts:
            with open(p, "rb") as f:
                for chunk in iter(lambda: f.read(1 << 24), b""):
                    out.write(chunk); h.update(chunk)
    want = open(name + ".sha256").read().split()[0] if os.path.exists(name + ".sha256") else None
    ok = want is None or h.hexdigest() == want
    bad += not ok
    print(f"{os.path.basename(name)}: {len(parts)} parts, {os.path.getsize(name):,} bytes, sha256 "
          + ("not given" if want is None else "OK" if ok else "MISMATCH"))
sys.exit(1 if bad else 0)

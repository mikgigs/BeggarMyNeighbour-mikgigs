"""Remaining CPU block census, heaviest first (hours on 24 workers from the estimate samples). Resumable: census.py
skips jobs already in census/<frame>/done.tsv. Needs ./lazyr2 and ./classify built here (census.py runs lazyr2 with GAPFREE=1)."""
import subprocess
for fr, sz in [('******J|_|_/J', '34'),        # 5.6 h
               ('*QKJ|_|_K/**Q*J', '36'),      # 2.9 h
               ('******J|_|_/J', '32'),        # 1.5 h
               ('*QKJ|_|_K/**Q*J', '34'),      # 0.8 h
               ('*QJ|_|_/**Q*JQ', '24,26,28')]:  # < 1 min left (10,904 of 11,628 done)
    subprocess.run(['python3', 'census.py', fr, sz, '24'])

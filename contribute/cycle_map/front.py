"""The table of decks on the front page, with progress bars (docs/readme/bars/*.svg). Called by paint.py."""
import os, re
from decks import *
GREEN, BLUE, ORANGE = '#2e9e4f', '#257de0', '#f47230'
CLS = {'2': 'S', '3-17': 'M', '18-26': 'B'}

def quick():
    """cards -> (pieces finished, pieces in all, still running)"""
    out = {}
    for l in open(os.path.join(RES, 'quick_search.tsv'), encoding='utf-8'):
        if l[0] == '#' or not l.strip(): continue
        n, hand, v = l.rstrip('\n').split('\t'); n = int(n); size = {c: table(n, c)[1] for c in CLASSES}; N = sum(size.values()); part = N if hand == 'all' else size[CLS[hand]]
        d, run = (part, False) if v == 'all' else (None, True) if v == 'running' else (0, True)
        if v == 'rough_pass':
            m = re.search(r'\*\*(\d+) of (\d+)\*\* \| ([\d,]+) \|', open(os.path.join(ROOT, 'results', 'rough_pass_%d' % n, 'PROGRESS.md'), encoding='utf-8').read())
            d = part if m.group(1) == m.group(2) else min(part, int(m.group(3).replace(',', '')))
        elif v[0].isdigit(): d = int(v.replace(',', ''))
        a = out.get(n, (0, N, False)); out[n] = (None if d is None or a[0] is None else a[0] + d, N, a[2] or run)
    return out

def bar(name, share, color):
    d = os.path.join(ROOT, 'docs', 'readme', 'bars'); os.makedirs(d, exist_ok=True); w = 90; x = 0 if share <= 0 else max(4, w * share)
    with open(os.path.join(d, name + '.svg'), 'w', newline='\n') as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="12" viewBox="0 0 %d 12"><clipPath id="c"><rect width="%d" height="12" rx="6"/></clipPath><g clip-path="url(#c)"><rect width="%d" height="12" fill="#8c959f" fill-opacity=".3"/><rect width="%.1f" height="12" fill="%s"/></g></svg>\n' % (w, w, w, w, x, color))
    return '<img src="docs/readme/bars/%s.svg" width="90" height="12" alt="%s">' % (name, pct(share))

def pct(x): return '100%' if x >= 1 else '0%' if x <= 0 else '<1%' if x < .01 else '%d%%' % min(99, round(100 * x))

def deck_table(decks, ok, good, known):
    q = quick(); L = ['| Cards | State | Quick search, whole deck | Full search, most promising places | Known cycles |', '|---:|:---:|---|---|---:|']
    for n in decks:
        if n in ok: a, b = bar('quick_%d' % n, 1, GREEN) + ' 100%, done', bar('full_%d' % n, 1, GREEN) + ' 100%, whole deck'
        else:
            d, N, run = q.get(n, (0, 1, False)); a = bar('quick_%d' % n, (d or 0) / N, ORANGE) + ' ' + ('running' if d is None else pct(d / N) + (', running' if run else ', done' if d == N else ''))
            g, m = good[n]; b = bar('full_%d' % n, g / m, BLUE) + ' %s (%d of %d)' % (pct(g / m), g, m)
        a, b = [re.sub(r'(?<=>) .*', lambda m: m.group().replace(' ', '&nbsp;'), x) for x in (a, b)]        # bar and text stay on one line
        L.append('| **%d** | %s | %s | %s | %s |' % (n, '✅' if n in ok else '🔍', a, b, ('**%s**' if n in ok else '%s') % format(known[n], ',')))
    return '\n'.join(L) + '\n\n✅ solved · 🔍 open\n\n- **Quick search:** goes through the whole deck fast, by rules learned from the known cycles. It can miss cycles, so it does not solve a deck. In the solved decks the full search covers it.\n' \
        '- **Full search:** leaves nothing out. In the open decks it starts with the most promising places, because known cycles point to them. A deck counts as solved only when the full search has finished every other place too.\n\n' \
        'The quick search counts pieces of the deck, and some pieces take much longer than others.'

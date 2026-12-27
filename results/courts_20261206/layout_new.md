# Origin of the new Jack-only families at 34 and 36 (2026-12-06 23:04)

Every position of each new cycle: 2 blanks deleted, plus at most one change (move one card / swap a J with an H); hit = lands on a Jack-only cycle of size n-2 (grown set). Counts are distinct results that hit.

| size | new cycle (key) | positions | blanks only | + move one card | + swap J/H |
|---|---|---|---|---|---|
| 34 | `--H-H-H-H-H-H-H-H-J--H-HJ-/J--H-HJ-` | 6 | 0 | 0 | 0 |
| 34 | `--H-H-H-H-H-H-H-HJ--H-H-J-/J--H-HJ-` | 6 | 0 | 0 | 0 |
| 34 | `--H-H-H-H-H-H-H-HJ--H-HJ-/J--H-H-J-` | 6 | 0 | 0 | 0 |
| 34 | `--H-H-H-H-H-H-H-H-HJ--H-J-/H-HJ--J-` | 30 | 0 | 0 | 0 |
| 34 | `--H-H-H-H-H-H-J--H-HH-J-/H-J--H-HJ-` | 20 | 0 | 0 | 0 |
| 34 | `--H-H-H-H-H-H-J--H-HJ-/H-H-HJ--H-J-` | 10 | 0 | 0 | 0 |
| 36 | `--H-H-H-H-H-H-H-H-H-H-H-H-J--J-/J--J-` | 322 | 0 | 0 | 7 |
| 36 | `--H-H-H-H-H-H-H-H-H-H-H-J--H-J--J-/J-` | 35 | 0 | 0 | 1 |
| 36 | `--H-H-H-H-H-H-H-H-H-H-H-H-J-/J--J--J-` | 481 | 0 | 0 | 34 |
| 36 | `--H-H-H-H-H-H-H-H-H-H-H-J-/H-J--J--J-` | 30 | 0 | 0 | 0 |
| 36 | `--H-H-H-H-H-H-H-H-H-H-H-J--J-/H-J--J-` | 67 | 0 | 0 | 0 |
| 36 | `--H-H-H-H-H-H-H-H-H-H-H-J-/J--J--H-J-` | 165 | 0 | 0 | 17 |
| 36 | `--H-H-H-H-H-H-H-H-H-H-H-J-/J--H-J--J-` | 189 | 0 | 0 | 15 |
| 36 | `--H-H-H-H-H-H-H-H-H-J--H-J-/H-J--H-J-` | 20 | 0 | 2 | 0 |

Examples (first hit of each kind):

- 36 `--H-H-H-H-H-H-H-H-H-H-H-H-J--J-/J--J-`, swapJ: position `--H-J--J-/H-H-H-H-H-J--H-H-H-H-H-H-J-` -> `--H-J--H/J-H-H-H-H-J--H-H-H-HH-H-J-` -> cycle `--H-H-H-H-HH-J--H-HH-H-H-H-J--J-/J-`
- 36 `--H-H-H-H-H-H-H-H-H-H-H-J--H-J--J-/J-`, swapJ: position `--H-H-H-J--H-H-J--J-/H-H-H-H-H-H-H-J-` -> `--H-H-H-J--H-H-J--H-/H-H-HJH-H-H-J-` -> cycle `--H-H-H-H-H-H-H-H-HJ--H-J-/H-HJ--J-`
- 36 `--H-H-H-H-H-H-H-H-H-H-H-H-J-/J--J--J-`, swapJ: position `--H-H-H-H-H-H-H-H-H-H-J--J--H-H-J-/J-` -> `H-H-H-H-J-H-H-H-H-H-J--J--H-H-H-/J-` -> cycle `--H-H-H-H-H-H-H-H-HJ--H-J-/H-HJ--J-`
- 36 `--H-H-H-H-H-H-H-H-H-H-H-J-/J--J--H-J-`, swapJ: position `--H-H-H-H-H-H-H-H-J--H-J--J-/H-H-H-J-` -> `--H-HH-H-H-H-H-H-J--H-J--H-/H-HJ-J-` -> cycle `--H-H-H-H-H-H-H-H-HJ--H-J-/H-HJ--J-`
- 36 `--H-H-H-H-H-H-H-H-H-H-H-J-/J--H-J--J-`, swapJ: position `--H-H-H-H-H-H-J--H-H-H-H-J--H-J-/H-J-` -> `--H-H-H-H-H-H-J--H-H-H-HJ--H-H/J-J-` -> cycle `--H-H-H-H-H-H-H-H-HJ--H-J-/H-HJ--J-`
- 36 `--H-H-H-H-H-H-H-H-H-J--H-J-/H-J--H-J-`, move: position `--H-H-H-H-H-H-H-H-H-J--H-J-/H-J--H-J-` -> `--H-H-H-H-H-H-H-H-HJ--H-J-/H-HJ--J-` -> cycle `--H-H-H-H-H-H-H-H-HJ--H-J-/H-HJ--J-`

Run time 105 s.

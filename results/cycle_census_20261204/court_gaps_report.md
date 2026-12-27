
# 2026-12-05 05:55 court/gap correlations, player A (leads) vs player B

## deals24: 700 pairs (sizes [24])

**split** - share of pairs where player A holds k of the rank (observed / random):

| rank | A holds 0 | A holds 1 | A holds 2 | A holds 3 | A holds 4 |
|---|---|---|---|---|---|
| A | 0.023 / 0.048 | 0.237 / 0.248 | 0.480 / 0.408 | 0.237 / 0.250 | 0.023 / 0.046 |
| J | 0.000 / 0.046 | 0.300 / 0.251 | 0.100 / 0.414 | 0.600 / 0.240 | 0.000 / 0.049 |
| K | 0.023 / 0.044 | 0.237 / 0.246 | 0.480 / 0.416 | 0.237 / 0.248 | 0.023 / 0.046 |
| Q | 0.000 / 0.046 | 0.300 / 0.253 | 0.400 / 0.416 | 0.300 / 0.241 | 0.000 / 0.044 |

**gaps** - mean blanks right after / right before each rank; share of after-runs exactly the penalty (observed, lift vs random):

| rank | side | after mean | lift | = penalty | lift | before mean | lift |
|---|---|---|---|---|---|---|---|
| A | A | 0.12 | 0.28 | 0.000 | 0.00 | 0.78 | 1.78 |
| A | B | 0.15 | 0.34 | 0.000 | 0.00 | 1.00 | 2.35 |
| J | A | 0.78 | 1.76 | 0.174 | 0.76 | 0.04 | 0.10 |
| J | B | 0.71 | 1.59 | 0.118 | 0.52 | 0.00 | 0.00 |
| K | A | 0.12 | 0.28 | 0.000 | 0.00 | 0.78 | 1.73 |
| K | B | 0.15 | 0.34 | 0.000 | 0.00 | 1.00 | 2.25 |
| Q | A | 0.65 | 1.45 | 0.150 | 2.07 | 0.05 | 0.11 |
| Q | B | 0.95 | 2.21 | 0.250 | 3.66 | 0.00 | 0.00 |

**tail lemma shape** (hand ends court + exactly its penalty): A 0.200 (random 0.084), B 0.200 (random 0.089)

**face to face** A[i] vs B[i] (cards that meet in the opening alternation), share (lift): court/court 0.400 (0.92), court/blank 0.292 (1.26), blank/court 0.242 (1.03), blank/blank 0.067 (0.67)

court vs court lift (row A[i], column B[i]):

| A \ B | A | J | K | Q |
|---|---|---|---|---|
| A | 0.82 | 1.18 | 0.82 | 1.13 |
| J | 1.00 | 0.40 | 1.01 | 1.15 |
| K | 0.81 | 1.15 | 0.83 | 1.14 |
| Q | 1.16 | 0.57 | 1.19 | 0.00 |

**gap correlation** A's k-th gap vs B's k-th gap: r = -0.113 (random -0.067)

**play** (10,920 tricks; random: 6,760 tricks of the same deals shuffled, 3 copies). Payment before an answer, share per court (observed / random):

| court | paid 0 | paid 1 | paid 2 | paid 3 | paid 4 |
|---|---|---|---|---|---|
| J (needs 1) | 0.662 / 0.663 | 0.338 / 0.337 |  |  |  |
| Q (needs 2) | 0.328 / 0.658 | 0.328 / 0.238 | 0.345 / 0.104 |  |  |
| K (needs 3) | 0.859 / 0.662 | 0.141 / 0.236 | 0.000 / 0.075 | 0.000 / 0.027 |  |
| A (needs 4) | 0.859 / 0.660 | 0.141 / 0.238 | 0.000 / 0.076 | 0.000 / 0.022 | 0.000 / 0.005 |

court answered by court (lift = observed share of tricks / random share):

| first \ answer | J | Q | K | A |
|---|---|---|---|---|
| J | 0.00 | 1.86 | 0.88 | 0.88 |
| Q | 1.37 | 0.00 | 0.67 | 0.68 |
| K | 1.25 | 1.24 | 1.03 | 1.04 |
| A | 1.19 | 1.21 | 1.01 | 1.01 |

chain length (courts per trick), share observed / random: 0: 0.000 / 0.001, 1: 0.019 / 0.123, 2: 0.013 / 0.103, 3: 0.019 / 0.111, 4: 0.013 / 0.084, 5: 0.013 / 0.093

most common trick chains (share, lift):

| chain | share | lift |
|---|---|---|
| `A1>K0>Q1>K0>J0>Q2` | 0.0659 | new |
| `A1>A0>Q1>K0>J0>Q2` | 0.0659 | new |
| `K1>A0>Q1>A0>J0>Q2` | 0.0659 | new |
| `K1>K0>Q1>A0>J0>Q2` | 0.0659 | new |
| `A1>K0>Q1>A0>J0>Q2` | 0.0659 | new |
| `K1>A0>Q1>K0>J0>Q2` | 0.0659 | new |
| `A0>K0>K0>J0>A0>Q0>J1` | 0.0385 | new |
| `A0>A0>K0>J0>K0>Q0>J1` | 0.0385 | new |
| `A0>K0>A0>J0>K0>Q0>J1` | 0.0385 | new |
| `K0>K0>A0>J0>A0>Q0>J1` | 0.0385 | new |
| `K0>A0>K0>J0>A0>Q0>J1` | 0.0385 | new |
| `K0>A0>A0>J0>K0>Q0>J1` | 0.0385 | new |
| `A1>A0>Q1>A0>J0>Q2` | 0.0330 | new |
| `K1>K0>Q1>K0>J0>Q2` | 0.0330 | new |
| `A0>K0>A0>J0>A0>Q0>J1` | 0.0256 | new |
| `A0>K0>K0>J0>K0>Q0>J1` | 0.0256 | 173.33 |
| `A0>A0>A0>J0>K0>Q0>J1` | 0.0256 | new |
| `A0>A0>K0>J0>A0>Q0>J1` | 0.0256 | new |
| `K0>K0>A0>J0>K0>Q0>J1` | 0.0256 | 173.33 |
| `K0>K0>K0>J0>A0>Q0>J1` | 0.0256 | new |

most over-represented chains (at least 0.2% of tricks): `A0>K0>K0>J0>K0>Q0>J1` 173.3x, `K0>K0>A0>J0>K0>Q0>J1` 173.3x, `Q1>K0>J0>Q2` 21.7x, `J0>A0>Q0>J1` 21.7x, `J0>K0>Q0>J1` 10.8x, `K0>J0>Q2` 8.7x, `A0>J0>Q2` 4.8x, `K0>Q0>J1` 1.4x, `A0>Q0>J1` 1.2x, `J0>Q2` 1.1x
most under-represented: `J1` 0.17x, `Q2` 0.28x, `Q0>J1` 0.47x, `J0>Q2` 1.06x, `A0>Q0>J1` 1.20x, `K0>Q0>J1` 1.44x, `A0>J0>Q2` 4.81x, `K0>J0>Q2` 8.67x, `J0>K0>Q0>J1` 10.83x, `J0>A0>Q0>J1` 21.67x


# 2026-12-05 06:28 court/gap correlations, player A (leads) vs player B

## deals52: 8,064 hands pairs

**split** - share where player A holds k of the rank (observed / random):

| rank | A holds 0 | A holds 1 | A holds 2 | A holds 3 | A holds 4 |
|---|---|---|---|---|---|
| A | 0.015 / 0.055 | 0.283 / 0.259 | 0.367 / 0.383 | 0.318 / 0.250 | 0.017 / 0.053 |
| J | 0.000 / 0.054 | 0.465 / 0.250 | 0.000 / 0.392 | 0.535 / 0.251 | 0.000 / 0.054 |
| K | 0.000 / 0.056 | 0.229 / 0.244 | 0.529 / 0.398 | 0.242 / 0.248 | 0.000 / 0.054 |
| Q | 0.032 / 0.053 | 0.246 / 0.252 | 0.417 / 0.382 | 0.269 / 0.255 | 0.035 / 0.057 |

**gaps** - mean blanks right after / before each rank; share of after-runs exactly the penalty:

| rank | side | after mean | lift | = penalty | lift | before mean | lift |
|---|---|---|---|---|---|---|---|
| A | A | 0.30 | 0.15 | 0.003 | 0.04 | 0.47 | 0.24 |
| A | B | 0.35 | 0.18 | 0.002 | 0.03 | 0.54 | 0.27 |
| J | A | 3.92 | 1.96 | 0.003 | 0.01 | 4.78 | 2.38 |
| J | B | 4.28 | 2.16 | 0.168 | 0.77 | 4.56 | 2.27 |
| K | A | 0.27 | 0.14 | 0.017 | 0.17 | 1.27 | 0.64 |
| K | B | 0.28 | 0.14 | 0.014 | 0.14 | 1.34 | 0.68 |
| Q | A | 0.44 | 0.22 | 0.018 | 0.12 | 1.24 | 0.63 |
| Q | B | 0.46 | 0.23 | 0.019 | 0.12 | 1.39 | 0.70 |

**tail lemma shape**: A 0.002 (random 0.136), B 0.319 (random 0.136)

**face to face** A[i] vs B[i], share (lift): court/court 0.064 (0.70), court/blank 0.250 (1.15), blank/court 0.238 (1.10), blank/blank 0.448 (0.94)

court vs court lift (row A[i], column B[i]):

| A \ B | A | J | K | Q |
|---|---|---|---|---|
| A | 0.12 | 0.90 | 0.20 | 0.32 |
| J | 1.14 | 0.06 | 2.56 | 0.71 |
| K | 0.17 | 1.17 | 0.19 | 0.46 |
| Q | 0.35 | 1.17 | 0.49 | 0.93 |

**gap correlation** A's k-th gap vs B's k-th gap: r = +0.577 (random -0.057)

**play** (1,133,523 tricks; random 286,408). Blanks paid before an answer, share per court (observed / random):

| court | paid 0 | paid 1 | paid 2 | paid 3 | paid 4 |
|---|---|---|---|---|---|
| J (needs 1) | 0.000 / 0.296 | 1.000 / 0.704 |  |  |  |
| Q (needs 2) | 0.519 / 0.296 | 0.458 / 0.219 | 0.023 / 0.485 |  |  |
| K (needs 3) | 0.565 / 0.298 | 0.302 / 0.216 | 0.000 / 0.154 | 0.133 / 0.332 |  |
| A (needs 4) | 0.479 / 0.296 | 0.380 / 0.217 | 0.000 / 0.155 | 0.000 / 0.108 | 0.140 / 0.225 |

court answered by court, lift per trick:

| first \ answer | J | Q | K | A |
|---|---|---|---|---|
| J | 0.00 | 0.00 | 0.00 | 0.00 |
| Q | 1.23 | 1.49 | 1.83 | 1.62 |
| K | 1.18 | 1.20 | 1.14 | 2.16 |
| A | 0.84 | 1.40 | 0.95 | 0.69 |

courts per trick, share observed / random: 0: 0.000 / 0.004, 1: 0.691 / 0.418, 2: 0.079 / 0.256, 3: 0.078 / 0.150, 4: 0.000 / 0.083, 5: 0.002 / 0.045, 6: 0.074 / 0.023, 7: 0.000 / 0.012, 8: 0.000 / 0.005

most common trick chains:

| chain | share | lift |
|---|---|---|
| `J1` | 0.5323 | 3.17 |
| `K3` | 0.0797 | 1.02 |
| `K1>J1` | 0.0757 | 7.41 |
| `A4` | 0.0685 | 1.27 |
| `K0>A1>J1` | 0.0662 | 72.62 |
| `Q2` | 0.0102 | 0.09 |
| `K0>Q1>J1` | 0.0093 | 10.60 |
| `K1>K0>Q0>A0>Q1>J1` | 0.0049 | new |
| `Q1>K0>K0>A0>Q1>J1` | 0.0049 | new |
| `Q1>K0>Q0>A0>Q1>J1` | 0.0040 | new |
| `K1>K0>Q0>A1>Q1>J1` | 0.0033 | new |
| `Q1>K0>K0>A1>Q1>J1` | 0.0033 | new |
| `Q1>K0>Q0>A0>K1>J1` | 0.0032 | 917.95 |
| `Q1>K0>Q0>A1>Q1>J1` | 0.0027 | new |
| `Q1>K0>A0>A0>Q1>J1` | 0.0024 | new |

most over-represented chains (>= 0.2% of tricks): `Q1>K0>Q0>A0>K1>J1` 918.0x, `K0>A1>J1` 72.6x, `K0>Q1>J1` 10.6x, `K1>J1` 7.4x, `J1` 3.2x, `A4` 1.3x, `K3` 1.0x, `Q2` 0.1x

most under-represented: `Q2` 0.09x, `K3` 1.02x, `A4` 1.27x, `J1` 3.17x, `K1>J1` 7.41x, `K0>Q1>J1` 10.60x, `K0>A1>J1` 72.62x, `Q1>K0>Q0>A0>K1>J1` 917.95x


## deals24: 700 hands pairs

**split** - share where player A holds k of the rank (observed / random):

| rank | A holds 0 | A holds 1 | A holds 2 | A holds 3 | A holds 4 |
|---|---|---|---|---|---|
| A | 0.023 / 0.054 | 0.237 / 0.273 | 0.480 / 0.384 | 0.237 / 0.230 | 0.023 / 0.059 |
| J | 0.000 / 0.041 | 0.300 / 0.240 | 0.100 / 0.427 | 0.600 / 0.247 | 0.000 / 0.044 |
| K | 0.023 / 0.044 | 0.237 / 0.243 | 0.480 / 0.407 | 0.237 / 0.240 | 0.023 / 0.066 |
| Q | 0.000 / 0.043 | 0.300 / 0.253 | 0.400 / 0.430 | 0.300 / 0.234 | 0.000 / 0.040 |

**gaps** - mean blanks right after / before each rank; share of after-runs exactly the penalty:

| rank | side | after mean | lift | = penalty | lift | before mean | lift |
|---|---|---|---|---|---|---|---|
| A | A | 0.12 | 0.28 | 0.000 | 0.00 | 0.78 | 1.70 |
| A | B | 0.15 | 0.35 | 0.000 | 0.00 | 1.00 | 2.15 |
| J | A | 0.78 | 1.75 | 0.174 | 0.83 | 0.04 | 0.10 |
| J | B | 0.71 | 1.60 | 0.118 | 0.51 | 0.00 | 0.00 |
| K | A | 0.12 | 0.28 | 0.000 | 0.00 | 0.78 | 1.71 |
| K | B | 0.15 | 0.33 | 0.000 | 0.00 | 1.00 | 2.45 |
| Q | A | 0.65 | 1.55 | 0.150 | 2.47 | 0.05 | 0.11 |
| Q | B | 0.95 | 2.06 | 0.250 | 3.69 | 0.00 | 0.00 |

**tail lemma shape**: A 0.200 (random 0.069), B 0.200 (random 0.094)

**face to face** A[i] vs B[i], share (lift): court/court 0.400 (0.93), court/blank 0.292 (1.24), blank/court 0.242 (1.03), blank/blank 0.067 (0.68)

court vs court lift (row A[i], column B[i]):

| A \ B | A | J | K | Q |
|---|---|---|---|---|
| A | 0.87 | 1.12 | 0.86 | 1.17 |
| J | 1.00 | 0.35 | 1.00 | 1.21 |
| K | 0.76 | 1.26 | 0.83 | 1.14 |
| Q | 1.19 | 0.60 | 1.18 | 0.00 |

**gap correlation** A's k-th gap vs B's k-th gap: r = -0.113 (random -0.080)

**play** (10,920 tricks; random 2,253). Blanks paid before an answer, share per court (observed / random):

| court | paid 0 | paid 1 | paid 2 | paid 3 | paid 4 |
|---|---|---|---|---|---|
| J (needs 1) | 0.662 / 0.661 | 0.338 / 0.339 |  |  |  |
| Q (needs 2) | 0.328 / 0.674 | 0.328 / 0.233 | 0.345 / 0.093 |  |  |
| K (needs 3) | 0.859 / 0.644 | 0.141 / 0.251 | 0.000 / 0.081 | 0.000 / 0.024 |  |
| A (needs 4) | 0.859 / 0.657 | 0.141 / 0.243 | 0.000 / 0.077 | 0.000 / 0.019 | 0.000 / 0.004 |

court answered by court, lift per trick:

| first \ answer | J | Q | K | A |
|---|---|---|---|---|
| J | 0.00 | 1.93 | 0.88 | 0.84 |
| Q | 1.32 | 0.00 | 0.65 | 0.67 |
| K | 1.25 | 1.19 | 0.98 | 0.99 |
| A | 1.17 | 1.15 | 0.99 | 0.98 |

courts per trick, share observed / random: 0: 0.000 / 0.000, 1: 0.019 / 0.114, 2: 0.013 / 0.097, 3: 0.019 / 0.108, 4: 0.013 / 0.083, 5: 0.013 / 0.093, 6: 0.474 / 0.061, 7: 0.449 / 0.076, 8: 0.000 / 0.067

most common trick chains:

| chain | share | lift |
|---|---|---|
| `A1>K0>Q1>K0>J0>Q2` | 0.0659 | new |
| `A1>A0>Q1>K0>J0>Q2` | 0.0659 | new |
| `K1>A0>Q1>A0>J0>Q2` | 0.0659 | new |
| `K1>K0>Q1>A0>J0>Q2` | 0.0659 | new |
| `A1>K0>Q1>A0>J0>Q2` | 0.0659 | new |
| `K1>A0>Q1>K0>J0>Q2` | 0.0659 | new |
| `A0>K0>K0>J0>A0>Q0>J1` | 0.0385 | new |
| `A0>A0>K0>J0>K0>Q0>J1` | 0.0385 | new |
| `A0>K0>A0>J0>K0>Q0>J1` | 0.0385 | new |
| `K0>K0>A0>J0>A0>Q0>J1` | 0.0385 | new |
| `K0>A0>K0>J0>A0>Q0>J1` | 0.0385 | new |
| `K0>A0>A0>J0>K0>Q0>J1` | 0.0385 | new |
| `A1>A0>Q1>A0>J0>Q2` | 0.0330 | new |
| `K1>K0>Q1>K0>J0>Q2` | 0.0330 | new |
| `A0>K0>A0>J0>A0>Q0>J1` | 0.0256 | new |

most over-represented chains (>= 0.2% of tricks): `K0>J0>Q2` 14.4x, `J0>K0>Q0>J1` 7.2x, `J0>Q2` 1.8x, `K0>Q0>J1` 1.2x, `A0>Q0>J1` 0.9x, `Q0>J1` 0.3x, `Q2` 0.3x, `J1` 0.2x

most under-represented: `J1` 0.18x, `Q2` 0.31x, `Q0>J1` 0.34x, `A0>Q0>J1` 0.90x, `K0>Q0>J1` 1.20x, `J0>Q2` 1.81x, `J0>K0>Q0>J1` 7.22x, `K0>J0>Q2` 14.44x


## deals32: 3,049,970 hands pairs

**split** - share where player A holds k of the rank (observed / random):

| rank | A holds 0 | A holds 1 | A holds 2 | A holds 3 | A holds 4 |
|---|---|---|---|---|---|
| A | 0.033 / 0.051 | 0.242 / 0.249 | 0.445 / 0.400 | 0.245 / 0.250 | 0.034 / 0.051 |
| J | 0.000 / 0.051 | 0.480 / 0.249 | 0.000 / 0.401 | 0.520 / 0.249 | 0.000 / 0.051 |
| K | 0.033 / 0.050 | 0.242 / 0.249 | 0.444 / 0.400 | 0.246 / 0.249 | 0.034 / 0.051 |
| Q | 0.032 / 0.051 | 0.240 / 0.249 | 0.448 / 0.400 | 0.247 / 0.249 | 0.033 / 0.051 |

**gaps** - mean blanks right after / before each rank; share of after-runs exactly the penalty:

| rank | side | after mean | lift | = penalty | lift | before mean | lift |
|---|---|---|---|---|---|---|---|
| A | A | 0.67 | 0.75 | 0.000 | 0.00 | 0.93 | 1.05 |
| A | B | 0.71 | 0.80 | 0.000 | 0.00 | 0.88 | 1.00 |
| J | A | 1.27 | 1.44 | 0.005 | 0.02 | 1.03 | 1.17 |
| J | B | 1.51 | 1.71 | 0.250 | 0.97 | 1.06 | 1.20 |
| K | A | 0.66 | 0.75 | 0.001 | 0.02 | 0.93 | 1.05 |
| K | B | 0.71 | 0.80 | 0.001 | 0.02 | 0.88 | 1.00 |
| Q | A | 0.61 | 0.70 | 0.043 | 0.35 | 0.89 | 1.01 |
| Q | B | 0.64 | 0.73 | 0.048 | 0.39 | 0.86 | 0.97 |

**tail lemma shape**: A 0.000 (random 0.119), B 0.480 (random 0.120)

**face to face** A[i] vs B[i], share (lift): court/court 0.233 (0.96), court/blank 0.270 (1.05), blank/court 0.263 (1.02), blank/blank 0.233 (0.96)

court vs court lift (row A[i], column B[i]):

| A \ B | A | J | K | Q |
|---|---|---|---|---|
| A | 0.75 | 1.37 | 0.74 | 0.68 |
| J | 1.44 | 0.00 | 1.44 | 1.46 |
| K | 0.74 | 1.37 | 0.75 | 0.68 |
| Q | 0.73 | 1.34 | 0.73 | 0.81 |

**gap correlation** A's k-th gap vs B's k-th gap: r = -0.246 (random -0.053)

**play** (180,315,316 tricks; random 26,105,447). Blanks paid before an answer, share per court (observed / random):

| court | paid 0 | paid 1 | paid 2 | paid 3 | paid 4 |
|---|---|---|---|---|---|
| J (needs 1) | 0.000 / 0.492 | 1.000 / 0.508 |  |  |  |
| Q (needs 2) | 0.285 / 0.490 | 0.715 / 0.266 | 0.000 / 0.244 |  |  |
| K (needs 3) | 0.262 / 0.489 | 0.706 / 0.266 | 0.032 / 0.133 | 0.000 / 0.111 |  |
| A (needs 4) | 0.262 / 0.489 | 0.706 / 0.266 | 0.032 / 0.133 | 0.000 / 0.064 | 0.000 / 0.048 |

court answered by court, lift per trick:

| first \ answer | J | Q | K | A |
|---|---|---|---|---|
| J | 0.00 | 0.00 | 0.00 | 0.00 |
| Q | 1.05 | 0.98 | 0.84 | 0.84 |
| K | 0.87 | 0.76 | 0.80 | 0.79 |
| A | 0.81 | 0.71 | 0.74 | 0.75 |

courts per trick, share observed / random: 0: 0.000 / 0.005, 1: 0.395 / 0.217, 2: 0.202 / 0.174, 3: 0.000 / 0.146, 4: 0.193 / 0.113, 5: 0.000 / 0.093, 6: 0.000 / 0.069, 7: 0.210 / 0.055, 8: 0.000 / 0.040

most common trick chains:

| chain | share | lift |
|---|---|---|
| `J1` | 0.3948 | 3.51 |
| `A1>J1` | 0.0693 | 8.85 |
| `K1>J1` | 0.0693 | 9.00 |
| `Q1>J1` | 0.0632 | 8.37 |
| `A1>K0>Q1>J1` | 0.0046 | 46.73 |
| `K1>A0>Q1>J1` | 0.0046 | 45.01 |
| `A1>K1>Q1>J1` | 0.0043 | 94.43 |
| `K1>A1>Q1>J1` | 0.0043 | 90.55 |
| `Q1>A1>K1>J1` | 0.0040 | 88.54 |
| `Q1>K1>A1>J1` | 0.0040 | 87.87 |
| `A1>Q1>K1>J1` | 0.0039 | 91.06 |
| `K1>Q1>A1>J1` | 0.0039 | 89.72 |
| `Q1>K0>A1>J1` | 0.0039 | 41.47 |
| `Q1>A0>K1>J1` | 0.0039 | 39.21 |
| `Q1>Q0>K1>J1` | 0.0039 | 57.16 |

most over-represented chains (>= 0.2% of tricks): `Q1>Q1>A1>J1` 109.8x, `Q1>Q1>K1>J1` 107.0x, `Q1>K1>Q1>J1` 105.3x, `K1>Q1>Q1>J1` 98.8x, `A1>Q1>Q1>J1` 97.9x, `A1>K1>K1>J1` 97.0x, `Q1>A1>Q1>J1` 96.6x, `K1>K1>A1>J1` 95.1x, `A1>K1>Q1>J1` 94.4x, `K1>A1>A1>J1` 93.9x

most under-represented: `J1` 3.51x, `Q1>J1` 8.37x, `A1>J1` 8.85x, `K1>J1` 9.00x, `Q1>A0>K1>J1` 39.21x, `A1>Q0>K1>J1` 39.26x, `K1>Q0>K1>J1` 40.20x, `A1>Q0>A1>J1` 40.32x, `Q1>A0>A1>J1` 40.51x, `K1>Q0>A1>J1` 40.75x


## jack: 3,762 hands pairs

**split** - share where player A holds k of the rank (observed / random):

| rank | A holds 0 | A holds 1 | A holds 2 | A holds 3 | A holds 4 |
|---|---|---|---|---|---|
| H | 0.000 / 0.000 | 0.000 / 0.000 | 0.000 / 0.006 | 0.009 / 0.031 | 0.094 / 0.098 |
| J | 0.000 / 0.057 | 0.359 / 0.236 | 0.374 / 0.402 | 0.267 / 0.251 | 0.000 / 0.053 |

**gaps** - mean blanks right after / before each rank; share of after-runs exactly the penalty:

| rank | side | after mean | lift | = penalty | lift | before mean | lift |
|---|---|---|---|---|---|---|---|
| H | A | 0.97 | 0.90 | 0.000 | - | 1.16 | 1.06 |
| H | B | 0.96 | 0.87 | 0.000 | - | 1.14 | 1.04 |
| J | A | 1.55 | 1.43 | 0.082 | 0.32 | 1.18 | 1.10 |
| J | B | 1.65 | 1.52 | 0.103 | 0.41 | 1.16 | 1.07 |

**tail lemma shape**: A 0.108 (random 0.072), B 0.156 (random 0.057)

**face to face** A[i] vs B[i], share (lift): court/court 0.180 (0.93), court/blank 0.266 (1.04), blank/court 0.269 (1.07), blank/blank 0.285 (0.95)

court vs court lift (row A[i], column B[i]):

| A \ B | H | J |
|---|---|---|
| H | 0.92 | 1.05 |
| J | 0.86 | 0.80 |

**gap correlation** A's k-th gap vs B's k-th gap: r = -0.282 (random -0.048)


## bank full pack 52, reach=no: 625,370 hands pairs

**split** - share where player A holds k of the rank (observed / random):

| rank | A holds 0 | A holds 1 | A holds 2 | A holds 3 | A holds 4 |
|---|---|---|---|---|---|
| A | 0.000 / 0.000 | 0.001 / 0.000 | 0.000 / 0.005 | 0.000 / 0.145 | 0.999 / 0.850 |
| J | 0.000 / 0.000 | 0.001 / 0.000 | 0.000 / 0.005 | 0.999 / 0.145 | 0.000 / 0.849 |
| K | 0.000 / 0.000 | 0.001 / 0.000 | 0.000 / 0.005 | 0.000 / 0.145 | 0.999 / 0.849 |
| Q | 0.000 / 0.000 | 0.001 / 0.000 | 0.000 / 0.005 | 0.000 / 0.145 | 0.999 / 0.850 |

**gaps** - mean blanks right after / before each rank; share of after-runs exactly the penalty:

| rank | side | after mean | lift | = penalty | lift | before mean | lift |
|---|---|---|---|---|---|---|---|
| A | A | 0.93 | 0.44 | 0.001 | 0.01 | 1.12 | 0.53 |
| A | B | 1.23 | 3.28 | 0.000 | 0.00 | 1.93 | 5.10 |
| J | A | 1.68 | 0.80 | 0.334 | 1.53 | 6.62 | 3.13 |
| J | B | 1.00 | 2.66 | 0.998 | 2.85 | 0.01 | 0.01 |
| K | A | 0.88 | 0.41 | 0.002 | 0.02 | 1.23 | 0.58 |
| K | B | 0.82 | 2.18 | 0.050 | 30.23 | 1.27 | 3.37 |
| Q | A | 0.76 | 0.36 | 0.000 | 0.00 | 1.18 | 0.56 |
| Q | B | 1.60 | 4.24 | 0.000 | 0.00 | 0.63 | 1.66 |

**tail lemma shape**: A 1.000 (random 0.137), B 1.000 (random 0.055)

**face to face** A[i] vs B[i], share (lift): court/court 0.001 (0.01), court/blank 0.001 (0.00), blank/court 0.499 (2.29), blank/blank 0.500 (1.05)

court vs court lift (row A[i], column B[i]):

| A \ B | A | J | K | Q |
|---|---|---|---|---|
| A | 0.01 | 0.00 | 0.01 | 0.00 |
| J | 0.00 | 0.01 | 0.00 | 0.00 |
| K | 0.01 | 0.00 | 0.03 | 0.01 |
| Q | 0.01 | 0.00 | 0.01 | 0.00 |

**gap correlation** A's k-th gap vs B's k-th gap: r = -0.370 (random -0.021)

**play** (40,260,728 tricks; random 2,780,582). Blanks paid before an answer, share per court (observed / random):

| court | paid 0 | paid 1 | paid 2 | paid 3 | paid 4 |
|---|---|---|---|---|---|
| J (needs 1) | 0.000 / 0.317 | 1.000 / 0.683 |  |  |  |
| Q (needs 2) | 0.193 / 0.319 | 0.793 / 0.238 | 0.014 / 0.444 |  |  |
| K (needs 3) | 0.169 / 0.319 | 0.754 / 0.239 | 0.071 / 0.158 | 0.006 / 0.284 |  |
| A (needs 4) | 0.164 / 0.317 | 0.758 / 0.238 | 0.073 / 0.158 | 0.004 / 0.098 | 0.001 / 0.189 |

court answered by court, lift per trick:

| first \ answer | J | Q | K | A |
|---|---|---|---|---|
| J | 0.00 | 0.00 | 0.00 | 0.00 |
| Q | 2.43 | 2.49 | 1.98 | 1.98 |
| K | 1.94 | 1.56 | 1.80 | 1.82 |
| A | 1.72 | 1.35 | 1.58 | 1.63 |

courts per trick, share observed / random: 0: 0.000 / 0.044, 1: 0.501 / 0.430, 2: 0.169 / 0.251, 3: 0.007 / 0.141, 4: 0.158 / 0.069, 5: 0.006 / 0.035, 6: 0.000 / 0.016, 7: 0.158 / 0.008, 8: 0.000 / 0.003

most common trick chains:

| chain | share | lift |
|---|---|---|
| `J1` | 0.4903 | 3.05 |
| `Q1>J1` | 0.0583 | 6.41 |
| `K1>J1` | 0.0558 | 6.12 |
| `A1>J1` | 0.0540 | 5.94 |
| `Q2` | 0.0075 | 0.07 |
| `Q1>Q1>A1>J1` | 0.0041 | 159.31 |
| `Q1>Q1>K1>J1` | 0.0041 | 135.45 |
| `Q1>K1>A1>J1` | 0.0038 | 137.39 |
| `K1>Q1>A1>J1` | 0.0038 | 123.86 |
| `A1>K1>Q1>J1` | 0.0037 | 88.47 |
| `Q1>A1>K1>J1` | 0.0037 | 113.47 |
| `A1>Q1>K1>J1` | 0.0037 | 116.05 |
| `K1>A1>Q1>J1` | 0.0037 | 104.21 |
| `K1>K1>A1>J1` | 0.0035 | 142.71 |
| `A1>K1>A1>J1` | 0.0035 | 134.65 |

most over-represented chains (>= 0.2% of tricks): `Q1>Q1>Q1>J1` 292.5x, `K1>A1>A1>J1` 164.9x, `Q1>Q1>A1>J1` 159.3x, `K1>Q1>K1>J1` 156.3x, `A1>Q1>Q1>J1` 153.9x, `Q1>A1>A1>J1` 149.0x, `K1>Q1>Q1>J1` 146.5x, `K1>K1>A1>J1` 142.7x, `Q1>K1>A1>J1` 137.4x, `Q1>A1>Q1>J1` 137.1x

most under-represented: `K3` 0.05x, `Q2` 0.07x, `J1` 3.05x, `Q1>A1>J1` 4.77x, `A1>J1` 5.94x, `K1>J1` 6.12x, `Q1>J1` 6.41x, `A1>K0>Q1>J1` 46.39x, `Q1>A0>K1>J1` 46.87x, `K1>A0>Q1>J1` 50.80x


## bank full pack 52, reach=yes: 258 hands pairs

**split** - share where player A holds k of the rank (observed / random):

| rank | A holds 0 | A holds 1 | A holds 2 | A holds 3 | A holds 4 |
|---|---|---|---|---|---|
| A | 0.000 / 0.008 | 0.062 / 0.016 | 0.000 / 0.039 | 0.000 / 0.128 | 0.938 / 0.810 |
| J | 0.000 / 0.000 | 0.062 / 0.031 | 0.000 / 0.019 | 0.938 / 0.112 | 0.000 / 0.837 |
| K | 0.000 / 0.004 | 0.062 / 0.027 | 0.000 / 0.019 | 0.000 / 0.171 | 0.938 / 0.779 |
| Q | 0.062 / 0.016 | 0.000 / 0.008 | 0.000 / 0.027 | 0.000 / 0.128 | 0.938 / 0.822 |

**gaps** - mean blanks right after / before each rank; share of after-runs exactly the penalty:

| rank | side | after mean | lift | = penalty | lift | before mean | lift |
|---|---|---|---|---|---|---|---|
| A | A | 1.07 | 0.52 | 0.222 | 2.80 | 1.15 | 0.56 |
| A | B | 0.62 | 0.54 | 0.125 | 2.28 | 1.62 | 1.15 |
| J | A | 1.65 | 0.78 | 0.348 | 1.62 | 7.31 | 3.51 |
| J | B | 1.28 | 1.09 | 0.890 | 2.08 | 0.14 | 0.13 |
| K | A | 0.92 | 0.43 | 0.246 | 2.21 | 1.48 | 0.74 |
| K | B | 1.12 | 0.83 | 0.375 | 9.88 | 0.29 | 0.32 |
| Q | A | 0.49 | 0.24 | 0.000 | 0.00 | 0.52 | 0.23 |
| Q | B | 0.94 | 0.86 | 0.000 | 0.00 | 1.94 | 1.55 |

**tail lemma shape**: A 1.000 (random 0.128), B 1.000 (random 0.058)

**face to face** A[i] vs B[i], share (lift): court/court 0.014 (0.18), court/blank 0.043 (0.19), blank/court 0.450 (2.09), blank/blank 0.493 (1.04)

court vs court lift (row A[i], column B[i]):

| A \ B | A | J | K | Q |
|---|---|---|---|---|
| A | 0.33 | 0.00 | 0.00 | 1.50 |
| J | 0.40 | 0.00 | 0.00 | 0.50 |
| K | 0.00 | 0.00 | 0.33 | 0.33 |
| Q | 0.00 | 0.00 | 0.00 | - |

**gap correlation** A's k-th gap vs B's k-th gap: r = -0.713 (random -0.114)

**play** (30,898 tricks; random 1,461). Blanks paid before an answer, share per court (observed / random):

| court | paid 0 | paid 1 | paid 2 | paid 3 | paid 4 |
|---|---|---|---|---|---|
| J (needs 1) | 0.000 / 0.302 | 1.000 / 0.698 |  |  |  |
| Q (needs 2) | 0.524 / 0.335 | 0.457 / 0.220 | 0.019 / 0.445 |  |  |
| K (needs 3) | 0.565 / 0.336 | 0.302 / 0.216 | 0.000 / 0.149 | 0.133 / 0.299 |  |
| A (needs 4) | 0.473 / 0.310 | 0.384 / 0.238 | 0.000 / 0.143 | 0.000 / 0.092 | 0.143 / 0.217 |

court answered by court, lift per trick:

| first \ answer | J | Q | K | A |
|---|---|---|---|---|
| J | 0.00 | 0.00 | 0.00 | 0.00 |
| Q | 1.38 | 1.84 | 2.30 | 1.56 |
| K | 1.38 | 1.38 | 1.20 | 2.28 |
| A | 1.02 | 1.57 | 1.12 | 0.85 |

courts per trick, share observed / random: 0: 0.000 / 0.037, 1: 0.689 / 0.421, 2: 0.078 / 0.266, 3: 0.080 / 0.141, 4: 0.000 / 0.067, 5: 0.003 / 0.031, 6: 0.075 / 0.020, 7: 0.000 / 0.010, 8: 0.000 / 0.003

most common trick chains:

| chain | share | lift |
|---|---|---|
| `J1` | 0.5324 | 3.23 |
| `K3` | 0.0790 | 1.19 |
| `K1>J1` | 0.0766 | 5.89 |
| `K0>A1>J1` | 0.0694 | 50.69 |
| `A4` | 0.0694 | 1.51 |
| `Q2` | 0.0084 | 0.09 |
| `K0>Q1>J1` | 0.0074 | 10.88 |
| `K1>K0>Q0>A0>Q1>J1` | 0.0047 | new |
| `Q1>K0>K0>A0>Q1>J1` | 0.0047 | new |
| `Q1>K0>Q0>A0>Q1>J1` | 0.0047 | new |
| `Q1>K0>Q0>A0>K1>J1` | 0.0047 | new |
| `K1>K0>Q0>A1>Q1>J1` | 0.0031 | new |
| `Q1>K0>K0>A1>Q1>J1` | 0.0031 | new |
| `Q1>K0>Q0>A1>K1>J1` | 0.0031 | new |
| `Q1>K0>Q0>A1>Q1>J1` | 0.0031 | new |

most over-represented chains (>= 0.2% of tricks): `K0>A1>J1` 50.7x, `K0>Q1>J1` 10.9x, `K1>J1` 5.9x, `J1` 3.2x, `A4` 1.5x, `K3` 1.2x, `Q2` 0.1x

most under-represented: `Q2` 0.09x, `K3` 1.19x, `A4` 1.51x, `J1` 3.23x, `K1>J1` 5.89x, `K0>Q1>J1` 10.88x, `K0>A1>J1` 50.69x


## bank full pack, all sizes, reach=no: 4,139,854 hands pairs

**split** - share where player A holds k of the rank (observed / random):

| rank | A holds 0 | A holds 1 | A holds 2 | A holds 3 | A holds 4 |
|---|---|---|---|---|---|
| A | 0.033 / 0.080 | 0.118 / 0.094 | 0.050 / 0.045 | 0.020 / 0.140 | 0.778 / 0.641 |
| J | 0.000 / 0.080 | 0.222 / 0.094 | 0.000 / 0.045 | 0.778 / 0.140 | 0.000 / 0.641 |
| K | 0.178 / 0.080 | 0.039 / 0.094 | 0.004 / 0.045 | 0.000 / 0.140 | 0.778 / 0.641 |
| Q | 0.198 / 0.080 | 0.023 / 0.094 | 0.001 / 0.045 | 0.000 / 0.140 | 0.778 / 0.641 |

**gaps** - mean blanks right after / before each rank; share of after-runs exactly the penalty:

| rank | side | after mean | lift | = penalty | lift | before mean | lift |
|---|---|---|---|---|---|---|---|
| A | A | 0.85 | 0.53 | 0.000 | 0.00 | 1.11 | 0.69 |
| A | B | 0.85 | 0.90 | 0.000 | 0.00 | 0.86 | 0.91 |
| J | A | 1.62 | 1.00 | 0.391 | 1.65 | 4.35 | 2.69 |
| J | B | 1.31 | 1.39 | 0.693 | 2.60 | 0.55 | 0.58 |
| K | A | 0.78 | 0.48 | 0.006 | 0.06 | 1.06 | 0.66 |
| K | B | 0.86 | 0.91 | 0.009 | 0.15 | 0.83 | 0.87 |
| Q | A | 0.64 | 0.40 | 0.000 | 0.00 | 1.02 | 0.63 |
| Q | B | 0.73 | 0.78 | 0.000 | 0.00 | 0.87 | 0.92 |

**tail lemma shape**: A 1.000 (random 0.132), B 1.000 (random 0.073)

**face to face** A[i] vs B[i], share (lift): court/court 0.100 (0.58), court/blank 0.075 (0.31), blank/court 0.417 (1.70), blank/blank 0.408 (1.21)

court vs court lift (row A[i], column B[i]):

| A \ B | A | J | K | Q |
|---|---|---|---|---|
| A | 2.11 | 0.67 | 1.31 | 1.06 |
| J | 0.68 | 0.59 | 1.09 | 1.26 |
| K | 0.05 | 0.27 | 0.09 | 0.05 |
| Q | 0.03 | 0.09 | 0.05 | 0.03 |

**gap correlation** A's k-th gap vs B's k-th gap: r = -0.426 (random -0.107)

**play** (253,220,142 tricks; random 17,772,953). Blanks paid before an answer, share per court (observed / random):

| court | paid 0 | paid 1 | paid 2 | paid 3 | paid 4 |
|---|---|---|---|---|---|
| J (needs 1) | 0.000 / 0.412 | 1.000 / 0.588 |  |  |  |
| Q (needs 2) | 0.239 / 0.412 | 0.752 / 0.260 | 0.009 / 0.328 |  |  |
| K (needs 3) | 0.223 / 0.412 | 0.718 / 0.259 | 0.053 / 0.148 | 0.006 / 0.181 |  |
| A (needs 4) | 0.216 / 0.412 | 0.724 / 0.259 | 0.055 / 0.148 | 0.003 / 0.080 | 0.002 / 0.102 |

court answered by court, lift per trick:

| first \ answer | J | Q | K | A |
|---|---|---|---|---|
| J | 0.00 | 0.00 | 0.00 | 0.00 |
| Q | 1.59 | 1.57 | 1.30 | 1.30 |
| K | 1.34 | 1.07 | 1.20 | 1.21 |
| A | 1.23 | 0.97 | 1.09 | 1.12 |

courts per trick, share observed / random: 0: 0.000 / 0.027, 1: 0.462 / 0.341, 2: 0.183 / 0.226, 3: 0.008 / 0.156, 4: 0.170 / 0.093, 5: 0.006 / 0.060, 6: 0.000 / 0.036, 7: 0.170 / 0.024, 8: 0.000 / 0.015

most common trick chains:

| chain | share | lift |
|---|---|---|
| `J1` | 0.4515 | 3.23 |
| `Q1>J1` | 0.0623 | 7.22 |
| `K1>J1` | 0.0610 | 7.10 |
| `A1>J1` | 0.0584 | 6.76 |
| `Q2` | 0.0054 | 0.07 |
| `Q1>Q0>A1>J1` | 0.0038 | 92.33 |
| `K3` | 0.0037 | 0.09 |
| `Q1>Q1>A1>J1` | 0.0037 | 137.31 |
| `Q1>Q0>K1>J1` | 0.0037 | 87.58 |
| `Q1>Q1>K1>J1` | 0.0037 | 140.07 |
| `Q1>K1>A1>J1` | 0.0036 | 106.55 |
| `K1>Q1>A1>J1` | 0.0036 | 97.56 |
| `Q1>K0>A1>J1` | 0.0036 | 56.22 |
| `K1>Q0>A1>J1` | 0.0036 | 62.28 |
| `Q1>A1>K1>J1` | 0.0035 | 93.41 |

most over-represented chains (>= 0.2% of tricks): `Q1>Q1>Q1>J1` 162.2x, `Q1>Q1>K1>J1` 140.1x, `Q1>Q1>A1>J1` 137.3x, `K1>K1>A1>J1` 118.4x, `K1>Q1>Q1>J1` 111.2x, `K1>A1>A1>J1` 111.1x, `Q1>Q0>Q1>J1` 107.7x, `Q1>K1>A1>J1` 106.6x, `K1>A1>K1>J1` 105.0x, `K1>Q1>K1>J1` 104.3x

most under-represented: `Q2` 0.07x, `K3` 0.09x, `J1` 3.23x, `A1>J1` 6.76x, `K1>J1` 7.10x, `Q1>J1` 7.22x, `A1>A0>Q1>J1` 46.02x, `A1>K0>Q1>J1` 48.05x, `K1>A0>Q1>J1` 48.77x, `Q1>A0>K1>J1` 50.20x


## bank full pack, all sizes, reach=odd: 4,542,495 hands pairs

**split** - share where player A holds k of the rank (observed / random):

| rank | A holds 0 | A holds 1 | A holds 2 | A holds 3 | A holds 4 |
|---|---|---|---|---|---|
| A | 0.025 / 0.117 | 0.197 / 0.146 | 0.089 / 0.073 | 0.036 / 0.129 | 0.654 / 0.535 |
| J | 0.000 / 0.117 | 0.342 / 0.147 | 0.008 / 0.073 | 0.650 / 0.129 | 0.000 / 0.535 |
| K | 0.270 / 0.117 | 0.067 / 0.147 | 0.009 / 0.073 | 0.002 / 0.129 | 0.651 / 0.535 |
| Q | 0.301 / 0.117 | 0.043 / 0.147 | 0.003 / 0.073 | 0.002 / 0.129 | 0.651 / 0.535 |

**gaps** - mean blanks right after / before each rank; share of after-runs exactly the penalty:

| rank | side | after mean | lift | = penalty | lift | before mean | lift |
|---|---|---|---|---|---|---|---|
| A | A | 0.86 | 0.57 | 0.000 | 0.00 | 1.14 | 0.75 |
| A | B | 0.74 | 0.80 | 0.000 | 0.00 | 0.76 | 0.82 |
| J | A | 1.57 | 1.04 | 0.433 | 1.80 | 3.95 | 2.60 |
| J | B | 1.41 | 1.52 | 0.591 | 2.25 | 0.65 | 0.70 |
| K | A | 0.76 | 0.50 | 0.004 | 0.05 | 1.03 | 0.68 |
| K | B | 0.76 | 0.82 | 0.001 | 0.02 | 0.76 | 0.82 |
| Q | A | 0.62 | 0.41 | 0.000 | 0.00 | 0.96 | 0.64 |
| Q | B | 0.63 | 0.68 | 0.000 | 0.00 | 0.83 | 0.89 |

**tail lemma shape**: A 1.000 (random 0.130), B 1.000 (random 0.081)

**face to face** A[i] vs B[i], share (lift): court/court 0.136 (0.69), court/blank 0.105 (0.42), blank/court 0.399 (1.59), blank/blank 0.360 (1.19)

court vs court lift (row A[i], column B[i]):

| A \ B | A | J | K | Q |
|---|---|---|---|---|
| A | 2.36 | 0.93 | 1.61 | 1.43 |
| J | 0.75 | 0.52 | 1.17 | 1.33 |
| K | 0.07 | 0.39 | 0.12 | 0.09 |
| Q | 0.04 | 0.19 | 0.09 | 0.08 |

**gap correlation** A's k-th gap vs B's k-th gap: r = -0.373 (random -0.095)

**play** (275,349,699 tricks; random 20,441,506). Blanks paid before an answer, share per court (observed / random):

| court | paid 0 | paid 1 | paid 2 | paid 3 | paid 4 |
|---|---|---|---|---|---|
| J (needs 1) | 0.000 / 0.439 | 1.000 / 0.561 |  |  |  |
| Q (needs 2) | 0.248 / 0.439 | 0.748 / 0.262 | 0.004 / 0.298 |  |  |
| K (needs 3) | 0.229 / 0.439 | 0.720 / 0.262 | 0.047 / 0.143 | 0.004 / 0.156 |  |
| A (needs 4) | 0.225 / 0.438 | 0.723 / 0.262 | 0.048 / 0.143 | 0.003 / 0.074 | 0.001 / 0.083 |

court answered by court, lift per trick:

| first \ answer | J | Q | K | A |
|---|---|---|---|---|
| J | 0.00 | 0.00 | 0.00 | 0.00 |
| Q | 1.41 | 1.40 | 1.16 | 1.17 |
| K | 1.20 | 0.99 | 1.08 | 1.09 |
| A | 1.11 | 0.90 | 0.99 | 1.01 |

courts per trick, share observed / random: 0: 0.000 / 0.022, 1: 0.444 / 0.311, 2: 0.184 / 0.214, 3: 0.009 / 0.156, 4: 0.176 / 0.098, 5: 0.006 / 0.069, 6: 0.002 / 0.044, 7: 0.175 / 0.031, 8: 0.001 / 0.021

most common trick chains:

| chain | share | lift |
|---|---|---|
| `J1` | 0.4387 | 3.30 |
| `K1>J1` | 0.0623 | 7.48 |
| `Q1>J1` | 0.0607 | 7.23 |
| `A1>J1` | 0.0606 | 7.21 |
| `Q1>Q0>A1>J1` | 0.0039 | 77.42 |
| `Q1>Q0>K1>J1` | 0.0039 | 83.67 |
| `Q1>K0>A1>J1` | 0.0038 | 53.96 |
| `K1>Q0>A1>J1` | 0.0037 | 51.11 |
| `Q1>Q1>A1>J1` | 0.0037 | 138.41 |
| `A1>K0>Q1>J1` | 0.0037 | 48.54 |
| `K1>A0>Q1>J1` | 0.0037 | 48.42 |
| `Q1>A0>K1>J1` | 0.0037 | 52.46 |
| `A1>Q0>K1>J1` | 0.0037 | 49.89 |
| `Q1>Q1>K1>J1` | 0.0036 | 143.41 |
| `Q1>K1>A1>J1` | 0.0036 | 97.94 |

most over-represented chains (>= 0.2% of tricks): `Q1>Q1>Q1>J1` 160.6x, `Q1>Q1>K1>J1` 143.4x, `Q1>Q1>A1>J1` 138.4x, `K1>K1>A1>J1` 121.7x, `K1>Q1>Q1>J1` 110.4x, `Q1>K1>Q1>J1` 109.2x, `K1>A1>A1>J1` 109.0x, `A1>K1>A1>J1` 106.2x, `Q1>A1>Q1>J1` 103.8x, `A1>K1>K1>J1` 99.9x

most under-represented: `Q2` 0.03x, `K3` 0.06x, `J1` 3.30x, `A1>J1` 7.21x, `Q1>J1` 7.23x, `K1>J1` 7.48x, `A1>A0>Q1>J1` 46.96x, `K1>A0>Q1>J1` 48.42x, `A1>K0>Q1>J1` 48.54x, `A1>Q0>K1>J1` 49.89x


## bank full pack, all sizes, reach=unknown: 30 hands pairs

**split** - share where player A holds k of the rank (observed / random):

| rank | A holds 0 | A holds 1 | A holds 2 | A holds 3 | A holds 4 |
|---|---|---|---|---|---|
| A | 0.000 / 0.000 | 0.000 / 0.200 | 0.033 / 0.333 | 0.533 / 0.233 | 0.433 / 0.233 |
| J | 0.000 / 0.033 | 0.000 / 0.133 | 0.000 / 0.233 | 1.000 / 0.367 | 0.000 / 0.233 |
| K | 0.000 / 0.033 | 0.267 / 0.167 | 0.433 / 0.300 | 0.200 / 0.233 | 0.100 / 0.267 |
| Q | 0.000 / 0.000 | 0.733 / 0.067 | 0.000 / 0.367 | 0.000 / 0.300 | 0.267 / 0.267 |

**gaps** - mean blanks right after / before each rank; share of after-runs exactly the penalty:

| rank | side | after mean | lift | = penalty | lift | before mean | lift |
|---|---|---|---|---|---|---|---|
| A | A | 0.79 | 0.58 | 0.000 | 0.00 | 1.32 | 1.04 |
| A | B | 0.89 | 0.59 | 0.000 | 0.00 | 1.17 | 0.76 |
| J | A | 1.67 | 1.50 | 0.333 | 1.46 | 0.53 | 0.52 |
| J | B | 1.00 | 1.08 | 1.000 | 5.86 | 0.80 | 1.56 |
| K | A | 0.66 | 0.65 | 0.000 | 0.00 | 1.58 | 1.41 |
| K | B | 0.93 | 0.91 | 0.000 | - | 1.66 | 1.24 |
| Q | A | 1.35 | 1.12 | 0.000 | 0.00 | 1.70 | 1.24 |
| Q | B | 1.73 | 2.56 | 0.000 | 0.00 | 0.67 | 0.77 |

**tail lemma shape**: A 1.000 (random 0.100), B 1.000 (random 0.167)

**face to face** A[i] vs B[i], share (lift): court/court 0.105 (0.65), court/blank 0.298 (1.03), blank/court 0.340 (1.24), blank/blank 0.257 (0.94)

court vs court lift (row A[i], column B[i]):

| A \ B | A | J | K | Q |
|---|---|---|---|---|
| A | 0.33 | 1.50 | 2.50 | 1.00 |
| J | 0.40 | 0.00 | 8.00 | 1.33 |
| K | 0.00 | 0.00 | 0.00 | 0.00 |
| Q | 0.00 | 0.00 | 0.00 | 0.00 |

**gap correlation** A's k-th gap vs B's k-th gap: r = -0.295 (random -0.003)

**play** (4,620 tricks; random 328). Blanks paid before an answer, share per court (observed / random):

| court | paid 0 | paid 1 | paid 2 | paid 3 | paid 4 |
|---|---|---|---|---|---|
| J (needs 1) | 0.000 / 0.464 | 1.000 / 0.536 |  |  |  |
| Q (needs 2) | 0.130 / 0.407 | 0.670 / 0.234 | 0.200 / 0.359 |  |  |
| K (needs 3) | 0.167 / 0.439 | 0.833 / 0.234 | 0.000 / 0.160 | 0.000 / 0.167 |  |
| A (needs 4) | 0.185 / 0.419 | 0.815 / 0.303 | 0.000 / 0.112 | 0.000 / 0.112 | 0.000 / 0.054 |

court answered by court, lift per trick:

| first \ answer | J | Q | K | A |
|---|---|---|---|---|
| J | 0.00 | 0.00 | 0.00 | 0.00 |
| Q | 1.49 | 1.57 | 1.08 | 1.23 |
| K | 1.77 | 1.31 | 1.48 | 1.30 |
| A | 1.74 | 0.93 | 1.09 | 1.22 |

courts per trick, share observed / random: 0: 0.000 / 0.006, 1: 0.000 / 0.268, 2: 0.091 / 0.189, 3: 0.636 / 0.186, 4: 0.000 / 0.073, 5: 0.091 / 0.104, 6: 0.182 / 0.046, 7: 0.000 / 0.049, 8: 0.000 / 0.034

most common trick chains:

| chain | share | lift |
|---|---|---|
| `Q1>Q2` | 0.0909 | 29.82 |
| `K1>A1>J1` | 0.0835 | new |
| `A1>K1>J1` | 0.0835 | 27.40 |
| `A1>A1>J1` | 0.0732 | 24.00 |
| `K1>K1>J1` | 0.0597 | new |
| `A1>K0>J1` | 0.0429 | new |
| `K1>A0>J1` | 0.0429 | new |
| `A1>Q1>J1` | 0.0426 | new |
| `K1>Q1>J1` | 0.0392 | new |
| `A1>A0>J1` | 0.0385 | 6.32 |
| `K1>K0>J1` | 0.0303 | 9.94 |
| `Q1>A0>J1` | 0.0238 | new |
| `Q1>A1>J1` | 0.0238 | new |
| `A1>Q0>K1>Q1>Q2` | 0.0216 | new |
| `Q1>K0>J1` | 0.0216 | 7.10 |

most over-represented chains (>= 0.2% of tricks): `Q1>Q2` 29.8x, `A1>K1>J1` 27.4x, `A1>A1>J1` 24.0x, `K1>K0>J1` 9.9x, `Q1>K0>J1` 7.1x, `A1>A0>J1` 6.3x, `A1>Q0>J1` 1.6x, `K1>Q0>J1` 1.3x

most under-represented: `K1>Q0>J1` 1.35x, `A1>Q0>J1` 1.63x, `A1>A0>J1` 6.32x, `Q1>K0>J1` 7.10x, `K1>K0>J1` 9.94x, `A1>A1>J1` 24.00x, `A1>K1>J1` 27.40x, `Q1>Q2` 29.82x


## bank full pack, all sizes, reach=yes: 798,241 hands pairs

**split** - share where player A holds k of the rank (observed / random):

| rank | A holds 0 | A holds 1 | A holds 2 | A holds 3 | A holds 4 |
|---|---|---|---|---|---|
| A | 0.026 / 0.279 | 0.509 / 0.380 | 0.247 / 0.198 | 0.106 / 0.075 | 0.112 / 0.068 |
| J | 0.000 / 0.281 | 0.866 / 0.379 | 0.055 / 0.198 | 0.079 / 0.075 | 0.000 / 0.068 |
| K | 0.683 / 0.281 | 0.185 / 0.379 | 0.037 / 0.198 | 0.017 / 0.074 | 0.078 / 0.068 |
| Q | 0.753 / 0.280 | 0.134 / 0.379 | 0.020 / 0.198 | 0.016 / 0.074 | 0.077 / 0.068 |

**gaps** - mean blanks right after / before each rank; share of after-runs exactly the penalty:

| rank | side | after mean | lift | = penalty | lift | before mean | lift |
|---|---|---|---|---|---|---|---|
| A | A | 1.02 | 1.20 | 0.001 | 0.02 | 1.57 | 1.84 |
| A | B | 0.59 | 0.64 | 0.000 | 0.00 | 0.69 | 0.75 |
| J | A | 1.18 | 1.38 | 0.825 | 3.20 | 1.00 | 1.18 |
| J | B | 1.64 | 1.79 | 0.359 | 1.39 | 0.85 | 0.93 |
| K | A | 0.86 | 1.01 | 0.001 | 0.02 | 1.05 | 1.23 |
| K | B | 0.66 | 0.71 | 0.000 | 0.00 | 0.72 | 0.78 |
| Q | A | 0.74 | 0.87 | 0.000 | 0.00 | 1.10 | 1.29 |
| Q | B | 0.55 | 0.60 | 0.000 | 0.00 | 0.78 | 0.84 |

**tail lemma shape**: A 1.000 (random 0.120), B 1.000 (random 0.116)

**face to face** A[i] vs B[i], share (lift): court/court 0.206 (0.87), court/blank 0.156 (0.61), blank/court 0.357 (1.39), blank/blank 0.281 (1.13)

court vs court lift (row A[i], column B[i]):

| A \ B | A | J | K | Q |
|---|---|---|---|---|
| A | 2.53 | 1.37 | 2.05 | 1.98 |
| J | 0.89 | 0.40 | 1.39 | 1.51 |
| K | 0.08 | 0.57 | 0.16 | 0.16 |
| Q | 0.06 | 0.35 | 0.14 | 0.16 |

**gap correlation** A's k-th gap vs B's k-th gap: r = -0.357 (random -0.048)

**play** (79,887,299 tricks; random 4,768,931). Blanks paid before an answer, share per court (observed / random):

| court | paid 0 | paid 1 | paid 2 | paid 3 | paid 4 |
|---|---|---|---|---|---|
| J (needs 1) | 0.000 / 0.489 | 1.000 / 0.511 |  |  |  |
| Q (needs 2) | 0.124 / 0.488 | 0.876 / 0.266 | 0.000 / 0.246 |  |  |
| K (needs 3) | 0.117 / 0.488 | 0.865 / 0.266 | 0.017 / 0.133 | 0.000 / 0.113 |  |
| A (needs 4) | 0.117 / 0.487 | 0.865 / 0.266 | 0.017 / 0.133 | 0.001 / 0.064 | 0.000 / 0.050 |

court answered by court, lift per trick:

| first \ answer | J | Q | K | A |
|---|---|---|---|---|
| J | 0.00 | 0.00 | 0.00 | 0.00 |
| Q | 1.29 | 1.28 | 1.19 | 1.19 |
| K | 1.10 | 1.05 | 1.08 | 1.07 |
| A | 1.02 | 0.97 | 1.01 | 1.01 |

courts per trick, share observed / random: 0: 0.000 / 0.006, 1: 0.298 / 0.231, 2: 0.183 / 0.181, 3: 0.077 / 0.152, 4: 0.157 / 0.113, 5: 0.050 / 0.092, 6: 0.042 / 0.066, 7: 0.131 / 0.051, 8: 0.023 / 0.037

most common trick chains:

| chain | share | lift |
|---|---|---|
| `J1` | 0.2967 | 2.56 |
| `A1>J1` | 0.0625 | 7.99 |
| `K1>J1` | 0.0625 | 8.05 |
| `Q1>J1` | 0.0582 | 7.61 |
| `Q1>A1>J1` | 0.0089 | 16.51 |
| `A1>Q1>J1` | 0.0089 | 15.74 |
| `K1>A1>J1` | 0.0088 | 15.43 |
| `Q1>K1>J1` | 0.0088 | 16.67 |
| `K1>Q1>J1` | 0.0088 | 15.23 |
| `A1>K1>J1` | 0.0088 | 14.91 |
| `Q1>Q1>J1` | 0.0066 | 16.70 |
| `K1>K1>J1` | 0.0066 | 15.25 |
| `A1>A1>J1` | 0.0066 | 14.56 |
| `K1>A1>Q1>J1` | 0.0046 | 103.15 |
| `A1>K1>Q1>J1` | 0.0046 | 97.08 |

most over-represented chains (>= 0.2% of tricks): `Q1>Q1>K1>J1` 135.7x, `K1>Q1>Q1>J1` 135.2x, `Q1>Q1>Q1>J1` 131.8x, `Q1>Q1>A1>J1` 125.0x, `Q1>K1>A1>J1` 122.8x, `K1>Q1>A1>J1` 119.0x, `A1>Q1>Q1>J1` 112.1x, `Q1>A1>Q1>J1` 111.1x, `A1>Q1>A1>J1` 108.3x, `Q1>A1>K1>J1` 107.8x

most under-represented: `J1` 2.56x, `Q1>J1` 7.61x, `A1>J1` 7.99x, `K1>J1` 8.05x, `A1>A1>J1` 14.56x, `A1>K1>J1` 14.91x, `K1>Q1>J1` 15.23x, `K1>K1>J1` 15.25x, `K1>A1>J1` 15.43x, `A1>Q1>J1` 15.74x


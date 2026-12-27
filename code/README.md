# Programs

Run the GPU programs and the scripts in `gpu_bmn/` from this folder (`code/`); they use paths such as `gpu_bmn/plan/...`.
The scripts in `linux/` use paths from the repository root (`./code/...`, `./results/...`): run them from there. Rebuild the master list first with
`bash results/rebuild_master.sh`.

| Path | Purpose |
|---|---|
| `verify_deals.py` | independent check of the standard-pack deals |
| `gpu_bmn/bmn_bits.cu` | complete and family searches on the GPU (`bmn_crunch`) |
| `gpu_bmn/playbmn_gpu.cu` | random deals on the GPU |
| `gpu_bmn/minhand_enum2.cu`, `minhand_enum5.cu` | minimal-hand searches for cycles |
| `gpu_bmn/solve_blocks.cpp`, `solve_blocks_t.cpp` | block solver, and its copy with a per-job trace |
| `gpu_bmn/rewind_full.py`, `process_skeleton.py` | backward play from cycles to equal deals |
| `gpu_bmn/plan/` | the scripts that ran each search, and the merge into the master list |
| `linux/` | CPU programs: lemma checks, reduced packs, reachability, SAT encoder |
| `linux/census_lazy/` | the cycle census of paper 2 (learned cuts: `CUTS_STATUS.md`) |
| `linux/growth/` | pattern search, filling, grammar and the tables of paper 2 (`paper2_tables.py`) |
| `linux/skeletons/` | skeleton census and certificates (paper 2) |
| `linux/segments/` | laps, segments, periodic blocks and anchors (paper 3) |
| `windows/counting/` | counts of the infinite deals per pack and size (`results/infinite_counts.tsv`) |

## Building

Windows, with Visual Studio 2022 Build Tools and NVIDIA CUDA 13.x: run the `build_*.bat` files in `gpu_bmn/`. Linux needs the
equivalent `nvcc` and `g++ -O3 -fopenmp` commands; the Windows builds are the ones used for most results.

Many scripts in `gpu_bmn/plan/` are records of one-off runs: they name intermediate files that are not in this repository.

# Futoshiki Blitz Solver

[![make.fun bounty](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/duyplus2022/futoshiki-blitz-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/duyplus2022/futoshiki-blitz-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

A fast Futoshiki solver in pure Python (standard library only), built for the
make.fun "Futoshiki Blitz: Fastest Inequality Grid Solver" bounty.

## How it works

- Each cell keeps its candidate values as a bitmask.
- Inequality chains bound every cell before the search starts: a cell below a
  chain of k smaller cells cannot hold a value under k + 1, and symmetrically
  from above.
- Queue-driven propagation: a settled cell removes its value from its row and
  column; every inequality trims the smaller cell below the larger cell's
  largest candidate and the larger cell above the smaller cell's smallest.
- Unit scans add hidden singles and naked pairs in every row and column.
- The search branches on the cell with the fewest candidates left (ties go to
  the most constrained cell), copying the masks at each guess.

## Input and output

The program reads the batch from the single `.in` file in the input directory
(`MAKEFUN_INPUT_DIR`, default `/input`) and writes the solved grids, in input
order, to the matching `.out` file in the output directory
(`MAKEFUN_OUTPUT_DIR`, default `/output`).

Input format: first line `T`, then per puzzle a line `N K`, N lines of givens
(0 = empty), then K lines `r1 c1 r2 c2` meaning the cell at (r1, c1) is
smaller than the cell at (r2, c2). Output: for each puzzle, N lines of N
space-separated numbers.

## Run

```
python3 -P -s main.py
```

## Local check

On the public examples the solver matches the reference output exactly, and on
self-generated minimal 8x8 batches (20 puzzles, few givens, many
inequalities) it finishes in about 0.3 seconds per batch, well inside the
1.9-second per-test cap. The search is deterministic: two runs on the same
input write identical bytes.

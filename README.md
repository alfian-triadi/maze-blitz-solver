# 64-Maze Blitz — Fastest Python Solver

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/alfian-triadi/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/rank.svg)](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/alfian-triadi/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/reward.svg)](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Entry for the [make.fun](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
bounty "64-Maze Blitz: Fastest Python Solver Wins". For each maze in a
batch it prints the fewest 4-directional steps from `S` to `E`, or `-1`
when `E` is unreachable. Pure Python 3.13 standard library, no network.

## How it runs

The grader runs `main.py` once per test: it reads the batch from the
single file in `/input` (`<id>.in`) and writes the answers, one per
line, to `/output/<id>.out`. If `/input` is absent or empty it falls
back to reading stdin and writing stdout (the listing's sample check).

Input: first line `T`, then per maze a line `R C` followed by `R` rows
of `C` characters (`.` open, `#` wall, `S` start, `E` exit).

## Algorithm

- **Bitset bidirectional BFS (default).** Each maze becomes a Python
  big integer with one bit per cell (stride `C+1`, so each row's
  newline is a padding wall bit; translating the raw input segment
  yields the open-cell bitstring directly). Expanding a whole BFS
  layer is a few big-int shifts/ORs/ANDs in C. Searching from both
  ends also settles walled-in pockets in a few layers, and the first
  contact between the two searches is at the exact distance.
- **Flat-array cell BFS (narrow frontiers).** Bitset layers cost the
  same however narrow the frontier is, so after 12 probe rounds a maze
  whose frontiers are still tiny while many open cells remain
  (serpentine/spiral corridors, perfect mazes) is restarted with a
  cell BFS on a padded `bytearray`: unidirectional with a single-cell
  corridor walk when both frontiers are tiny, otherwise bidirectional
  expanding the smaller frontier.

## Files

- `main.py` — the solver (entrypoint)
- `LICENSE` — MIT

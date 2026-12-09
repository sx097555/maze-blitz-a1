[![make.fun](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/sx097555/maze-blitz-a1/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/sx097555/maze-blitz-a1/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

# 64-Maze Blitz: Fastest Python Solver

Entry for [64-Maze Blitz: Fastest Python Solver Wins](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) — exact shortest paths for batches of up to 64 grid mazes, fastest total CPU time wins.

`main.py` reads a batch of mazes and prints the fewest 4-directional steps
from `S` to `E` per maze, or `-1` when unreachable.

## How it runs

Per the competition rules, the grader mounts one test file at
`/input/<id>.in` and reads `/output/<id>.out`. `main.py` follows that file
protocol when `/input` holds a `.in` file; otherwise (the public sample
check) it reads stdin and prints the answers to stdout.

```sh
python3 main.py < sample.txt
# 8
# -1
```

## Algorithm

**Bidirectional BFS with stored distances**, over a flat grid padded with
walls:

- The grid is one flat `bytearray` with a wall border, so neighbours are
  plain index arithmetic (`u-1`, `u+1`, `u-W`, `u+W`) — no bounds checks,
  no `(row, col)` tuples.
- Two frontiers grow from `S` and `E`; each layer expands the smaller one.
- Each cell stores which side reached it first (`mark` bytearray:
  0 unvisited, 1 from `S`, 2 from `E`, 3 wall) and its distance from that
  side (an `array('i')`). A meeting is scored with the other side's **true
  stored distance**, never with a stale layer counter — the naive
  `ds + de` sum overcounts when the two sides' layer counts drift apart
  (e.g. one side racing down a corridor while the other crosses open
  ground).
- Walls are pre-marked in `mark`, so the inner loop is one bytearray read
  and (usually) one write per neighbour; `S`/`E` are located during the
  row copy, with no extra full-grid scan.

## Performance

Local timings (Python 3.12, this machine; the grader is ~4x slower, cap is
0.75 s per test including interpreter start):

| Test | Cells | This solver | Plain BFS | Bitset BFS |
| --- | --- | --- | --- | --- |
| Practice test (kit, 40 mazes) | 212,393 | **0.017 s** | 0.027 s | 0.083 s |
| Stress: 64 x 120x120 mixed | 919,688 | **0.137 s** | 0.162 s | 0.637 s |
| 16 x 120x120 dense random walls | 230,400 | **0.003 s** | 0.007 s | — |
| 16 x 120x120, `E` boxed in | 230,400 | **0.001 s** | 0.060 s | — |
| 16 x 120x120 open grids | 230,400 | 0.077 s | 0.060 s | — |
| 16 x 120x120 serpentine | 230,400 | 0.064 s | 0.048 s | — |
| 16 x 120x120 perfect mazes | 230,400 | 0.033 s | 0.025 s | — |

End to end (interpreter start included): the 212k-cell practice test runs
in **0.05 s**; the 920k-cell stress batch in **0.18 s** — both far inside
the 0.75 s cap, even though the stress batch is 3.7x the 250,000-cell
per-test cap. Full benchmark notes: [BENCHMARK.md](BENCHMARK.md).

Correctness: sample `8 / -1`; all three kit examples byte-identical to the
reference outputs; 7,000+ fuzzed random mazes (including open-room +
long-corridor topologies) agree with an independent reference BFS.

## Files

- `main.py` — the solver (entry point, root)
- `sample.txt` — the public sample from the bounty description
- `BENCHMARK.md` — candidate comparison and test notes
- `LICENSE` — MIT

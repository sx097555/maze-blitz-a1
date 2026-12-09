# Benchmark notes — 64-Maze Blitz

Machine: this VM, Python 3.12.3. The make.fun grader runs ~4x slower than a
fast laptop and counts interpreter start inside the 0.75 s cap, so every
number below has a large margin on top of it. Times are the minimum of 5–7
runs of the solve loop only (parsing + search, no interpreter start),
unless marked end-to-end.

## Candidates

- **(a) Plain BFS** — layer-by-layer over a flat grid padded with walls,
  walls pre-marked in the `seen` array, unrolled neighbour checks.
- **(b) Bidirectional BFS, `ds + de` meeting score** — same grid, two
  frontiers, expand the smaller; a meeting returns the sum of the two
  sides' current layer counters.
- **(b3/b4) Bidirectional BFS with stored distances** — as (b), but each
  cell also stores its distance from the side that first reached it
  (`array('i')`), and a meeting returns `ds + dist[v]` with the other
  side's true distance. b4 additionally checks "unvisited" before "other
  side" in the inner loop. **Winner: b4.**
- **(c) Bitset BFS** — one Python int per row, frontier expansion with
  shifts (`(f<<1)|(f>>1)|up|dn) & open & ~visited`). Correct after fixing
  the active-row set (a frontier also spreads to neighbouring rows), but
  the per-layer set/sorted bookkeeping makes it the slowest.

## Why (b) was rejected despite being fastest on paper

(b) overcounts when the two sides' layer counts drift apart: a node the
`E` side marked at layer `k` can be met by the `S` side after `E` has
already advanced to layer `de > k`, and `ds + de` then exceeds the true
shortest path. A targeted fuzz (open room + long corridor, `S`/`E` on
opposite ends, 2,000 mazes) did not trigger it, and 3,000 random small
mazes passed too — but the hidden suite contains rooms, caves and
corridors where the drift is plausible, and one wrong answer fails the
whole test. (b3/b4) costs ~9% vs (b) on the practice test and is provably
correct, so it wins.

A second bug found while testing: an early (b2) variant used a parity
check (`not m & 1`) on the `E` side, which silently skips `mark == 1` and
never detects meetings from that side (returned 4 instead of 3 on a
fuzz maze). Dropped.

## Numbers (solve loop only, seconds, min of runs)

| Test | Cells | (a) plain | (b) bidir | (b3) dist | (b4) winner | (c) bitset |
| --- | --- | --- | --- | --- | --- | --- |
| Practice test (kit) | 212,393 | 0.0270 | 0.0159 | 0.0174 | **0.0171** | 0.083 |
| Stress 64x120x120 | 919,688 | 0.1623 | 0.1264 | 0.1408 | **0.1371** | 0.637 |
| 16x open 120x120 | 230,400 | 0.0601 | 0.0695 | 0.0783 | 0.0766 | — |
| 16x rand walls 25% | 230,400 | 0.0361 | 0.0310 | 0.0350 | 0.0345 | — |
| 16x rand walls 40% | 230,400 | 0.0066 | 0.0030 | 0.0030 | — | — |
| 16x serpentine | 230,400 | 0.0477 | 0.0582 | 0.0637 | 0.0644 | — |
| 16x perfect maze | 230,400 | 0.0246 | 0.0300 | 0.0329 | 0.0328 | — |
| 16x E boxed in | 230,400 | 0.0600 | 0.0010 | 0.0007 | — | — |

End to end (incl. interpreter start, `time python3 main.py`): practice
test 0.05 s; stress batch (919,688 cells, 3.7x the 250k cap) 0.18 s.

## Correctness checks

- Public sample via stdin: `8`, `-1`.
- All three kit examples via the file protocol (`/input/<id>.in` →
  `/output/<id>.out`): byte-identical to `examples/reference/`.
- Edge cases: T=1, 2x2, S adjacent to E (=1), fully unreachable (=-1),
  2x120 and 120x2 corridors (=119), S boxed in, E boxed in, diagonal-only
  (must be 2, not 1), T=64 tiny mazes.
- Fuzz: 5,000 random small mazes + 2,000 room+corridor mazes + 3,000
  random mazes for the final code — all agree with an independent
  reference BFS (deque over `(row, col)` pairs).

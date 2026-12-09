"""64-Maze Blitz: fastest exact shortest-path solver for batches of grid mazes.

Protocol (per RULES.txt): read the batch from /input/<id>.in and write one
answer line per maze to /output/<id>.out. When no /input file exists (the
public sample check), read stdin and print the answers to stdout instead.

Algorithm: bidirectional breadth-first search over a flat grid padded with
walls, expanding the smaller frontier first. Each cell stores which side
reached it first (mark bytearray) and its distance from that side (int
array), so a meeting is scored with the other side's true distance --
never with a stale layer counter. Walls are pre-marked, so the inner loop
is one bytearray read and (usually) one write per neighbour.
"""

import os
import sys
from array import array

_WALL = bytes(3 if i == 35 else 0 for i in range(256))  # '#' -> 3, else 0


def _solve_one(rows, r_count, c_count):
    """Fewest 4-directional steps from 'S' to 'E' in one maze, or -1."""
    w = c_count + 2
    grid = bytearray(b"#" * ((r_count + 2) * w))
    s = -1
    e = -1
    for r, line in enumerate(rows):
        base = (r + 1) * w + 1
        grid[base:base + c_count] = line
        # Locate S/E while copying (one pass, no extra full-grid scan).
        j = line.find(b"S")
        if j >= 0:
            s = base + j
        j = line.find(b"E")
        if j >= 0:
            e = base + j
    mark = bytearray(grid.translate(_WALL))
    dist = array("i", [-1]) * len(grid)
    mark[s] = 1
    mark[e] = 2
    dist[s] = 0
    dist[e] = 0
    fs = [s]
    fe = [e]
    ds = 0
    de = 0
    while fs and fe:
        if len(fs) <= len(fe):
            ds += 1
            nxt = []
            ap = nxt.append
            for u in fs:
                v = u - 1
                m = mark[v]
                if m == 0:
                    mark[v] = 1
                    dist[v] = ds
                    ap(v)
                elif m == 2:
                    return ds + dist[v]
                v = u + 1
                m = mark[v]
                if m == 0:
                    mark[v] = 1
                    dist[v] = ds
                    ap(v)
                elif m == 2:
                    return ds + dist[v]
                v = u - w
                m = mark[v]
                if m == 0:
                    mark[v] = 1
                    dist[v] = ds
                    ap(v)
                elif m == 2:
                    return ds + dist[v]
                v = u + w
                m = mark[v]
                if m == 0:
                    mark[v] = 1
                    dist[v] = ds
                    ap(v)
                elif m == 2:
                    return ds + dist[v]
            fs = nxt
        else:
            de += 1
            nxt = []
            ap = nxt.append
            for u in fe:
                v = u - 1
                m = mark[v]
                if m == 0:
                    mark[v] = 2
                    dist[v] = de
                    ap(v)
                elif m == 1:
                    return de + dist[v]
                v = u + 1
                m = mark[v]
                if m == 0:
                    mark[v] = 2
                    dist[v] = de
                    ap(v)
                elif m == 1:
                    return de + dist[v]
                v = u - w
                m = mark[v]
                if m == 0:
                    mark[v] = 2
                    dist[v] = de
                    ap(v)
                elif m == 1:
                    return de + dist[v]
                v = u + w
                m = mark[v]
                if m == 0:
                    mark[v] = 2
                    dist[v] = de
                    ap(v)
                elif m == 1:
                    return de + dist[v]
            fe = nxt
    return -1


def solve_all(data):
    """Parse one batch (bytes) and return the list of answers."""
    lines = data.split(b"\n")
    total = int(lines[0])
    idx = 1
    out = []
    for _ in range(total):
        r_count, c_count = map(int, lines[idx].split())
        idx += 1
        rows = lines[idx:idx + r_count]
        idx += r_count
        out.append(str(_solve_one(rows, r_count, c_count)))
    return out


def main():
    in_dir = "/input"
    in_file = None
    if os.path.isdir(in_dir):
        for name in os.listdir(in_dir):
            if name.endswith(".in"):
                in_file = name
                break
    if in_file is not None:
        with open(os.path.join(in_dir, in_file), "rb") as fh:
            data = fh.read()
        answers = solve_all(data)
        os.makedirs("/output", exist_ok=True)
        out_path = os.path.join("/output", in_file[:-3] + ".out")
        with open(out_path, "w") as fh:
            fh.write("\n".join(answers))
            fh.write("\n")
    else:
        data = sys.stdin.buffer.read()
        answers = solve_all(data)
        sys.stdout.write("\n".join(answers))
        sys.stdout.write("\n")


if __name__ == "__main__":
    main()

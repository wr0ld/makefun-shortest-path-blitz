#!/usr/bin/env python3
"""Shortest Path Blitz solver.

Reads the single test file from /input/<id>.in and writes answers to
/output/<id>.out.  For local testing, if /input has no test file, an
input path (and optional output path) may be given on the command line.

Algorithm: parse all integers at once, group queries by source, and run
one heap-based Dijkstra per distinct source, stopping as soon as every
distinct target of that source has been settled.  All arithmetic uses
Python integers, so distances stay exact for weights up to 10**12.
"""

import os
import sys
from heapq import heappop, heappush


def locate():
    """Return (input_path, output_path); /input always takes priority."""
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    for name in names:
        if name.endswith(".in"):
            return "/input/" + name, "/output/" + name[:-3] + ".out"
    if len(sys.argv) > 1:
        out = sys.argv[2] if len(sys.argv) > 2 else None
        return sys.argv[1], out
    return None, None


def solve(data):
    it = iter(map(int, data.split()))
    n = next(it)
    m = next(it)
    q = next(it)

    adj = [[] for _ in range(n)]
    for _ in range(m):
        u = next(it)
        v = next(it)
        w = next(it)
        adj[u].append((v, w))

    ans = [-1] * q
    # Group queries by source: source -> {target: [answer indices]}.
    groups = {}
    for idx in range(q):
        s = next(it)
        t = next(it)
        if s == t:
            ans[idx] = 0
        elif m:
            targets = groups.get(s)
            if targets is None:
                groups[s] = {t: [idx]}
            else:
                slot = targets.get(t)
                if slot is None:
                    targets[t] = [idx]
                else:
                    slot.append(idx)

    inf = float("inf")
    for s, targets in groups.items():
        dist = [inf] * n
        dist[s] = 0
        heap = [(0, s)]
        remaining = len(targets)
        while heap and remaining:
            d, u = heappop(heap)
            if d != dist[u]:
                continue
            slot = targets.pop(u, None)
            if slot is not None:
                for idx in slot:
                    ans[idx] = d
                remaining -= 1
                if not remaining:
                    break
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    heappush(heap, (nd, v))

    return "\n".join(map(str, ans)) + "\n"


def main():
    in_path, out_path = locate()
    if in_path is None:
        return
    with open(in_path, "rb") as fh:
        data = fh.read()
    text = solve(data)
    if out_path is None:
        sys.stdout.write(text)
    else:
        with open(out_path, "w") as fh:
            fh.write(text)


if __name__ == "__main__":
    main()

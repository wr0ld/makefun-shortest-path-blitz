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
from itertools import islice

INF = 1 << 62  # larger than any possible path: (25000 - 1) * 10**12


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

    # Adjacency as a list of edge lists; None marks "no out-edges" so we
    # never allocate thousands of empty lists.  Self-loops can never
    # improve a distance (weights are non-negative), so drop them here.
    adj = [None] * n
    eit = islice(it, 3 * m)
    for u, v, w in zip(eit, eit, eit):
        if u != v:
            edges = adj[u]
            if edges is None:
                adj[u] = [(v, w)]
            else:
                edges.append((v, w))

    # Group queries by source: source -> {target: [answer indices]}.
    # s == t answers 0 immediately; with no edges everything else is -1.
    qit = islice(it, 2 * q)
    if not m:
        ans = [0 if s == t else -1 for s, t in zip(qit, qit)]
        return "\n".join(map(str, ans)) + "\n"

    ans = [-1] * q
    groups = {}
    groups_get = groups.get
    for idx, (s, t) in enumerate(zip(qit, qit)):
        if s == t:
            ans[idx] = 0
        else:
            targets = groups_get(s)
            if targets is None:
                groups[s] = {t: [idx]}
            else:
                slot = targets.get(t)
                if slot is None:
                    targets[t] = [idx]
                else:
                    slot.append(idx)

    if groups:
        # One shared distance array for all sources.  After each search
        # only the settled nodes and the nodes still sitting in the heap
        # can hold a finite distance, so resetting those two collections
        # restores the array in time proportional to the work done --
        # crucial when there are many sources with tiny reach, where
        # allocating a fresh length-N array per source would dominate.
        dist = [INF] * n
        # stamp[v] == mark  <=>  v is a still-unanswered target of the
        # current source.  A list lookup beats a dict probe per settle.
        stamp = [0] * n
        mark = 0
        pop = heappop
        push = heappush
        inf = INF
        for s, targets in groups.items():
            mark += 1
            for t in targets:
                stamp[t] = mark
            dist[s] = 0
            heap = [(0, s)]
            remaining = len(targets)
            settled = []
            settled_append = settled.append
            while heap:
                d, u = pop(heap)
                if d != dist[u]:
                    continue
                settled_append(u)
                if stamp[u] == mark:
                    stamp[u] = 0
                    for idx in targets[u]:
                        ans[idx] = d
                    remaining -= 1
                    if not remaining:
                        break
                edges = adj[u]
                if edges:
                    for v, w in edges:
                        nd = d + w
                        if nd < dist[v]:
                            dist[v] = nd
                            push(heap, (nd, v))
            for node in settled:
                dist[node] = inf
            for _, node in heap:
                dist[node] = inf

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
        with open(out_path, "wb") as fh:
            fh.write(text.encode())


if __name__ == "__main__":
    main()

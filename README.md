# Shortest Path Blitz

Entry for the make.fun Shortest Path Blitz competition. Pure Python 3,
standard library only.

## How it works

`main.py` reads the single test file from `/input/<id>.in` and writes one
answer per query to `/output/<id>.out` (`-1` when the target is
unreachable, `0` when source equals target).

- **Parsing** — the whole file is read as bytes and converted with
  `map(int, data.split())`, which is the fastest simple way to ingest the
  space-separated integer format.
- **Grouping** — queries are grouped by source node, with duplicate
  targets merged, so each distinct source needs only one search.
- **Search** — one binary-heap Dijkstra per distinct source. A source's
  search stops as soon as every distinct target it was asked about has
  been settled (popped from the heap with its final distance), so easy
  queries never pay for exploring the whole graph.
- **Exactness** — distances are Python integers end to end; weights up to
  10^12 and paths up to ~10^16 stay exact (no floats anywhere in the
  result path).
- **Fast paths** — `s == t` queries answer `0` immediately, and with no
  edges (`M = 0`) every other query answers `-1` without any searching.

## Complexity

Parsing is O(input size). Each source costs O((V_s + E_s) log V_s) where
V_s / E_s are the nodes and edges actually settled before its last target
is found; the competition's reach bound keeps the sum over sources small.
Memory is O(N + M + Q).

## Local use

```sh
python3 main.py path/to/test.in path/to/test.out
```

The `/input` location always takes priority when present; the command
line paths are only a fallback for local testing.

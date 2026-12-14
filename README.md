[![competition](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/vickyair1/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/vickyair1/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

# Minimum Vertex Cover: Fast Exact Graph Kernel

Exact minimum vertex cover sizes for batches of up to 64 undirected graphs
(N ≤ 40), for [make.fun's bounty](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
`u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd`. Least CPU wins;
every answer is exact.

## Approach

`main.py` (Python standard library only, no network) reads the batch from
`/input/<id>.in` (stdin also accepted) and writes one exact minimum vertex
cover size per graph to `/output/<id>.out`.

- Lean startup and parse: a single import on the hot path, C-speed integer
  parsing, bitmask adjacency as Python ints, `int.bit_count()`.
- Kernelization: iterative isolated/leaf stripping (a leaf forces its
  neighbour into the cover), connected-component split, and a no-remap fast
  path for a single full component.
- Dense/mid-density graphs: minimum vertex cover = N − maximum clique of the
  complement, solved with a Tomita-style greedy-colouring bound over bitmask
  colour classes plus a multi-seed greedy lower bound.
- Sparse graphs: direct vertex-cover branch-and-bound (include a vertex, or
  include all its neighbours) with leaf reductions at each node, a
  maximal-matching lower bound, and a greedy upper bound.

## Files

- `main.py` — the entry program.

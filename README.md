# Minimum Spanning Tree Blitz — fast exact solver

[![make.fun](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/kampungamanah/mst-b22/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/kampungamanah/mst-b22/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

Entry for the make.fun bounty
[Minimum Spanning Tree Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa).
`main.py` reads the one graph in `/input/<id>.in` and writes the exact total
weight of its minimum spanning tree to `/output/<id>.out`, or `-1` when the
graph is disconnected. Weights run up to 2^62 − 1 and the answer can pass
2^63, so all arithmetic stays in exact Python integers.

## How it works

The solver is Kruskal's algorithm, tuned for Python's constant factors:

- **One-pass parsing.** The whole file is tokenized with `bytes.split()` and
  converted with a single C-level `map(int, ...)`, then sliced into parallel
  endpoint/weight lists. No per-line Python work.
- **Index sort.** Edges are ordered by sorting edge *indices* against the
  weight list (`sorted(range(m), key=ws.__getitem__)`), so the sort compares
  plain integers in C and never builds per-edge tuple objects.
- **Inlined union-find.** Path halving plus union by size, written directly
  in the scan loop — no function-call overhead per edge.
- **One-comparison fast reject.** If both endpoints already share a direct
  parent they are in the same component, so the edge is skipped without any
  find walk. On reject-heavy inputs (chains, stars, disconnected graphs)
  this removes most of the union-find work.
- **Heap path for dense graphs.** When `m > 10n`, the solver heapifies
  `(weight, index)` pairs once and pops edges in weight order, stopping as
  soon as the tree is complete. A dense graph needs only a small prefix of
  its edges examined, so this avoids sorting all of them.
- **Early exits.** One vertex answers 0; fewer than `n − 1` edges answers
  −1 without sorting; the scan stops the moment `n − 1` edges are taken.

Correctness was fuzz-tested against two independent references (Prim's
algorithm with a heap, and a naive Kruskal): 677 randomized graphs —
disconnected graphs, duplicate and equal weights, self-loops, zero weights,
weights near 2^62, dense complete graphs, and sparse graphs at the
50,000-vertex limit — with zero mismatches. All six public examples and
the practice case reproduce the reference outputs exactly.

## Benchmarks

CPU time of `solve()` alone (interpreter start excluded), best of 9
interleaved runs on the development machine (Python 3.12). The synthetic
cases mirror the shapes the brief describes: dense, repeated weights,
chain, star, disconnected, loops with repeated edges, zeros mixed with
near-2^62 weights, and a maximum-size sparse graph.

| Case | Vertices | Edges | CPU ms |
| --- | ---: | ---: | ---: |
| practice (kit) | 17,600 | 50,600 | 75 |
| dense complete | 390 | 77,865 | 63 |
| repeated weights 1–3 | 27,720 | 87,120 | 77 |
| long chain | 49,800 | 59,000 | 107 |
| star | 39,600 | 58,079 | 100 |
| disconnected (one vertex) | 21,120 | 60,720 | 99 |
| loops + repeated edges | 17,160 | 55,306 | 72 |
| zeros + giants | 21,120 | 60,720 | 80 |
| disconnected (max vertices) | 49,800 | 59,000 | 107 |
| sparse maximum | 50,000 | 100,000 | 189 |

Design choices were settled by measurement, not taste: the index sort
beat packed-integer and tuple sorts, the fast reject beat a plain
union-find scan on every reject-heavy shape, and the heap path beat the
full sort by about 1.5× on the dense case while losing on sparse ones —
hence the density switch.

## License

MIT — see [LICENSE](LICENSE).

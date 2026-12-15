"""Minimum Spanning Tree Blitz solver.

Reads the single graph in /input/<id>.in and writes the exact MST total
(or -1 when disconnected) to /output/<id>.out.

Algorithm: Kruskal's algorithm. All numbers are parsed in one C-level
pass (bytes.split + map(int, ...)). Edges are ordered by sorting edge
indices against the weight list, so the sort compares plain 62-bit
integers and no per-edge objects are built. The union-find loop is
inlined with path halving and union by size, plus a one-comparison
fast reject: if both endpoints already share a direct parent they are
in the same component and the edge is skipped without any find walk.

Dense graphs (many more edges than vertices) take a heap path instead:
heapify the (weight, index) pairs once and pop edges in order, so the
solver stops after examining only the small prefix of edges Kruskal
actually needs instead of sorting every edge.
"""

import os
import sys


def solve(data):
    nums = list(map(int, data.split()))
    n = nums[0]
    if n == 1:
        return 0
    m = nums[1]
    if m < n - 1:
        return -1

    us = nums[2::3]
    vs = nums[3::3]
    ws = nums[4::3]

    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1

    if m > 10 * n:
        # Dense: heapify (weight, index) pairs and pop in weight order.
        from heapq import heapify, heappop

        heap = list(zip(ws, range(m)))
        heapify(heap)
        while heap:
            w, i = heappop(heap)
            u = us[i]
            v = vs[i]
            if parent[u] == parent[v]:
                continue
            ru = u
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            rv = v
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            if ru != rv:
                if size[ru] < size[rv]:
                    ru, rv = rv, ru
                parent[rv] = ru
                size[ru] += size[rv]
                total += w
                taken += 1
                if taken == need:
                    return total
        return -1

    order = sorted(range(m), key=ws.__getitem__)
    for i in order:
        u = us[i]
        v = vs[i]
        if parent[u] == parent[v]:
            continue
        ru = u
        while parent[ru] != ru:
            parent[ru] = parent[parent[ru]]
            ru = parent[ru]
        rv = v
        while parent[rv] != rv:
            parent[rv] = parent[parent[rv]]
            rv = parent[rv]
        if ru != rv:
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]
            total += ws[i]
            taken += 1
            if taken == need:
                return total
    return -1


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    if names:
        ins = [x for x in names if x.endswith(".in")]
        name = ins[0] if ins else names[0]
        with open("/input/" + name, "rb") as f:
            data = f.read()
        answer = solve(data)
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + out_name, "wb") as f:
            f.write(str(answer).encode())
            f.write(b"\n")
    else:
        # Local fallback (not used in grading): argv[1] in, argv[2] out.
        with open(sys.argv[1], "rb") as f:
            data = f.read()
        answer = solve(data)
        with open(sys.argv[2], "wb") as f:
            f.write(str(answer).encode())
            f.write(b"\n")


if __name__ == "__main__":
    main()

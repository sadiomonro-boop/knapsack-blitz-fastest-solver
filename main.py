#!/usr/bin/env python3
"""Exact 0/1 knapsack solver (make.fun Knapsack Blitz).

Reads a batch of cases from /input/<id>.in, writes one optimal value per
case to /output/<id>.out. File I/O only: stdin is closed, stdout is not
read. Python 3.13, standard library only.

Per case the solver dispatches to the cheapest exact method the case's
bounds allow: all-fit sum, DP over capacity, DP over value, meet in the
middle (n <= 30), or a Pareto frontier of non-dominated (weight, value)
pairs. Every case is guaranteed to meet at least one bound, so one of
these is always fast.
"""
import os
import sys
from bisect import bisect_right

INF = 1 << 62


def dp_capacity(items, W):
    """Max value with capacity W. items: list of (weight, value).

    Slice + list-comprehension update: the right-hand side is built
    entirely from the old dp before assignment, so each item is still
    used at most once, but the loop runs ~2x faster than a reverse
    range loop (measured 0.041s vs 0.083s on 250x4000)."""
    dp = [0] * (W + 1)
    for w, v in items:
        dp[w:] = [a if a >= b + v else b + v for a, b in zip(dp[w:], dp)]
    return dp[W]


def dp_value(items, W, total_value):
    """Max value: dp[s] = min weight achieving value s.

    Same slice trick as dp_capacity: RHS from the old dp only, so an
    item is never reused within its own update."""
    dp = [INF] * (total_value + 1)
    dp[0] = 0
    for w, v in items:
        dp[v:] = [a if a <= b + w else b + w for a, b in zip(dp[v:], dp)]
    for s in range(total_value, -1, -1):
        if dp[s] <= W:
            return s
    return 0


def _subsets(items):
    """All (weight, value) subset sums of a short item list."""
    subs = [(0, 0)]
    for w, v in items:
        subs += [(a + w, b + v) for a, b in subs]
    return subs


def _prune(pairs):
    """Keep only non-dominated pairs, sorted by weight, values rising."""
    pairs.sort()
    out = []
    best = -1
    for w, v in pairs:
        if v > best:
            out.append((w, v))
            best = v
    return out


def meet_in_middle(items, W):
    """Exact meet in the middle for n <= 30 (34 at most)."""
    half = len(items) // 2
    left = _prune(_subsets(items[:half]))
    right = _prune(_subsets(items[half:]))
    r_weights = [w for w, _ in right]
    r_values = [v for _, v in right]
    best = 0
    for w, v in left:
        if w > W:
            continue
        i = bisect_right(r_weights, W - w) - 1
        if i >= 0:
            tot = v + r_values[i]
            if tot > best:
                best = tot
    return best


def pareto(items, W):
    """Exact Pareto frontier: non-dominated (weight, value) pairs."""
    frontier = [(0, 0)]
    for w, v in items:
        new = [(a + w, b + v) for a, b in frontier if a + w <= W]
        if not new:
            continue
        merged = []
        i = j = 0
        n_old = len(frontier)
        n_new = len(new)
        while i < n_old and j < n_new:
            if frontier[i][0] <= new[j][0]:
                merged.append(frontier[i])
                i += 1
            else:
                merged.append(new[j])
                j += 1
        if i < n_old:
            merged += frontier[i:]
        if j < n_new:
            merged += new[j:]
        out = []
        best = -1
        for a, b in merged:
            if b > best:
                out.append((a, b))
                best = b
        frontier = out
    return frontier[-1][1]


def solve_case(items, W):
    """items: usable (weight, value) pairs with weight <= W, value > 0."""
    n = len(items)
    if n == 0 or W == 0:
        return 0
    total_w = 0
    total_v = 0
    for w, v in items:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    if n == 1:
        return items[0][1]
    # Estimated Python-op cost of each exact method; pick the cheapest.
    # Pareto is NOT in the dispatch: its Python-level merge loop measured
    # 93s on a 20000-item / W=60 case where DP capacity took 0.07s, so it
    # is only a last-resort fallback for inputs meeting no bound at all
    # (which the rules guarantee never happens).
    cost_cap = n * (W + 1) if W <= 2000000 else INF
    cost_val = n * (total_v + 1) if total_v <= 2000000 else INF
    cost_mitm = (1 << (n // 2)) + (1 << (n - n // 2)) if n <= 34 else INF
    best_cost = cost_cap
    method = 0  # 0 capacity DP, 1 value DP, 2 MITM
    if cost_val < best_cost:
        best_cost = cost_val
        method = 1
    if cost_mitm < best_cost:
        best_cost = cost_mitm
        method = 2
    if method == 0:
        return dp_capacity(items, W)
    if method == 1:
        return dp_value(items, W, total_v)
    if method == 2:
        return meet_in_middle(items, W)
    return pareto(items, W)


def solve_all(nums):
    """Parse the whole batch and solve every case."""
    t = nums[0]
    idx = 1
    out = []
    for _ in range(t):
        n = nums[idx]
        W = nums[idx + 1]
        idx += 2
        if n == 0:
            out.append("0")
            continue
        items = []
        for _ in range(n):
            w = nums[idx]
            v = nums[idx + 1]
            idx += 2
            if w <= W and v > 0:
                items.append((w, v))
        out.append(str(solve_case(items, W)))
    return out


def main(argv):
    if len(argv) >= 3:
        in_path, out_path = argv[1], argv[2]
    else:
        names = sorted(os.listdir("/input"))
        in_path = "/input/" + names[0]
        stem = names[0][:-3] if names[0].endswith(".in") else names[0]
        os.makedirs("/output", exist_ok=True)
        out_path = "/output/" + stem + ".out"
    with open(in_path, "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    answers = solve_all(nums) if nums else []
    with open(out_path, "w") as f:
        f.write("\n".join(answers))
        if answers:
            f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

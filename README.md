# Knapsack Blitz — Fastest Exact 0/1 Solver

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/sadiomonro-boop/knapsack-blitz-fastest-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/sadiomonro-boop/knapsack-blitz-fastest-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Exact 0/1 knapsack solver in pure Python 3.13, standard library only.
It reads a batch of cases from `/input/<id>.in` and writes one optimal
value per case to `/output/<id>.out` — file I/O, never stdin/stdout.

## Why it is fast

Every case meets at least one of four bounds, so the solver dispatches
per case to the cheapest exact method for that case:

- **All fit** — usable items' total weight ≤ W: answer is the value sum.
- **DP over capacity** — when `n × W` is small: classic reverse-loop DP.
- **DP over value** — when `n × Σvalue` is small: min-weight per value.
- **Meet in the middle** — when `n ≤ 30`: enumerate both halves, prune
  dominated pairs, binary-search the best complement.
- **Pareto frontier** — pruned list of non-dominated (weight, value)
  pairs, used where it beats both DPs (tiny capacities, tiny values).

Parsing is a single `map(int, data.split())` over the whole file; no
per-line I/O, no allocations per item in the hot loops.

## Run it

```sh
python3 main.py                 # reads /input/*.in, writes /output/*.out
python3 main.py in.txt out.txt  # explicit paths (local testing)
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=plucky-panda-24&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards</sub>

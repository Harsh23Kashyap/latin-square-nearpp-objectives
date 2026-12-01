"""One search call: up to --restarts annealing passes (seed + 1000 r for pass r) until a near-PP is found; prints one JSON line."""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from sbls import anneal  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("--n", type=int, required=True)
p.add_argument("--seed", type=int, required=True)
p.add_argument("--arm", choices=["nearpp", "imbalance"], required=True)
p.add_argument("--moves", type=int, required=True)
p.add_argument("--t0", type=float, default=2.0)
p.add_argument("--t1", type=float, default=0.05)
p.add_argument("--restarts", type=int, default=1)
args = p.parse_args()
total = 0
for r in range(args.restarts):
    sigma, cost, moves = anneal(args.n, args.seed + 1000 * r, args.arm, args.moves, args.t0, args.t1)
    total += moves
    if cost == 0:
        break
print(json.dumps({"n": args.n, "seed": args.seed, "arm": args.arm, "budget": args.moves, "t0": args.t0, "t1": args.t1,
                  "restarts_allowed": args.restarts, "passes_used": r + 1, "final_cost": cost, "moves_used": total,
                  "sigma": [int(v) for v in sigma]}))

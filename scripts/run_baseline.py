"""Baseline on the development slice (orders 4 to 28) plus the exhaustive order-4 check. Writes results/baseline/ once."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from runner import PKG, integrity, new_run_dir, search_call  # noqa: E402
from sbls import bound3, imbalance3, latin_squares, naive3  # noqa: E402

DEV_ORDERS = [4, 7, 10, 13, 16, 19, 22, 25, 28]
ARMS = ["nearpp", "imbalance"]
SEEDS = [0, 1, 2]
MOVES = 2_000_000

run_dir = new_run_dir(PKG, "baseline")
squares = latin_squares(4)
values = [imbalance3(L) for L in squares]
order4 = {"squares": len(squares), "min_imbalance3": min(values), "bound3": bound3(4), "naive3": naive3(4),
          "squares_at_min": values.count(min(values)), "distinct_imbalance3": sorted(set(values))}
rows = [search_call(run_dir, n, s, arm, MOVES, timeout=600) for n in DEV_ORDERS for arm in ARMS for s in SEEDS]
summary = {"order4": order4, "orders": DEV_ORDERS, "arms": ARMS, "seeds": SEEDS, "budget": MOVES, "per_order": {}}
for n in DEV_ORDERS:
    summary["per_order"][n] = {}
    for arm in ARMS:
        hits = [r for r in rows if r["n"] == n and r["arm"] == arm and r["found"]]
        summary["per_order"][n][arm] = {
            "seeds_found": len(hits), "seeds_run": len(SEEDS),
            "moves_used": [r.get("moves_used") for r in rows if r["n"] == n and r["arm"] == arm],
            "all_verified": all(r["verification"]["latin"] and r["verification"]["attains_bound"] for r in hits),
        }
with integrity.open_new(os.path.join(run_dir, "summary.json")) as f:
    json.dump(summary, f, indent=1)
print(json.dumps({"order4": order4, "per_order": summary["per_order"]}))

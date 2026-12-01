"""Sealed extension run (PROTOCOL.md): held-out orders 31 to 40, both objectives, 6 seeds. Refuses to start without a valid seal."""
import json
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from runner import PKG, integrity, new_run_dir, require_seal, search_call  # noqa: E402

ORDERS = [31, 34, 37, 40]
ARMS = ["nearpp", "imbalance"]
SEEDS = [10, 11, 12, 13, 14, 15]
MOVES_PER_PASS = 2_000_000
RESTARTS = 15
CAP = MOVES_PER_PASS * RESTARTS
T975_DF20 = 2.086


def analyse(rows):
    by = {(r["n"], r["arm"], r["seed"]): r for r in rows}
    pairs = []
    for n in ORDERS:
        for s in SEEDS:
            a, b = by[(n, "nearpp", s)], by[(n, "imbalance", s)]
            ma = a.get("moves_used", CAP) if a["found"] else CAP
            mb = b.get("moves_used", CAP) if b["found"] else CAP
            pairs.append({"n": n, "seed": s, "moves_nearpp": ma, "moves_imbalance": mb, "found_nearpp": a["found"],
                          "found_imbalance": b["found"], "log10_ratio": math.log10(max(mb, 1) / max(ma, 1))})
    per_order = {n: sum(p["log10_ratio"] for p in pairs if p["n"] == n) / len(SEEDS) for n in ORDERS}
    resid = [p["log10_ratio"] - per_order[p["n"]] for p in pairs]
    df = len(pairs) - len(ORDERS)
    sd = math.sqrt(sum(r * r for r in resid) / df)
    mean = sum(per_order.values()) / len(ORDERS)
    half = T975_DF20 * sd / math.sqrt(len(pairs))
    lo, hi = mean - half, mean + half
    margin = math.log10(2)
    if lo > -margin and hi < margin:
        verdict = "tie"
    elif hi < 0:
        verdict = "imbalance objective faster"
    elif lo > 0:
        verdict = "near-PP objective faster"
    else:
        verdict = "inconclusive"
    discordant = [p for p in pairs if p["found_nearpp"] != p["found_imbalance"]]
    verified = [r for r in rows if r["found"]]
    return {"pairs": pairs, "mean_log10_ratio": mean, "ci95": [lo, hi], "half_width": half, "pooled_sd": sd, "df": df,
            "verdict": verdict, "precision_floor_met": half <= margin, "discordant_pairs": len(discordant),
            "discordant_favouring_nearpp": sum(p["found_nearpp"] for p in discordant),
            "orders_with_certificate": sorted({r["n"] for r in verified}),
            "certificates_failing_check": [(r["n"], r["arm"], r["seed"]) for r in verified
                                           if not (r["verification"]["latin"] and r["verification"]["attains_bound"])],
            "mechanism_check_failures": [(r["n"], r["arm"], r["seed"]) for r in verified if not (
                r["verification"]["shifts_at_a_plus_2"] == r["verification"]["predicted_shifts_at_a_plus_2"]
                and r["verification"]["f_symmetric"] and r["verification"]["half_shift_at_a_plus_2"] in (True, None))]}


def main():
    require_seal()
    run_dir = new_run_dir(PKG, "extension")
    rows = [search_call(run_dir, n, s, arm, MOVES_PER_PASS, timeout=900, restarts=RESTARTS)
            for n in ORDERS for s in SEEDS for arm in ARMS]
    result = analyse(rows)
    with integrity.open_new(os.path.join(run_dir, "analysis.json")) as f:
        json.dump(result, f, indent=1)
    print(json.dumps({k: v for k, v in result.items() if k != "pairs"}))


if __name__ == "__main__":
    main()

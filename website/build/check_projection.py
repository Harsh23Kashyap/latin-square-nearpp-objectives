"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import gzip
import hashlib
import json
import math
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def square_imbalance3(sigma, use_inverse):
    # Rebuilt here without importing project_data.py, so a bug there cannot hide itself.
    n = len(sigma)
    col = sorted(range(n), key=lambda j: sigma[j]) if use_inverse else list(sigma)
    rows = [[(i + col[j]) % n for j in range(n)] for i in range(n)]
    where = [{s: j for j, s in enumerate(row)} for row in rows]
    total = 0
    for r1 in range(n):
        for r2 in range(r1 + 1, n):
            d = sum(abs(where[r1][s] - where[r2][s]) for s in range(n))
            total += abs(3 * d - n * (n + 1))
    return total


def main():
    data = json.load(open(DIST))
    problems = []
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs from claims.json")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the data")
    analysis = json.load(open(os.path.join(PKG, "results/extension/analysis.json")))
    for k, v in data["endpoint"].items():
        if analysis[k] != v:
            problems.append(f"endpoint {k} differs from analysis.json")
    if len(data["pairs"]) != len(analysis["pairs"]):
        problems.append("pair count differs from analysis.json")
    for p, a in zip(data["pairs"], analysis["pairs"]):
        tag = f"n{p['n']} s{p['seed']}"
        if (p["n"], p["seed"], p["log10_ratio"]) != (a["n"], a["seed"], a["log10_ratio"]):
            problems.append(f"{tag}: pair identity or ratio differs")
        for arm, rec in p["arms"].items():
            path = os.path.join(PKG, rec["receipt"])
            if hashlib.sha256(open(path, "rb").read()).hexdigest() != rec["receipt_sha256"]:
                problems.append(f"{tag} {arm}: receipt hash differs")
            receipt = json.load(gzip.open(path))
            out = json.loads(receipt["stdout"])
            expect = {"moves_used": out["moves_used"], "passes_used": out["passes_used"], "sigma": out["sigma"],
                      "found": out["final_cost"] == 0, "seconds": receipt["seconds"], "at_cap": out["moves_used"] >= data["cap"]}
            for k, v in expect.items():
                if rec[k] != v:
                    problems.append(f"{tag} {arm}: {k} differs from the receipt")
            if (out["n"], out["seed"], out["arm"]) != (p["n"], p["seed"], arm):
                problems.append(f"{tag} {arm}: receipt is for another call")
            if a[f"moves_{arm}"] != rec["moves_used"] or a[f"found_{arm}"] != rec["found"]:
                problems.append(f"{tag} {arm}: differs from analysis.json")
            n, sigma = p["n"], rec["sigma"]
            profile = [sum(abs(sigma[(j + d) % n] - sigma[j]) for j in range(n)) for d in range(1, n)]
            if profile != rec["profile"] or rec["level_a"] * 3 != n * (n + 1) - 2 or rec["bound3"] * 3 != 4 * n * (n - 1):
                problems.append(f"{tag} {arm}: shift profile or levels differ")
            if square_imbalance3(sigma, True) != rec["i3_inverse"] or square_imbalance3(sigma, False) != rec["i3_sigma"]:
                problems.append(f"{tag} {arm}: imbalance differs from the rebuilt square")
            if rec["found"] != (rec["i3_inverse"] == rec["bound3"]):
                problems.append(f"{tag} {arm}: found flag and imbalance disagree")
    by_order = {}
    for a in analysis["pairs"]:
        by_order.setdefault(str(a["n"]), []).append(a["log10_ratio"])
    for n, v in by_order.items():
        if not math.isclose(data["per_order_mean"][n], sum(v) / len(v), rel_tol=0, abs_tol=1e-12):
            problems.append(f"per-order mean {n} differs")
    secondary = json.load(open(os.path.join(PKG, "results/extension-secondary.json")))
    for n, v in secondary["per_order_mean_log10_ratio"].items():
        if round(data["per_order_mean"][str(n)], 3) != round(float(v), 3):
            problems.append(f"per-order mean {n} differs from extension-secondary.json")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({len(data['pairs'])} pairs, {len(data['claims'])} claims)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()

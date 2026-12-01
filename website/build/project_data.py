"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import gzip
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
RUN = "results/extension"
ARMS = ("nearpp", "imbalance")
CAP = 30_000_000
SAVED = {"n": 31, "seed": 10, "arm": "nearpp"}


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def full_square(sigma, inverse=True):
    n = len(sigma)
    inv = [0] * n
    for j, v in enumerate(sigma):
        inv[v] = j
    col = inv if inverse else sigma
    return [[(i + col[j]) % n for j in range(n)] for i in range(n)]


def imbalance3(square):
    n = len(square)
    pos = [[0] * n for _ in range(n)]
    for r, row in enumerate(square):
        for j, s in enumerate(row):
            pos[r][s] = j
    return sum(abs(3 * sum(abs(pos[r1][s] - pos[r2][s]) for s in range(n)) - n * (n + 1))
               for r1 in range(n) for r2 in range(r1 + 1, n))


def shift_profile(sigma):
    n = len(sigma)
    return [sum(abs(sigma[(j + d) % n] - sigma[j]) for j in range(n)) for d in range(1, n)]


def arm_record(n, seed, arm):
    rel = f"{RUN}/receipts/n{n:03d}-{arm}-s{seed}.json.gz"
    rec = json.load(gzip.open(os.path.join(PKG, rel)))
    out = json.loads(rec["stdout"])
    sigma = out["sigma"]
    i3 = imbalance3(full_square(sigma))
    bound3 = 4 * n * (n - 1) // 3
    return {
        "found": out["final_cost"] == 0, "moves_used": out["moves_used"], "passes_used": out["passes_used"],
        "at_cap": out["moves_used"] >= CAP, "seconds": rec["seconds"], "sigma": sigma,
        "level_a": (n * (n + 1) - 2) // 3, "profile": shift_profile(sigma),
        "i3_inverse": i3, "i3_sigma": imbalance3(full_square(sigma, inverse=False)), "bound3": bound3,
        "receipt": rel, "receipt_sha256": sha256(os.path.join(PKG, rel)),
    }


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    rerun = json.load(open(os.path.join(PKG, "results", "rerun.json")))
    assert rerun["matched"] is True, "clean rerun did not match"
    analysis = json.load(open(os.path.join(PKG, RUN, "analysis.json")))
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    pairs = []
    for p in analysis["pairs"]:
        arms = {arm: arm_record(p["n"], p["seed"], arm) for arm in ARMS}
        assert arms["nearpp"]["moves_used"] == p["moves_nearpp"] and arms["imbalance"]["moves_used"] == p["moves_imbalance"]
        assert arms["nearpp"]["found"] == p["found_nearpp"] and arms["imbalance"]["found"] == p["found_imbalance"]
        pairs.append({"n": p["n"], "seed": p["seed"], "log10_ratio": p["log10_ratio"], "arms": arms})
    per_order = {}
    for p in pairs:
        per_order.setdefault(str(p["n"]), []).append(p["log10_ratio"])
    data = {
        "schema": 1, "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "endpoint": {k: analysis[k] for k in ("mean_log10_ratio", "ci95", "half_width", "pooled_sd", "df", "verdict", "precision_floor_met")},
        "per_order_mean": {n: sum(v) / len(v) for n, v in per_order.items()},
        "cap": CAP, "threshold_log10": 0.30102999566398120, "saved": SAVED, "pairs": pairs,
        "sources": {"analysis": f"{RUN}/analysis.json", "validation": validations, "rerun": "results/rerun.json"},
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), "with", len(pairs), "pairs")


if __name__ == "__main__":
    main()

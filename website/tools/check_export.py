"""Check a pair exported from the site: provenance, the pair's saved values, and the square rebuilt from each sigma.

Usage: python3 website/tools/check_export.py <export.json>   (run from the package folder or anywhere inside it)
Exit 0 when every check passes, 1 otherwise.
"""
import hashlib
import json
import os
import sys

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = os.path.dirname(SITE)


def imbalance3(sigma, use_inverse):
    n = len(sigma)
    col = [0] * n
    for j, v in enumerate(sigma):
        col[v] = j
    if not use_inverse:
        col = list(sigma)
    rows = [[(i + col[j]) % n for j in range(n)] for i in range(n)]
    latin = all(sorted(r) == list(range(n)) for r in rows) and all(sorted(rows[i][j] for i in range(n)) == list(range(n)) for j in range(n))
    where = [{s: j for j, s in enumerate(r)} for r in rows]
    total = sum(abs(3 * sum(abs(where[a][s] - where[b][s]) for s in range(n)) - n * (n + 1)) for a in range(n) for b in range(a + 1, n))
    return latin, total


def main(path):
    exp = json.load(open(path))
    problems = []
    data_path = next((p for p in (os.path.join(SITE, "dist", "data.json"), os.path.join(SITE, "public", "data.json")) if os.path.exists(p)), None)
    if not data_path:
        print("FAIL no data.json next to the site")
        return 1
    data = json.load(open(data_path))
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    for key in ("schema", "package_version", "data_sha256"):
        if exp.get(key) != data.get(key):
            problems.append(f"{key} differs from the site's data.json")
    claim_ids = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= claim_ids:
        problems.append("claim_ids missing or not in claims.json")
    pair = exp.get("pair", {})
    saved = next((p for p in data["pairs"] if p["n"] == pair.get("n") and p["seed"] == pair.get("seed")), None)
    if saved is None:
        problems.append("the exported pair is not one of the saved pairs")
    else:
        if pair.get("log10_ratio") != saved["log10_ratio"]:
            problems.append("log10_ratio differs from the saved pair")
        for arm in ("nearpp", "imbalance"):
            got, ref = pair.get("arms", {}).get(arm), saved["arms"][arm]
            if not got:
                problems.append(f"{arm}: arm missing")
                continue
            for key in ("found", "moves_used", "passes_used", "at_cap", "sigma", "i3_inverse", "i3_sigma", "bound3", "receipt", "receipt_sha256"):
                if got.get(key) != ref[key]:
                    problems.append(f"{arm}: {key} differs from the saved pair")
            n, sigma = pair["n"], got.get("sigma", [])
            if sorted(sigma) != list(range(n)):
                problems.append(f"{arm}: sigma is not a permutation of 0..n-1")
                continue
            latin, i3 = imbalance3(sigma, True)
            _, i3_sigma = imbalance3(sigma, False)
            if not latin:
                problems.append(f"{arm}: rebuilt square is not Latin")
            if i3 != got["i3_inverse"] or i3_sigma != got["i3_sigma"]:
                problems.append(f"{arm}: imbalance does not match the rebuilt square")
            if 3 * got["bound3"] != 4 * n * (n - 1):
                problems.append(f"{arm}: bound3 is not 4n(n-1)/3")
            if got["found"] != (i3 == got["bound3"]):
                problems.append(f"{arm}: found flag disagrees with the rebuilt square")
            receipt = os.path.join(PKG, got["receipt"])
            if os.path.exists(receipt) and hashlib.sha256(open(receipt, "rb").read()).hexdigest() != got["receipt_sha256"]:
                problems.append(f"{arm}: receipt hash differs from {got['receipt']}")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"(order {pair.get('n')}, seed {pair.get('seed')})")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))

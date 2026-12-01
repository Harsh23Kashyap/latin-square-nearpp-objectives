"""Separately implemented validator for the sealed extension (results/extension/).

Written from the raw receipts, PROTOCOL.md and the paper's definitions (arXiv 2603.08322v2, Eq. 1,
Definition 4, Proposition 5). It does not import the producer code in src/ or scripts/.

Definitions used:
- Circulant square L[i][j] = (i + sigma^{-1}(j)) mod n; row distance d(r1, r2) = sum over symbols s
  of |pos(r1, s) - pos(r2, s)|; 3 I(L) = sum over r1 < r2 of |3 d(r1, r2) - n(n + 1)|.
- Lower bound 3 I >= 4n(n - 1)/3 (Proposition 5 equality for near-PPs); naive bound 3 I >= n(n - 1)/2.
- f_sigma(delta) = sum over j of |sigma(j + delta) - sigma(j)|. The shift values are even and sum to
  n(n^2 - 1)/3, so a near-PP (every f in {a, a + 2}) forces a = (n(n + 1) - 2)/3 for n mod 3 = 1.
"""
import copy
import gzip
import hashlib
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = "results/extension"
ORDERS = [31, 34, 37, 40]
SEEDS = [10, 11, 12, 13, 14, 15]
ARMS = ["nearpp", "imbalance"]
MOVES, PASSES = 2_000_000, 15
CAP = MOVES * PASSES
T975_DF20 = 2.086
MARGIN = math.log10(2)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def full_square(sigma, inverse=True):
    n = len(sigma)
    inv = [0] * n
    for j, v in enumerate(sigma):
        inv[v] = j
    col = inv if inverse else sigma
    return [[(i + col[j]) % n for j in range(n)] for i in range(n)]


def is_latin(L):
    n = len(L)
    full = set(range(n))
    return all(set(row) == full for row in L) and all({L[i][j] for i in range(n)} == full for j in range(n))


def imbalance3(L):
    n = len(L)
    pos = [[0] * n for _ in range(n)]
    for r in range(n):
        for j, s in enumerate(L[r]):
            pos[r][s] = j
    total = 0
    for r1 in range(n):
        for r2 in range(r1 + 1, n):
            d = sum(abs(pos[r1][s] - pos[r2][s]) for s in range(n))
            total += abs(3 * d - n * (n + 1))
    return total


def shift_values(sigma):
    n = len(sigma)
    return [sum(abs(sigma[(j + d) % n] - sigma[j]) for j in range(n)) for d in range(n)]


def certificate_checks(n, sigma):
    a = (n * (n + 1) - 2) // 3
    f = shift_values(sigma)
    L = full_square(sigma)
    i3 = imbalance3(L)
    return {
        "is_permutation": sorted(sigma) == list(range(n)),
        "latin": is_latin(L),
        "imbalance3_full_square": i3,
        "bound3": 4 * n * (n - 1) // 3,
        "naive3": n * (n - 1) // 2,
        "attains_bound": 3 * i3 == 4 * n * (n - 1),
        "above_naive": 2 * i3 > n * (n - 1),
        "near_pp": all(f[d] in (a, a + 2) for d in range(1, n)),
        "shifts_at_a_plus_2": sum(f[d] == a + 2 for d in range(1, n)),
        "predicted_shifts_at_a_plus_2": (n - 1) // 3,
        "f_symmetric": all(f[d] == f[n - d] for d in range(1, n)),
        "half_shift_at_a_plus_2": (f[n // 2] == a + 2) if n % 2 == 0 else None,
        "imbalance3_without_inverse": imbalance3(full_square(sigma, inverse=False)),
    }


def endpoint(moves):
    """moves: {(n, seed): (moves_nearpp, moves_imbalance)} after censoring at the cap."""
    ratio = {k: math.log10(mi / mn) for k, (mn, mi) in moves.items()}
    per_order = {n: sum(ratio[(n, s)] for s in SEEDS) / len(SEEDS) for n in ORDERS}
    df = len(ratio) - len(ORDERS)
    sd = math.sqrt(sum((ratio[(n, s)] - per_order[n]) ** 2 for n, s in ratio) / df)
    mean = sum(per_order.values()) / len(ORDERS)
    half = T975_DF20 * sd / math.sqrt(len(ratio))
    lo, hi = mean - half, mean + half
    if -MARGIN < lo and hi < MARGIN:
        label = "tie"
    elif hi < 0:
        label = "imbalance objective faster"
    elif lo > 0:
        label = "near-PP objective faster"
    else:
        label = "inconclusive"
    return {"ratio": ratio, "per_order": per_order, "mean": mean, "lo": lo, "hi": hi, "half": half, "sd": sd, "df": df,
            "label": label, "precision_floor_met": half <= MARGIN,
            "H_supported": hi < MARGIN, "H_refuted": lo > 0 and not (-MARGIN < lo and hi < MARGIN)}


def load_bundle(run=RUN):
    root = os.path.join(PKG, run)
    receipts = {}
    for name in sorted(os.listdir(os.path.join(root, "receipts"))):
        with gzip.open(os.path.join(root, "receipts", name)) as f:
            receipts[name] = json.load(f)
    with open(os.path.join(root, "progress.jsonl")) as f:
        progress = [json.loads(line) for line in f if line.strip()]
    bundle = {"receipts": receipts, "progress": progress}
    for key, rel in (("analysis", f"{run}/analysis.json"), ("secondary", "results/extension-secondary.json"),
                     ("run", "results/extension-run.json"), ("seal", "results/freeze.json")):
        with open(os.path.join(PKG, rel)) as f:
            bundle[key] = json.load(f)
    return bundle


def parse_receipt(name, rec):
    cmd = rec["cmd"]
    args = dict(zip(cmd[2::2], cmd[3::2]))
    out = json.loads(rec["stdout"].strip().splitlines()[-1])
    return args, out


def close(x, y, tol=1e-12):
    return abs(x - y) <= tol


def validate(bundle):
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    seal = bundle["seal"]["files"]
    calls, errors = {}, []
    for name, rec in bundle["receipts"].items():
        try:
            args, out = parse_receipt(name, rec)
            key = (int(args["--n"]), args["--arm"], int(args["--seed"]))
            if f"n{key[0]:03d}-{key[1]}-s{key[2]}.json.gz" != name:
                errors.append(f"{name}: file name does not match cmd {key}")
            if (out["n"], out["arm"], out["seed"]) != key:
                errors.append(f"{name}: stdout labels {out['n'], out['arm'], out['seed']} differ from cmd {key}")
            if (args["--moves"], args["--t0"], args["--t1"], args["--restarts"]) != (str(MOVES), "2.0", "0.05", str(PASSES)):
                errors.append(f"{name}: schedule differs from PROTOCOL.md")
            if rec["returncode"] != 0 or rec["timed_out"]:
                errors.append(f"{name}: returncode {rec['returncode']}, timed_out {rec['timed_out']}")
            for path, digest in rec["input_sha256"].items():
                rel = package_relative(path)
                if seal.get(rel) != digest:
                    errors.append(f"{name}: input {rel} hash differs from the seal")
            if key in calls:
                errors.append(f"{name}: duplicate call {key}")
            calls[key] = out
        except (KeyError, ValueError, IndexError) as exc:
            errors.append(f"{name}: unreadable ({exc})")
    check("receipts: labels, schedule, exit status and input hashes", not errors, "; ".join(errors[:5]) or
          f"{len(calls)} receipts parsed, worker and sbls hashes equal the seal")

    expected = {(n, a, s) for n in ORDERS for a in ARMS for s in SEEDS}
    check("split: receipts are exactly the evaluation cohort", set(calls) == expected and len(bundle["receipts"]) == 48,
          f"{len(set(calls) & expected)} of 48 expected calls present, {len(set(calls) - expected)} outside the cohort")
    prog_keys = [(r["n"], r["arm"], r["seed"]) for r in bundle["progress"]]
    check("split: progress.jsonl rows are exactly the evaluation cohort",
          sorted(prog_keys) == sorted(expected) and len(prog_keys) == 48, f"{len(prog_keys)} rows")
    if set(calls) != expected:
        return checks, {}

    bad = []
    for key, out in calls.items():
        p, m, cost = out["passes_used"], out["moves_used"], out["final_cost"]
        if cost == 0 and not (1 <= p <= PASSES and (p - 1) * MOVES < m <= p * MOVES):
            bad.append(f"{key}: hit with passes {p}, moves {m}")
        if cost != 0 and not (p == PASSES and m == CAP):
            bad.append(f"{key}: no hit but passes {p}, moves {m}")
    check("identity: moves_used lies in the last pass used, misses use all 15 passes", not bad, "; ".join(bad[:5]) or "48 of 48")

    mismatched, cert_bad, mech_bad, verif_bad, inverse_changes = [], [], [], [], 0
    for row in bundle["progress"]:
        key = (row["n"], row["arm"], row["seed"])
        out = calls.get(key)
        if out is None:
            mismatched.append(f"{key}: no receipt")
            continue
        found = out["final_cost"] == 0
        if (row.get("moves_used"), row.get("final_cost"), row.get("sigma"), row.get("found")) != \
                (out["moves_used"], out["final_cost"], out["sigma"], found) or \
                row.get("receipt") != f"{RUN}/receipts/n{key[0]:03d}-{key[1]}-s{key[2]}.json.gz":
            mismatched.append(f"{key}: progress row differs from its receipt")
        if found:
            c = certificate_checks(row["n"], out["sigma"])
            if not (c["is_permutation"] and c["latin"] and c["attains_bound"] and c["near_pp"]):
                cert_bad.append(key)
            if not (c["shifts_at_a_plus_2"] == c["predicted_shifts_at_a_plus_2"] and c["f_symmetric"]
                    and c["half_shift_at_a_plus_2"] in (True, None)):
                mech_bad.append(key)
            inverse_changes += c["imbalance3_without_inverse"] != c["imbalance3_full_square"]
            reported = {k: v for k, v in row.get("verification", {}).items() if k in c}
            if reported != {k: c[k] for k in reported} or len(reported) != 12:
                verif_bad.append(key)
    hits = [k for k, o in calls.items() if o["final_cost"] == 0]
    check("progress.jsonl rows equal their receipts", not mismatched, "; ".join(mismatched[:5]) or "48 of 48")
    check("certificates: full-square 3I = 4n(n-1)/3, Latin, near-PP (Proposition 5)", not cert_bad,
          f"{len(hits) - len(cert_bad)} of {len(hits)} pass")
    check("mechanism check from PROTOCOL.md", not mech_bad, f"{len(hits) - len(mech_bad)} of {len(hits)} pass")
    check("reported verification fields equal the recomputation", not verif_bad,
          f"{len(hits) - len(verif_bad)} of {len(hits)} certificates match on 12 fields")

    moves = {(n, s): tuple(calls[(n, a, s)]["moves_used"] if calls[(n, a, s)]["final_cost"] == 0 else CAP for a in ARMS)
             for n in ORDERS for s in SEEDS}
    ep = endpoint(moves)
    an = bundle["analysis"]
    pair_bad = []
    for p in an["pairs"]:
        k = (p["n"], p["seed"])
        if k not in moves or (p["moves_nearpp"], p["moves_imbalance"]) != moves[k] or not close(p["log10_ratio"], ep["ratio"][k]) \
                or (p["found_nearpp"], p["found_imbalance"]) != tuple(calls[(k[0], a, k[1])]["final_cost"] == 0 for a in ARMS):
            pair_bad.append(k)
    check("analysis.json pairs equal the recomputed pairs", not pair_bad and len(an["pairs"]) == 24,
          f"{24 - len(pair_bad)} of 24 pairs match")
    primary_ok = (close(an["mean_log10_ratio"], ep["mean"]) and close(an["ci95"][0], ep["lo"]) and close(an["ci95"][1], ep["hi"])
                  and close(an["half_width"], ep["half"]) and close(an["pooled_sd"], ep["sd"]) and an["df"] == ep["df"])
    check("primary endpoint: mean, interval, half-width, pooled SD, df", primary_ok,
          f"recomputed mean {ep['mean']:.3f}, 95% interval {ep['lo']:.3f} to {ep['hi']:.3f}, SD {ep['sd']:.3f}, df {ep['df']}")
    check("label and precision floor", an["verdict"] == ep["label"] and an["precision_floor_met"] == ep["precision_floor_met"],
          f"label {ep['label']}, precision floor met {ep['precision_floor_met']}, H supported {ep['H_supported']}, "
          f"H refuted {ep['H_refuted']}")

    discordant = [k for k in moves if (calls[(k[0], 'nearpp', k[1])]["final_cost"] == 0) != (calls[(k[0], 'imbalance', k[1])]["final_cost"] == 0)]
    fav = sum(calls[(n, "nearpp", s)]["final_cost"] == 0 for n, s in discordant)
    orders_cert = sorted({k[0] for k in hits})
    check("analysis.json counts", an["discordant_pairs"] == len(discordant) and an["discordant_favouring_nearpp"] == fav
          and an["orders_with_certificate"] == orders_cert and an["certificates_failing_check"] == []
          and an["mechanism_check_failures"] == [], f"discordant {len(discordant)}, favouring near-PP {fav}, orders {orders_cert}")

    sec, sec_bad = bundle["secondary"], []
    for a in ARMS:
        arm_calls = {k: o for k, o in calls.items() if k[1] == a}
        arm_hits = [k for k, o in arm_calls.items() if o["final_cost"] == 0]
        passes = [o["passes_used"] for o in arm_calls.values()]
        got = sec["arms"][a]
        want = {"calls": len(arm_calls), "hits": len(arm_hits), "censored_at_cap": len(arm_calls) - len(arm_hits),
                "hits_by_order": {str(n): sum(k[0] == n for k in arm_hits) for n in ORDERS},
                "certificates_passing_full_square_check": sum(k not in cert_bad for k in arm_hits),
                "certificates_passing_mechanism_check": sum(k not in mech_bad for k in arm_hits)}
        sec_bad += [f"{a}.{k}" for k, v in want.items() if got.get(k) != v]
        if not (close(got["passes_used"]["mean"], sum(passes) / len(passes)) and got["passes_used"]["max"] == max(passes)
                and got["passes_used"]["calls_over_1_pass"] == sum(p > 1 for p in passes)):
            sec_bad.append(f"{a}.passes_used")
    sec_bad += [f"per_order.{n}" for n in ORDERS if not close(sec["per_order_mean_log10_ratio"][str(n)], ep["per_order"][n])]
    extra = sec["extra_not_in_protocol"]
    if (sec["calls"], sec["discordant_pairs"], extra["certificates"],
            extra["certificates_whose_imbalance_changes_with_sigma_in_place_of_inverse"]) != (48, len(discordant), len(hits), inverse_changes):
        sec_bad.append("totals")
    check("extension-secondary.json counts", not sec_bad, ", ".join(sec_bad) or
          f"hits near-PP {sum(1 for k in hits if k[1] == 'nearpp')} of 24, imbalance {sum(1 for k in hits if k[1] == 'imbalance')} of 24; "
          f"censored {48 - len(hits)} of 48; sigma in place of inverse changes 3I for {inverse_changes} of {len(hits)}")
    check("extension-run.json receipt count", bundle["run"]["receipts"] == len(bundle["receipts"]) == 48 and bundle["run"]["exit_code"] == 0,
          f"{bundle['run']['receipts']} recorded, {len(bundle['receipts'])} on disk")

    recomputed = {"primary_endpoint": ep["mean"], "ci95": [ep["lo"], ep["hi"]], "half_width": ep["half"], "pooled_sd": ep["sd"],
                  "df": ep["df"], "label": ep["label"], "precision_floor_met": ep["precision_floor_met"],
                  "per_order_mean_log10_ratio": {str(n): v for n, v in ep["per_order"].items()},
                  "hits": {a: sum(1 for k in hits if k[1] == a) for a in ARMS}, "censored_at_cap": 48 - len(hits),
                  "discordant_pairs": len(discordant), "certificates_verified": len(hits) - len(cert_bad),
                  "mechanism_check_passed": len(hits) - len(mech_bad), "inverse_swap_changes_imbalance": inverse_changes}
    return checks, recomputed


def corruptions():
    def reorder(b):  # two calls of the same order and arm exchange their outputs
        x, y = "n031-nearpp-s10.json.gz", "n031-nearpp-s11.json.gz"
        b["receipts"][x]["stdout"], b["receipts"][y]["stdout"] = b["receipts"][y]["stdout"], b["receipts"][x]["stdout"]

    def score_change(b):
        rec = b["receipts"]["n034-imbalance-s12.json.gz"]
        out = json.loads(rec["stdout"])
        out["moves_used"] += 1
        rec["stdout"] = json.dumps(out) + "\n"

    def reported_endpoint(b):
        b["analysis"]["mean_log10_ratio"] += 0.001

    def membership_drop(b):
        del b["receipts"]["n040-imbalance-s15.json.gz"]

    def membership_dev_seed(b):
        row = next(r for r in b["progress"] if (r["n"], r["arm"], r["seed"]) == (37, "nearpp", 15))
        row["seed"] = 2

    def label_flip_arm(b):
        row = next(r for r in b["progress"] if (r["n"], r["arm"], r["seed"]) == (31, "imbalance", 13))
        row["arm"] = "nearpp"

    def label_flip_found(b):
        row = next(r for r in b["progress"] if r.get("found") and r["n"] == 37)
        row["found"] = False

    def label_flip_verdict(b):
        b["analysis"]["verdict"] = "near-PP objective faster"

    def certificate_swap(b):
        rec = next(r for n, r in b["receipts"].items() if json.loads(r["stdout"])["final_cost"] == 0 and n.startswith("n034"))
        out = json.loads(rec["stdout"])
        out["sigma"][0], out["sigma"][1] = out["sigma"][1], out["sigma"][0]
        rec["stdout"] = json.dumps(out) + "\n"
        row = next(r for r in b["progress"] if (r["n"], r["arm"], r["seed"]) == (out["n"], out["arm"], out["seed"]))
        row["sigma"] = out["sigma"]

    def hash_change(b):
        rec = b["receipts"]["n031-nearpp-s12.json.gz"]
        path = next(p for p in rec["input_sha256"] if p.endswith("sbls.py"))
        rec["input_sha256"][path] = "0" * 64

    return [("reorder: two calls exchange outputs", reorder), ("score change: one moves_used plus 1", score_change),
            ("score change: reported primary endpoint plus 0.001", reported_endpoint),
            ("membership change: one call removed", membership_drop),
            ("membership change: seed 15 relabelled as development seed 2", membership_dev_seed),
            ("label flip: arm imbalance to nearpp", label_flip_arm), ("label flip: found true to false", label_flip_found),
            ("label flip: verdict", label_flip_verdict),
            ("certificate change: two sigma entries swapped in receipt and progress", certificate_swap),
            ("hash change: sbls.py input hash in one receipt", hash_change)]


def package_relative(path):
    """Receipts store the absolute path the run used; map it to a package path wherever this copy now lives."""
    norm = path.replace(os.sep, "/")
    for marker in ("/projects/study-012/", "/packages/study-012/"):
        if marker in norm:
            return norm.split(marker, 1)[1]
    return os.path.relpath(path, PKG)


def main(out_path="results/extension-validation.json"):
    seal = json.load(open(os.path.join(PKG, "results/freeze.json")))["files"]
    seal_bad = [rel for rel, digest in seal.items() if sha256(os.path.join(PKG, rel)) != digest]
    bundle = load_bundle()
    checks, recomputed = validate(bundle)
    checks.insert(0, {"name": "seal: sealed files hash to results/freeze.json", "ok": not seal_bad,
                      "detail": ", ".join(seal_bad) or f"{len(seal)} of {len(seal)} files match"})
    tests = []
    if not all(c["ok"] for c in checks):
        raise SystemExit("clean data failed a check; corruption tests would be meaningless")
    for name, corrupt in corruptions():
        b = copy.deepcopy(bundle)
        corrupt(b)
        try:
            bad_checks, _ = validate(b)
            caught = [c["name"] for c in bad_checks if not c["ok"]]
        except (KeyError, ValueError, StopIteration, ZeroDivisionError) as exc:
            caught = [f"validator raised {type(exc).__name__}"]
        tests.append({"name": name, "rejected": bool(caught), "caught_by": caught})
    inputs = {rel: sha256(os.path.join(PKG, rel)) for rel in
              ["PROTOCOL.md", "results/freeze.json", f"{RUN}/progress.jsonl", f"{RUN}/analysis.json",
               "results/extension-secondary.json", "results/extension-run.json"]}
    inputs.update({f"{RUN}/receipts/{n}": sha256(os.path.join(PKG, RUN, "receipts", n)) for n in sorted(bundle["receipts"])})
    result = {"validator": "validate/validate_extension.py", "label": "separately implemented local validation",
              "inputs": inputs, "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
              "checks": checks, "corruption_tests": tests, "recomputed": recomputed,
              "t_quantile": "t(0.975, 20) = 2.086 as written in PROTOCOL.md"}
    with open(os.path.join(PKG, out_path), "x") as f:
        json.dump(result, f, indent=1)
    print(json.dumps({"passed": result["passed"], "failed_checks": [c["name"] for c in checks if not c["ok"]],
                      "corruptions_rejected": sum(t["rejected"] for t in tests), "corruptions": len(tests)}))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())

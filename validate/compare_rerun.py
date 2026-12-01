"""Compare the clean rerun (results/rerun-1/) with the sealed run (results/extension/) by the exact rule
in PROTOCOL.md (Rerun tolerance) and write results/rerun.json once."""
import gzip
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validate_extension import ARMS, CAP, ORDERS, PKG, SEEDS, certificate_checks, endpoint  # noqa: E402

FIELDS = ["passes_used", "moves_used", "sigma", "final_cost"]


def outputs(run):
    calls = {}
    for n in ORDERS:
        for s in SEEDS:
            for a in ARMS:
                with gzip.open(os.path.join(PKG, run, "receipts", f"n{n:03d}-{a}-s{s}.json.gz")) as f:
                    rec = json.load(f)
                out = json.loads(rec["stdout"].strip().splitlines()[-1]) if rec["returncode"] == 0 else {}
                calls[(n, a, s)] = {"rec": rec, "out": out}
    return calls


def main():
    first, again = outputs("results/extension"), outputs("results/rerun-1")
    diffs = []
    for key in first:
        for field in FIELDS:
            if first[key]["out"].get(field) != again[key]["out"].get(field):
                diffs.append({"call": list(key), "field": field})
        if first[key]["rec"]["input_sha256"].values() and \
                list(first[key]["rec"]["input_sha256"].values()) != list(again[key]["rec"]["input_sha256"].values()):
            diffs.append({"call": list(key), "field": "input_sha256"})
    cert_fail = sum(1 for k, c in again.items() if c["out"].get("final_cost") == 0 and not (
        lambda v: v["latin"] and v["attains_bound"] and v["near_pp"])(certificate_checks(k[0], c["out"]["sigma"])))
    eps = []
    for calls in (first, again):
        moves = {(n, s): tuple(calls[(n, a, s)]["out"]["moves_used"] if calls[(n, a, s)]["out"].get("final_cost") == 0 else CAP
                               for a in ARMS) for n in ORDERS for s in SEEDS}
        eps.append(endpoint(moves))
    for name in ("mean", "lo", "hi", "half", "sd", "label", "precision_floor_met"):
        if eps[0][name] != eps[1][name]:
            diffs.append({"call": "primary endpoint", "field": name, "first": eps[0][name], "rerun": eps[1][name]})
    if cert_fail:
        diffs.append({"call": "rerun certificates", "field": "full-square check", "failing": cert_fail})
    seconds = [c["rec"]["seconds"] for c in again.values()]
    rec = {
        "label": "clean rerun",
        "environment": "same locked venv environment/.venv (Python 3.13, numpy 2.2.6, numba 0.68.1 per uv.lock), no rebuild; "
                       "PYTHONDONTWRITEBYTECODE=1, empty per-call PYTHONPYCACHEPREFIX and NUMBA_CACHE_DIR, so the first run's "
                       "bytecode and numba caches in src/__pycache__ were not read; PATH /usr/bin:/bin, PYTHONHASHSEED 0, no credentials",
        "commands": [f"cd {os.path.dirname(os.path.dirname(PKG))}/toolkit && python3 -m prt heavy -- "
                     f"{PKG}/environment/.venv/bin/python -B {PKG}/validate/rerun_extension.py",
                     "python3 -B validate/compare_rerun.py"],
        "new_directory": "results/rerun-1",
        "calls_compared": len(first),
        "rerun_worker_errors_or_timeouts": sum(c["rec"]["returncode"] != 0 or c["rec"]["timed_out"] for c in again.values()),
        "compared": [f"receipts/<call>.stdout.{f}" for f in FIELDS] + ["receipts/<call>.input_sha256",
                     "primary endpoint mean, 95% interval, half-width, pooled SD", "label", "precision_floor_met",
                     "rerun certificates: full-square check"],
        "excluded_fields": ["seconds", "receipt cmd order of execution (calls ran 4 at a time)"],
        "tolerances": {f: "exact" for f in FIELDS + ["primary endpoint", "label"]},
        "recomputed": {"first": {k: eps[0][k] for k in ("mean", "lo", "hi", "label")},
                       "rerun": {k: eps[1][k] for k in ("mean", "lo", "hi", "label")}},
        "rerun_seconds_total": round(sum(seconds), 1),
        "matched": not diffs,
        "differences": diffs,
    }
    with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "differences": len(diffs), "calls": len(first)}))


if __name__ == "__main__":
    main()

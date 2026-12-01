"""Secondary measures of PROTOCOL.md from the kept extension outputs (progress.jsonl, receipts, analysis.json). Written after the run; not sealed."""
import gzip
import json
import os
import statistics
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit"))
from prt import integrity  # noqa: E402

run = os.path.join(PKG, "results", sys.argv[1] if len(sys.argv) > 1 else "extension")
rows = [json.loads(line) for line in open(os.path.join(run, "progress.jsonl"))]
analysis = json.load(open(os.path.join(run, "analysis.json")))
for r in rows:
    rec = json.load(gzip.open(os.path.join(PKG, r["receipt"])))
    out = rec["stdout"].strip().splitlines()
    r["passes_used"] = json.loads(out[-1])["passes_used"] if rec["returncode"] == 0 and out else None


def mech_ok(v):
    return (v["shifts_at_a_plus_2"] == v["predicted_shifts_at_a_plus_2"] and v["f_symmetric"]
            and v["half_shift_at_a_plus_2"] in (True, None))


arms = {}
for arm in ("nearpp", "imbalance"):
    rs = [r for r in rows if r["arm"] == arm]
    found = [r for r in rs if r["found"]]
    passes = [r["passes_used"] for r in rs if r["passes_used"] is not None]
    secs = [r["seconds"] for r in rs]
    arms[arm] = {
        "calls": len(rs),
        "hits": len(found),
        "censored_at_cap": len(rs) - len(found),
        "worker_errors_or_timeouts": sum(1 for r in rs if r["returncode"] != 0 or r["timed_out"]),
        "hits_by_order": {str(n): sum(1 for r in found if r["n"] == n) for n in sorted({r["n"] for r in rs})},
        "passes_used": {"mean": statistics.mean(passes), "max": max(passes), "calls_over_1_pass": sum(p > 1 for p in passes)},
        "seconds_per_call": {"median": statistics.median(secs), "max": max(secs), "total": sum(secs)},
        "certificates_passing_full_square_check": sum(1 for r in found if r["verification"]["latin"] and r["verification"]["attains_bound"]),
        "certificates_passing_mechanism_check": sum(1 for r in found if mech_ok(r["verification"])),
    }

orders = sorted({p["n"] for p in analysis["pairs"]})
per_order = {str(n): statistics.mean(p["log10_ratio"] for p in analysis["pairs"] if p["n"] == n) for n in orders}
found_rows = [r for r in rows if r["found"]]
summary = {
    "run_dir": os.path.relpath(run, PKG),
    "calls": len(rows),
    "arms": arms,
    "per_order_mean_log10_ratio": per_order,
    "discordant_pairs": analysis["discordant_pairs"],
    "extra_not_in_protocol": {
        "certificates_whose_imbalance_changes_with_sigma_in_place_of_inverse": sum(
            1 for r in found_rows if r["verification"]["imbalance3_without_inverse"] != r["verification"]["imbalance3_full_square"]),
        "certificates": len(found_rows),
    },
}
with integrity.open_new(os.path.join(PKG, "results", os.path.basename(run) + "-secondary.json")) as f:
    json.dump(summary, f, indent=1)
print(json.dumps(summary))

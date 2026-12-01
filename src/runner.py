"""Runner support: seal check, write-once run directories, one gzip receipt per search call, full-square verification."""
import json
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit")
sys.path.insert(0, TOOLKIT)
sys.path.insert(0, os.path.join(PKG, "src"))
from prt import integrity  # noqa: E402
from sbls import (bound3, circulant, circulant_without_inverse, imbalance3, is_latin, naive3,  # noqa: E402
                  near_pp_target, shift_correlation)

PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
WORKER = os.path.join(PKG, "scripts", "sa_worker.py")


def require_seal(pkg=PKG):
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        raise SystemExit("refusing to run: no seal at results/freeze.json")
    changed = integrity.check_seal(pkg)
    if changed:
        raise SystemExit("refusing to run: sealed files changed: " + ", ".join(changed))


def new_run_dir(pkg, name):
    path = os.path.join(pkg, "results", name)
    if os.path.exists(path):
        raise SystemExit(f"refusing to overwrite existing results: {path}")
    os.makedirs(os.path.join(path, "receipts"))
    return path


def clean_env():
    return {"PATH": "/usr/bin:/bin", "HOME": os.environ.get("HOME", "/tmp"), "LANG": "C", "PYTHONHASHSEED": "0"}


def verify(sigma):
    sigma = np.asarray(sigma, dtype=np.int64)
    n = sigma.size
    L = circulant(sigma)
    f = shift_correlation(sigma)
    a = near_pp_target(n)
    i3 = imbalance3(L)
    return {
        "is_permutation": bool(np.array_equal(np.sort(sigma), np.arange(n))),
        "latin": is_latin(L),
        "imbalance3_full_square": i3,
        "bound3": bound3(n),
        "naive3": naive3(n),
        "attains_bound": i3 == bound3(n),
        "above_naive": i3 > naive3(n),
        "shifts_at_a_plus_2": int((f[1:] == a + 2).sum()),
        "predicted_shifts_at_a_plus_2": (n - 1) // 3,
        "f_symmetric": bool(all(f[d] == f[n - d] for d in range(1, n))),
        "half_shift_at_a_plus_2": bool(f[n // 2] == a + 2) if n % 2 == 0 else None,
        "imbalance3_without_inverse": imbalance3(circulant_without_inverse(sigma)),
    }


def search_call(run_dir, n, seed, arm, moves, timeout, t0=2.0, t1=0.05, restarts=1):
    receipt = os.path.join(run_dir, "receipts", f"n{n:03d}-{arm}-s{seed}.json.gz")
    cmd = [PY, WORKER, "--n", str(n), "--seed", str(seed), "--arm", arm, "--moves", str(moves), "--t0", str(t0), "--t1", str(t1),
           "--restarts", str(restarts)]
    rec = integrity.run_with_receipt(cmd, receipt, cwd=PKG, timeout=timeout, env=clean_env(), inputs=[WORKER, os.path.join(PKG, "src", "sbls.py")])
    row = {"n": n, "arm": arm, "seed": seed, "budget": moves, "restarts_allowed": restarts, "returncode": rec["returncode"], "timed_out": rec["timed_out"],
           "seconds": rec["seconds"], "receipt": os.path.relpath(receipt, PKG)}
    if rec["returncode"] == 0 and rec["stdout"].strip():
        out = json.loads(rec["stdout"].strip().splitlines()[-1])
        row.update(final_cost=out["final_cost"], moves_used=out["moves_used"], found=out["final_cost"] == 0, sigma=out["sigma"])
        if row["found"]:
            row["verification"] = verify(out["sigma"])
    else:
        row["found"] = False
    integrity.append_progress(os.path.join(run_dir, "progress.jsonl"), row)
    return row

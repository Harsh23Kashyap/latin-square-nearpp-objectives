"""Clean rerun of the sealed extension into results/rerun-1/.

Same locked venv (environment/.venv, no rebuild) and the sealed worker, called with the cohort and
schedule written in PROTOCOL.md, not with the commands stored in the first run's receipts. Each call
gets fresh empty bytecode and numba cache directories, so nothing compiled during the first run is
reused. Calls run four at a time; seeds fix every random stream, so order of execution does not matter.
"""
import concurrent.futures as cf
import json
import os
import shutil
import sys
import tempfile

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit"))
from prt import integrity  # noqa: E402

PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
WORKER = os.path.join(PKG, "scripts", "sa_worker.py")
OUT = os.path.join(PKG, "results", "rerun-1")
ORDERS = [31, 34, 37, 40]
SEEDS = [10, 11, 12, 13, 14, 15]
ARMS = ["nearpp", "imbalance"]
MOVES, T0, T1, PASSES, TIMEOUT = 2_000_000, 2.0, 0.05, 15, 900


def call(n, seed, arm):
    scratch = tempfile.mkdtemp(prefix="study012-rerun-")
    env = {"PATH": "/usr/bin:/bin", "HOME": os.environ.get("HOME", "/tmp"), "LANG": "C", "PYTHONHASHSEED": "0",
           "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPYCACHEPREFIX": os.path.join(scratch, "pyc"),
           "NUMBA_CACHE_DIR": os.path.join(scratch, "numba")}
    cmd = [PY, WORKER, "--n", str(n), "--seed", str(seed), "--arm", arm, "--moves", str(MOVES),
           "--t0", str(T0), "--t1", str(T1), "--restarts", str(PASSES)]
    receipt = os.path.join(OUT, "receipts", f"n{n:03d}-{arm}-s{seed}.json.gz")
    try:
        rec = integrity.run_with_receipt(cmd, receipt, cwd=PKG, timeout=TIMEOUT, env=env,
                                         inputs=[WORKER, os.path.join(PKG, "src", "sbls.py")])
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    row = {"n": n, "arm": arm, "seed": seed, "returncode": rec["returncode"], "timed_out": rec["timed_out"],
           "seconds": rec["seconds"], "receipt": os.path.relpath(receipt, PKG)}
    if rec["returncode"] == 0 and rec["stdout"].strip():
        out = json.loads(rec["stdout"].strip().splitlines()[-1])
        row.update({k: out[k] for k in ("passes_used", "moves_used", "final_cost", "sigma")})
    return row


def main():
    changed = integrity.check_seal(PKG)
    if changed:
        raise SystemExit("refusing to rerun: sealed files changed: " + ", ".join(changed))
    os.makedirs(os.path.join(OUT, "receipts"))
    jobs = [(n, s, a) for n in ORDERS for s in SEEDS for a in ARMS]
    with cf.ThreadPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(lambda j: call(*j), jobs))
    for row in rows:
        integrity.append_progress(os.path.join(OUT, "progress.jsonl"), row)
    print(json.dumps({"calls": len(rows), "returncode_0": sum(r["returncode"] == 0 for r in rows),
                      "timed_out": sum(bool(r["timed_out"]) for r in rows)}))


if __name__ == "__main__":
    main()

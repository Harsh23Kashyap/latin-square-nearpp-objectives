# BASELINE_FIDELITY: near-perfect permutation search (arXiv 2603.08322v2)

Sections Reported, Ours and Tolerance were written on 2026-12-01 before the baseline ran. Verdict was added after the run.

## Reported

- Section 4, order-4 check (log excerpt in the Zenodo supplement): over all 576 Latin squares of order 4 the minimum imbalance is 16/3, against the naive bound n(n-1)/6 = 2.
- Theorem 3 and Proposition 5: for n mod 3 = 1, every Latin square has I >= 4n(n-1)/9, and a near-perfect permutation (near-PP) gives a circulant square with I = 4n(n-1)/9 exactly.
- Table 1: simulated annealing found a near-PP for every n in 4, 7, ..., 52 (17 orders), each giving I* = 4n(n-1)/9. The paper's search settings and permutations are not released, so no released output can be replayed; this baseline re-finds certificates instead.

## Ours

- Reimplementation (mode R2) in Python 3.13 with numba 0.68.1 (`src/sbls.py`), environment in `environment/` (uv.lock).
- Development slice only: orders 4, 7, 10, 13, 16, 19, 22, 25, 28 (9 of the 17 Table 1 orders, the ones with Table 1 times of 2 s or less). Orders 31 to 52 are not run in the baseline.
- Search: one simulated annealing pass per call, swap moves, geometric cooling from T = 2.0 to T = 0.05 over a budget of 2,000,000 moves, objective = summed distance of f_sigma(delta) from {a, a+2} (arm `nearpp`), seeds 0, 1 and 2. The paper does not give its objective, moves or schedule, so these are our choices.
- The same calls are repeated with the imbalance objective (arm `imbalance`) for the discriminating-power check; that arm is not part of the paper.
- Verification is separate from the search: the runner builds the full circulant square L[i][j] = (i + sigma^{-1}(j)) mod n, checks it is Latin, and computes 3I from row positions on the full square in exact integers, without using f_sigma.
- Search times are recorded in receipts but are not compared with Table 1.

## Tolerance

- Exact match, no numerical tolerance: the order-4 minimum must be 3I = 16 over exactly 576 squares; every certificate must give 3I = 4n(n-1)/3 exactly on the full square.
- Ordering: at every development order the found imbalance must be strictly above the naive bound and equal to the Theorem 3 bound.
- Coverage: a near-PP must be found for all 9 development orders by at least 1 of 3 seeds of arm `nearpp`. A miss at any order is a discrepancy to record, not a refutation, because the paper's search settings are unknown.

## Verdict

Within tolerance on every item (actual local execution, 2026-12-01; log `results/baseline-run.log`, per-call receipts in `results/baseline/receipts/` (54 files), progress in `results/baseline/progress.jsonl`, summary in `results/baseline/summary.json`).

- Order 4: 576 squares, minimum 3I = 16 (I = 16/3), naive bound 3I = 6 (I = 2). 288 of 576 squares sit at the minimum and the other 288 at 3I = 32; no other value occurs.
- Coverage: a near-PP was found at all 9 development orders by arm `nearpp` (26 of 27 calls; the miss was order 28, seed 1, at the full 2,000,000 moves) and by arm `imbalance` (27 of 27 calls).
- Exactness and ordering: all 53 certificates give a Latin circulant square with 3I = 4n(n-1)/3 on the full square, strictly above the naive bound. Each has exactly (n-1)/3 shifts at a + 2, a symmetric f_sigma, and f_sigma(n/2) = a + 2 at the even orders.
- The sigma versus sigma inverse point: the square built with sigma in place of sigma inverse has the imbalance of sigma inverse (unit test); for the certificates it is recorded per call as `imbalance3_without_inverse`, and 47 of the 53 certificates give a different imbalance when built that way.
- Orders 31 to 52 of Table 1 were not run in the baseline (unrun). Times are not compared with Table 1.

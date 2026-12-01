# Findings

Paper: arXiv 2603.08322v2, "Agentic Neurosymbolic Collaboration for Mathematical Discovery: A Case Study in Combinatorial Design" (NeSy 2026), with Bart Selman (Cornell) as an author. The paper's search code is not released, so the search here is our reimplementation (mode R2). All runs below were local CPU runs on 2026-12-01. Labels in parentheses are the package's evidence labels.

## Primary result: inconclusive

The question, sealed in PROTOCOL.md before any evaluation call ran (locally frozen): does the paper's exact near-PP objective reach a certificate in fewer annealing moves than the plain imbalance objective? The hypothesis H was that the imbalance objective needs no more moves than the near-PP objective.

- Cohort: 24 held-out seed pairs, orders 31, 34, 37 and 40 with seeds 10 to 15, so 48 calls, 24 per arm. No development order or seed is in it.
- Endpoint: the mean over the 4 orders of the per-order mean log10(moves_imbalance / moves_nearpp) was 0.207, with a 95% t interval of -0.251 to 0.664 (df 20, pooled within-order SD 1.074) (actual local execution).
- Label: inconclusive. The upper limit, 0.664, is above +0.301, so H is not supported. The lower limit, -0.251, is below 0, so H is not refuted.
- Precision floor missed: the half-width was 0.458 against a planned 0.301 (log10 2) or less. The cohort was sized from a development SD of 0.639 over 21 pairs at orders 10 to 28. The held-out SD was 1.074.
- The sign of 0.207 is not a finding. The development estimate, -0.16 over those 21 pairs, pointed the other way.

With one annealing search on held-out orders 31 to 40, the near-PP target and the plain imbalance target could not be told apart on moves to a certificate. This study does not show that the parity insight sped up the search rather than only certifying that the value was optimal.

## Control beside it

The control arm is the paper's own target, near-PP (f_sigma(d) in {a, a + 2} for every shift). It used the same moves, schedule, passes, cap, seeds, starting permutations and stop rule as the imbalance arm, and both arms knew the target value and stopped on it.

| Measure (actual local execution) | near-PP (control) | imbalance |
|---|---|---|
| Calls with a verified certificate | 19 of 24 | 14 of 24 |
| Calls censored at the 30,000,000-move cap | 5 of 24 | 10 of 24 |
| Certificates at orders 31, 34, 37, 40 (6 calls each) | 6, 6, 6, 1 | 6, 5, 3, 0 |
| Mean passes used, 15 allowed | 5.2 | 7.7 |
| Median seconds per call (recorded only) | 4.8 | 11.7 |
| Worker errors or timeouts | 0 of 24 | 0 of 24 |

- Discordant pairs: in 5 of 24 pairs one arm found a certificate and the other did not, and in all 5 it was the near-PP arm that found it. The protocol requires at least 6 discordant pairs before testing hit rates (an exact two-sided sign test gives p = 0.031 at 6 of 6), so the hit rates carry no test.
- Per-order mean log10 ratios: 0.308 at order 31, 0.260 at 34, 0.165 at 37 and 0.094 at 40, 6 pairs each.
- Seconds per call are not compared with the paper's Table 1, which comes from the paper's unreleased code on an i7-1260P.

## Checks on the result

- Certificates: 33 of 33 (19 near-PP, 14 imbalance) pass the full-square check, which rebuilds L[i][j] = (i + sigma^{-1}(j)) mod n and computes the imbalance in exact integers without f_sigma. All 33 also pass the mechanism check in PROTOCOL.md: (n - 1)/3 shifts at a + 2, a symmetric f_sigma, and f(n/2) = a + 2 at orders 34 and 40 (actual local execution).
- Validator: validate/validate_extension.py imports none of the producer modules. Working from the 48 receipts, PROTOCOL.md and the paper's Eq. 1, Definition 4 and Proposition 5, it passed 15 of 15 checks and rejected 10 of 10 planted corruptions (separately implemented local validation; results/extension-validation.json).
- Clean rerun: all 48 calls ran again into results/rerun-1/ in the same environment (Python 3.13.14, numpy 2.2.6, numba 0.68.1) with empty bytecode and numba caches. passes_used, moves_used, sigma and final_cost were identical for 48 of 48 calls, and so were the endpoint, the interval and the label (clean rerun; results/rerun.json, matched true, 0 differences). The rerun shows the run is repeatable. It does not change the inconclusive label.

## Baseline against the paper

- Order 4: over all 576 Latin squares, the minimum imbalance was 16/3, as the paper reports, and 288 of 576 squares sit at the minimum (actual local execution).
- Table 1 orders 4 to 28 (9 of the paper's 17 orders, development seeds 0 to 2): 53 of 54 search calls found a near-PP, and all 53 certificates give I = 4n(n-1)/9 exactly on the full square. BASELINE_FIDELITY.md records this as within tolerance (actual local execution).
- Outside the protocol: 33 of 33 evaluation certificates and 47 of 53 baseline certificates give a different imbalance when the square is built with sigma in place of sigma inverse. A checker that uses sigma would report a different value for those squares (actual local execution).

## What failed

- The precision floor, as above: half-width 0.458 against at most 0.301, because the held-out SD (1.074) was larger than the development SD (0.639) used to size 24 pairs.
- Censoring: 15 of 48 calls hit the 30,000,000-move cap. At order 40, 11 of 12 calls were censored and 5 of 6 pairs had both arms at the cap, which gives ratios of exactly 0 and pulls the order-40 mean (0.094) toward 0. PROTOCOL.md anticipated this.
- The hit-rate comparison: 5 discordant pairs, under the 6-pair floor, so no test.
- In development, the first design (did an order get a near-PP or not) had 0 discordant orders of 9, so it could not separate the objectives. The sealed design uses paired move counts instead.
- No run or check failed: 48 of 48 calls exited with code 0, no certificate failed a check, the seal check passed before and after the run, and no amendment was needed.

## Limits

- One annealing implementation with our own schedule: up to 15 passes of 2,000,000 swap moves, geometric cooling from T = 2.0 to T = 0.05, a cap of 30,000,000 moves per call. The paper does not report its search settings, so the result describes this search on orders 31 to 40, not the paper's search, orders above 40, or existence beyond 52 (locally frozen; PROTOCOL.md, Validation scope).
- 4 orders with 6 seeds each. A different schedule or a larger cohort could separate the two objectives.
- This does not contradict the paper. The paper reports no comparison of the two objectives by moves, and this comparison is inconclusive, so LOCAL_STATUS.json sets sensitive_finding to false.
- Reading stopped at two candidate papers (the two-paper rule). The chosen paper was read in full, 12 of 12 pages, and whether other work already compares these two objectives was not searched.

## Unrun

- Table 1 orders 43 to 52 under either objective, and orders 31 to 40 with seeds outside 10 to 15 (unrun). PROTOCOL.md gives no command for these. They would need an AMENDMENT-1.md file and a new run directory, since results/extension/ and results/rerun-1/ are write-once.
- A larger cohort that could meet the precision floor (unrun). No command was written for it.
- An existence search beyond n = 52 (unrun). The development fit puts the median near-PP call at about 1.4 x 10^9 moves at n = 55 (results/dev-power.json, extrapolated_median_moves_nearpp), so it was dropped.
- The Lean proof build (unrun; lake is not installed on this machine): `cd <workspace>/toolkit && python3 -m prt heavy -- sh -c 'cd <workspace>/cache/study-012-papers/zenodo-imbalance-proof/imbalance-proof && lake exe cache get && lake build'`
- The paper's LLM agent sessions and the paper's own search code (unrun; the search code is not released).

# PROTOCOL: does the parity target change search effort for near-perfect permutations?

## Status at registration

UNRUN; locally frozen on 2026-12-01 by `python3 -m prt seal` (results/freeze.json). The baseline and the development slice (orders 4 to 28, seeds 0 to 2) ran before the seal; the evaluation cohort below had not been run or inspected (results/exposure-ledger.md).

## Question

The paper (arXiv 2603.08322v2) credits the parity insight with turning "find small imbalance" into the exact near-PP target that the annealing search then met for orders up to 52. For circulant squares the two targets have the same minimizers. Does the exact near-PP objective reach a certificate in fewer annealing moves than the plain imbalance objective?

## Hypothesis

H: the imbalance objective needs no more moves than the near-PP objective. Development estimate: mean log10 ratio (imbalance over near-PP) = -0.16 over 21 seed pairs at orders 10 to 28, SD 0.639 (results/dev-power.json). Mechanism: both costs are zero exactly at near-PPs (equality case of Theorem 3); in units of x = (f - a)/2 the imbalance objective weights a shortfall below a by 2 and an excess above a + 2 by 1, the near-PP objective weights both by 1.

## Data

Generated only: seeded random starting permutations of orders 31, 34, 37 and 40. No external data, no released outputs to replay.

## Evaluation cohort

Rule fixed now: orders 31, 34, 37, 40 (the next four Table 1 orders above the development slice) crossed with seeds 10, 11, 12, 13, 14, 15, giving 24 seed pairs. Both arms of a pair start from the same permutation and the same random stream. Size: 24 is the smallest balanced design over the four orders whose 95% interval half-width, at the development SD and t(20) = 2.086, is at most log10 2 = 0.301 (24 pairs give 0.272; 20 pairs would give 0.303). The development slice (orders 4 to 28, seeds 0 to 2) is not reused.

## Methods

`scripts/run_extension.py` checks the seal, refuses to overwrite `results/extension/`, and runs 48 calls of `scripts/sa_worker.py` (order x seed x arm), each with one gzip receipt. A call is up to 15 annealing passes of 2,000,000 swap moves, geometric cooling from T = 2.0 to T = 0.05 per pass, pass r seeded with seed + 1000 r, stopping at cost 0; the call's moves are summed over passes (cap 30,000,000). Code: `src/sbls.py`, `src/runner.py`. The runner verifies each certificate on the full circulant square L[i][j] = (i + sigma^{-1}(j)) mod n in exact integers, without f_sigma.

Mechanism check: every certificate from either arm must have exactly (n - 1)/3 shifts at a + 2, a symmetric f_sigma (f(d) = f(n - d)), and f(n/2) = a + 2 at orders 34 and 40, as the fixed sum (Lemma 1) and the symmetry force.

## Control

Arm `nearpp`, the paper's target (f_sigma(d) in {a, a + 2} for every shift), with the same moves, schedule, passes, cap, seeds, starting permutations and stop rule as arm `imbalance`. Both arms know the target value and stop on it.

## Primary endpoint

Mean over the four orders of the per-order mean of log10(moves_imbalance / moves_nearpp), with a 95% t interval. Numerical target: H is supported if the upper limit is below +0.301 (the imbalance objective is not more than 2 times slower); H is refuted if the lower limit is above 0 and the interval is not inside plus or minus 0.301.

## Analysis plan

- Independent unit: the seed pair (order, seed); 24 pairs.
- Clustering: by order, handled with order fixed effects: per-order means, pooled within-order SD, df = 24 - 4 = 20.
- Minimum detectable effect: at SD 0.639 and 24 pairs, about 0.38 in log10 (a 2.4 times ratio) at 80% power, two-sided alpha 0.05.
- Equivalence margin for a tie: plus or minus log10 2 = 0.301; an interval inside it is a tie, checked before the directional labels.
- Labels in `analyse()`: tie; "imbalance objective faster" if the upper limit is below 0; "near-PP objective faster" if the lower limit is above 0; otherwise inconclusive.
- Censoring: a call without a hit counts at the cap of 30,000,000 moves, which pulls ratios toward 0; the number of censored calls per arm is reported.
- Discordant-pair floor: claims about hit rates (one arm hits, the other does not) need at least 6 discordant pairs (exact two-sided sign test p = 0.031 at 6 of 6); below that, hit rates are reported without a test.
- Inconclusive: the interval straddles 0 and is not inside the margin, or the half-width exceeds 0.301 (`precision_floor_met` false).
- Seeds: 10 to 15, fixed above.

## Secondary measures

Per-arm hit counts out of 24 calls, passes used, discordant pairs, orders with at least one verified certificate, mechanism-check counts, and seconds per call (recorded, never compared with Table 1).

## Costs

CPU only, under `prt heavy`. Expected about 6 to 7 minutes for 48 calls from the development fit; worst case about 47 minutes if every call reaches its cap. Disk: under 5 MB of receipts. No paid service.

## Rerun tolerance

Exact: with the sealed code, environment and seeds, a rerun must reproduce moves_used, passes_used and sigma for all 48 calls, and therefore the same interval and label. Any difference is reported as a rerun failure, not averaged.

## Failure handling

- Seal missing or changed: the runner refuses to start.
- `results/extension/` already present: the runner refuses to overwrite it; a new attempt goes to a new directory with an AMENDMENT-<n>.md that states why.
- A worker error or timeout (900 s): kept in progress.jsonl with its receipt and counted as censored at the cap.
- A certificate failing the full-square check or the mechanism check: the study stops and reports a bug; the move ratios are not reported as a finding.

## Validation scope

One annealing implementation with our schedule, which the paper does not report; four orders from 31 to 40. A result says how the two objectives compare for this search, not for the paper's search, and nothing about orders above 40 or about existence beyond 52.

## Unrun

- The extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- Table 1 orders 43 to 52 under either objective, and orders 31 to 40 outside this cohort's seeds.
- Existence search beyond n = 52, the Lean build (`lake exe cache get` then `lake build`), and the LLM agent sessions.

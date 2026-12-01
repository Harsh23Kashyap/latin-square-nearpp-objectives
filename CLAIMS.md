# Claims

Every sentence and number meant for the site or the email, with its evidence label and source. The machine-readable copy is claims.json; the two lists match claim for claim. Paths are relative to this package.

## Primary result

- C1 (actual local execution): On 24 held-out seed pairs (orders 31, 34, 37 and 40, seeds 10 to 15), the mean log10 ratio of annealing moves, imbalance objective over near-PP objective, was 0.207 with a 95% interval of -0.251 to 0.664, so the comparison is inconclusive. Evidence: results/extension/analysis.json (mean_log10_ratio, ci95, verdict).
- C2 (actual local execution): The interval's half-width was 0.458, above the planned precision floor of 0.301 (log10 2), because the pooled within-order SD was 1.074 against 0.639 in development. Evidence: results/extension/analysis.json (half_width, pooled_sd, precision_floor_met), results/dev-power.json (sd_log10_ratio), PROTOCOL.md.
- C3 (locally frozen): The hypothesis, sealed before the run, was that the imbalance objective needs no more annealing moves than the paper's near-PP objective; the interval neither supports nor refutes it. Evidence: PROTOCOL.md, results/freeze.json, results/extension/analysis.json (verdict).

## Control and secondary measures

- C4 (actual local execution): The near-PP objective, the paper's target and our control, reached a verified certificate in 19 of 24 calls, and the imbalance objective in 14 of 24. Evidence: results/extension-secondary.json (arms/nearpp/hits, arms/imbalance/hits).
- C5 (actual local execution): All 5 discordant pairs had the near-PP arm hitting and the imbalance arm not, below the protocol's 6-pair floor, so the hit rates carry no test. Evidence: results/extension/analysis.json (discordant_pairs, discordant_favouring_nearpp), PROTOCOL.md.
- C6 (actual local execution): 15 of 48 calls reached the 30,000,000-move cap (5 of 24 near-PP, 10 of 24 imbalance); at order 40, 5 of 6 pairs had both arms at the cap, which pulls that order's mean toward 0. Evidence: results/extension-secondary.json (censored_at_cap per arm), results/extension/analysis.json (pairs).
- C7 (actual local execution): The per-order mean log10 ratios were 0.308 at order 31, 0.260 at 34, 0.165 at 37 and 0.094 at 40, with 6 pairs per order. Evidence: results/extension-secondary.json (per_order_mean_log10_ratio).
- C8 (actual local execution): Mean passes used were 5.2 of 15 allowed for the near-PP arm and 7.7 for the imbalance arm; median seconds per call were 4.8 and 11.7, recorded only and not compared with the paper's Table 1. Evidence: results/extension-secondary.json (passes_used/mean, seconds_per_call/median per arm).
- C9 (actual local execution): All 33 of 33 certificates passed the full-square imbalance check and the mechanism check, and 0 of 48 calls had a worker error or timeout. Evidence: results/extension/analysis.json (certificates_failing_check, mechanism_check_failures), results/extension-secondary.json (worker_errors_or_timeouts per arm).

## Checks on the result

- C10 (separately implemented local validation): A validator written separately from the search code passed 15 of 15 checks and rejected 10 of 10 planted corruptions. Evidence: results/extension-validation.json (checks, corruption_tests).
- C11 (clean rerun): A clean rerun reproduced passes_used, moves_used, sigma and final_cost exactly for 48 of 48 calls, with the same interval and label. Evidence: results/rerun.json (matched, calls_compared, recomputed).

## Baseline against the paper

- C12 (actual local execution): Over all 576 Latin squares of order 4, the minimum imbalance was 16/3, as the paper reports, with 288 of 576 squares at the minimum. Evidence: results/baseline/summary.json (order4), BASELINE_FIDELITY.md.
- C13 (actual local execution): For Table 1 orders 4 to 28 (9 of the paper's 17 orders), 53 of 54 search calls found a near-PP, and all 53 certificates gave imbalance 4n(n-1)/9 exactly on the full square. Evidence: results/baseline/summary.json (per_order), results/dev-power.json (calls_found), BASELINE_FIDELITY.md.
- C14 (actual local execution): Outside the protocol, 33 of 33 evaluation certificates and 47 of 53 baseline certificates give a different imbalance when the square is built with sigma in place of sigma inverse. Evidence: results/extension-secondary.json (extra_not_in_protocol), BASELINE_FIDELITY.md.

## Limits, unrun work and the takeaway

- C15 (locally frozen): The comparison uses one annealing implementation with our own schedule, because the paper does not report its search settings and its search code is not released, so it describes this search on orders 31 to 40, not the paper's search, larger orders or existence beyond 52. Evidence: PROTOCOL.md (Validation scope), BASELINE_FIDELITY.md, results/freeze.json.
- C16 (unrun): Not run: Table 1 orders 43 to 52, an existence search beyond n = 52, a larger cohort that could meet the precision floor, the Lean proof build and the paper's LLM agent sessions. Evidence: PROTOCOL.md (Unrun), results/dev-power.json (extrapolated_median_moves_nearpp), LOCAL_STATUS.json.
- C17 (actual local execution): With one annealing search on held-out orders 31 to 40, the near-PP target and the plain imbalance target could not be told apart on moves to a certificate, so this study does not show that the parity insight sped up the search rather than only certifying that the value was optimal. Evidence: results/extension/analysis.json (verdict, ci95), SUBSTANCE.md.

## Sensitive-finding check

The result does not contradict the paper. The paper reports no comparison of search objectives by moves, and this comparison is inconclusive, so LOCAL_STATUS.json sets sensitive_finding to false.

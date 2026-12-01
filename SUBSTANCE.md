# Substance

## What an expert learns

With one annealing search on held-out orders 31 to 40 (24 seed pairs), the paper's exact near-PP target and the plain imbalance target could not be told apart on moves to a certificate (mean log10 ratio 0.207, 95% interval -0.251 to 0.664), so this study does not show that the parity insight sped up the search rather than only certifying that the value was optimal.

## Strongest objection

The test is too imprecise and too censored to say much. The pooled within-order SD was 1.074 against 0.639 in development, so the half-width was 0.458 instead of the planned 0.301 or less. At order 40, 5 of 6 pairs hit the 30,000,000-move cap in both arms and add ratios of exactly 0. The one visible signal, 5 of 5 discordant pairs favouring the near-PP target, is under the protocol's 6-pair floor and was not tested. The schedule is also ours, since the paper does not report its search settings, so a different schedule could separate the two objectives.

## Auditor verdict

Accept, as a modest lesson. The paper reports no comparison of search objectives by moves and does not release its search code, so whether the exact near-PP target also helps the search was open. This study shows that one annealing search on orders 31 to 40 cannot tell the two targets apart at its precision, and it says that wherever the result appears, the email included.

What the lesson rests on holds up. All 17 claims trace to their result files and appear word for word on the built site. The order 4 result (288 of 576 squares at 16/3), the 53 of 54 baseline certificates and the per-order means were read back from the saved results, and the 47 of 53 sigma inverse count was recomputed from the 54 baseline receipts with the package's own square builder. The separately written validator passed 15 of 15 checks and rejected 10 of 10 planted corruptions, and the clean rerun matched 48 of 48 calls.

The objection above stands and limits the result: the half-width was 0.458 against a floor of 0.301, 15 of 48 calls stopped at the move cap, and the 5 of 5 discordant pairs sit under the 6-pair floor. A larger cohort, listed as not run, is the step that could turn the hit-rate signal into a tested finding.

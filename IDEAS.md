# IDEAS

## Candidates

1. Objective comparison (chosen): annealing with the circulant imbalance objective versus the near-PP objective, same moves, schedule, budget, seeds and stop rule, on held-out orders 31, 34, 37 and 40. Tests whether the parity insight changes search effort or only certifies optimality.
2. Existence beyond n = 52 (the paper's logged question): search orders 55, 58, ..., 100. Dropped at this scale: the development fit puts the median at about 1.4 x 10^9 moves per call at n = 55, roughly an hour per call at the measured rate, and a miss would not show nonexistence.
3. Exhaustive near-PP counts at n = 7 and n = 10 (10! = 3,628,800 permutations) to measure how rare near-PPs are. Cheap, but descriptive only.
4. Non-circulant optima at order 4: of the 288 squares at I = 16/3, count those that are not circulant up to row order. Small and exact, but says little about larger orders.
5. The 672 perfect permutations at n = 12 under two counting conventions (all permutations, or up to shift and reflection). Needs 12! = 479,001,600 evaluations; left out at quick depth.

## Novelty check

Not searched (quick depth). Closest paper met in the reading: the chosen paper itself (Section 3, where annealing before the parity insight reached 69.3 at n = 13), and among its citations Voboril, Ramaswamy and Szeider (CP 2025), "Balancing latin rectangles with LLM-generated streamliners".

## Chosen hypothesis

H: on orders 31, 34, 37 and 40, annealing with the imbalance objective reaches a near-PP in no more moves than annealing with the near-PP objective. Development estimate (orders 10 to 28, 21 seed pairs): mean log10 ratio (imbalance over near-PP) = -0.16, SD 0.639.

Mechanism: both objectives are zero exactly at near-PPs, because the per-shift bound |6x - 2| >= 2 + 2x of Theorem 3 holds with equality only at x in {0, 1}. They differ only in weight: in units of x = (f - a)/2, the imbalance objective charges a shortfall below a twice as much as an excess above a + 2 (weights 2 and 1), while the near-PP objective charges both with weight 1.

Outcomes that can be told apart (95% interval of the mean log10 ratio, margin log10 2 = 0.301): inside plus or minus 0.301 is a tie, so the insight's value lies in certification rather than search; entirely below 0 and not a tie means the imbalance objective is faster; entirely above 0 and not a tie means the near-PP target speeds the search, against H; anything else is inconclusive.

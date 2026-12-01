# GAP: arXiv 2603.08322v2 (Xia, Gomes, Selman, Szeider; NeSy 2026)

## Demonstrated

- Theorem 3: every Latin square of order n with n mod 3 = 1 has imbalance I >= 4n(n-1)/9. Shown by a paper proof and a Lean 4 proof (343-line `Basic.lean` in the Zenodo archive; read, not built here).
- Order 4: all 576 Latin squares enumerated; minimum I = 16/3 against the naive bound n(n-1)/6 = 2 (log excerpt).
- Proposition 5 and Theorem 6: a near-perfect permutation (near-PP) gives a circulant square at the bound, and simulated annealing found a near-PP for each of the 17 orders 4, 7, ..., 52 (Table 1). The search settings and the permutations are not released.
- Process claims (agent, symbolic tools, human pivot) rest on one case study, reconstructed from logs; there is no experiment with a component removed.

## Reproducible here

- Done (actual local execution, 2026-12-01): the order-4 check gives 576 squares, minimum 3I = 16 (I = 16/3), 288 of 576 at the minimum and the other 288 at I = 32/3. Table 1 orders 4 to 28 (9 of 17) re-found: 53 of 54 search calls hit a near-PP (the miss: order 28, seed 1, near-PP objective, 2,000,000 moves), and every certificate gives 3I = 4n(n-1)/3 exactly on the full square.
- Possible here but not run: Table 1 orders 31 to 52; at the development scaling (moves to a hit grow by about 10 times per 7 orders) order 52 would need about 5 x 10^8 moves per call.
- Not reproducible here: the LLM agent sessions (paid models), the Lean build (Lean toolchain plus Mathlib), and the Table 1 times (different code and machine).

## Weakness

- The paper credits the parity insight for the computational extension. By the equality case of Theorem 3, the circulant square's imbalance and the near-PP target have the same minimizers (our derivation, checked in `tests/test_sbls.py` on 50 random permutations of order 13), and the pre-parity annealing value at n = 13 (69.3) already equals the bound 208/3. Whether the insight changed search effort, or only told the authors the value was optimal, is not tested in the paper.
- Search settings are unreported and the permutations are unreleased, so Table 1 can be re-found but not checked entry by entry.
- Existence is shown only up to n = 52; the logged question "how far? n=100? 1000?" is open.

## Prior work

From the paper's bibliography only (quick depth, no new search): Diaz, Le Bras and Gomes (2017), "In search of balance: The challenge of generating balanced latin rectangles", the source of Eq. 1; LeBras, Gomes and Selman (AAAI 2012), "From streamlined combinatorial search to efficient constructive procedures"; Ramaswamy and Szeider (CP 2023), "Proven optimally-balanced latin rectangles with SAT"; Voboril, Ramaswamy and Szeider (CP 2025), "Balancing latin rectangles with LLM-generated streamliners". None of these, as cited, compares search objectives for near-PPs; that is a statement about the citations, not a literature search.

## Outcomes

- Useful: a clear answer, on orders the development work never touched, to whether the imbalance objective needs more, the same, or fewer annealing moves than the near-PP objective to reach a certificate.
- Tie: the 95% interval of the mean log10 move ratio lies inside plus or minus log10 2, so the two objectives differ by less than 2 times.
- Failure: any certificate that fails the full-square check (a bug, which stops the study), or an interval wider than the precision floor.

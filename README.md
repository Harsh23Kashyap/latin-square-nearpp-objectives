# Near-PP versus imbalance objectives for balanced Latin squares

[Study website](https://harsh23kashyap.github.io/latin-square-nearpp-objectives/)

An independent study of "Agentic Neurosymbolic Collaboration for Mathematical Discovery: A Case Study in Combinatorial Design" (Hai Xia, Carla P. Gomes, Bart Selman, Stefan Szeider; arXiv 2603.08322v2, NeSy 2026). The paper proves that every Latin square of order n with n mod 3 = 1 has imbalance at least 4n(n-1)/9, and shows the bound is tight for the 17 orders 4 to 52 by finding near-perfect permutations (near-PPs) with simulated annealing. Its search code is not released, so the search here is our reimplementation. All runs are local CPU runs from 2026-12-01.

## The question

Does the paper's exact near-PP target reach a certificate in fewer annealing moves than the plain imbalance target? The hypothesis, sealed in PROTOCOL.md before any evaluation call (locally frozen), was that the imbalance objective needs no more moves than the near-PP objective.

## The finding

- Primary result (actual local execution): on 24 held-out seed pairs (orders 31, 34, 37 and 40, seeds 10 to 15), the mean log10 ratio of annealing moves, imbalance objective over near-PP objective, was 0.207 with a 95% interval of -0.251 to 0.664, so the comparison is inconclusive.
- Missed target: the interval's half-width was 0.458, above the planned precision floor of 0.301 (log10 2), because the pooled within-order SD was 1.074 against 0.639 in development.
- Control beside it: the near-PP objective, the paper's target and our control, reached a verified certificate in 19 of 24 calls, and the imbalance objective in 14 of 24. All 5 discordant pairs favour near-PP, under the protocol's 6-pair floor, so the hit rates carry no test.
- Censoring: 15 of 48 calls reached the 30,000,000-move cap (5 of 24 near-PP, 10 of 24 imbalance); at order 40, 5 of 6 pairs had both arms at the cap.

FINDINGS.md has the full account. CLAIMS.md and claims.json list every claim with its evidence label and source file.

## What was reproduced, extended and built

- Reproduced (actual local execution): over all 576 Latin squares of order 4, the minimum imbalance was 16/3, as the paper reports, with 288 of 576 at the minimum. For Table 1 orders 4 to 28 (9 of the paper's 17 orders), 53 of 54 search calls found a near-PP, and all 53 certificates gave imbalance 4n(n-1)/9 exactly on the full square.
- Extended and measured: the sealed objective comparison above, on orders the development work never touched.
- Checked: 33 of 33 certificates pass a full-square check that rebuilds L[i][j] = (i + sigma^{-1}(j)) mod n in exact integers. A validator written separately from the search code passed 15 of 15 checks and rejected 10 of 10 planted corruptions (separately implemented local validation). A clean rerun reproduced passes_used, moves_used, sigma and final_cost for 48 of 48 calls (clean rerun).
- The site (website/) shows the question, the result with its control, the 24 paired ratios by order with the interval, and a pair viewer: pick a seed pair, see both arms from their receipts, build the square with sigma inverse or with sigma, and export the pair with its provenance (locally QA checked).

## How to run

Python 3.13 and uv 0.11 or later. The site needs Node ^20.19.0 or >=22.12.0 (Vite 7's stated range); it was built here with Node 24.18.0.

```
cd environment && uv sync --python 3.13 --frozen && cd ..
environment/.venv/bin/python -m pytest -q tests
```

Validator on the saved run (writes its report to a temporary folder, since results/ files are write-once):

```
python3 -B -c "import os, sys, tempfile; sys.path.insert(0, 'validate'); import validate_extension as v; sys.exit(v.main(os.path.join(tempfile.mkdtemp(), 'validation.json')))"
```

Runs: `scripts/run_baseline.py` (development slice) and `scripts/run_extension.py` (sealed comparison, about 10 minutes on a laptop CPU) with `environment/.venv/bin/python`. Both write their result folders once and refuse to overwrite them, so a new extension run starts from a fresh copy of this folder. The clean rerun used `validate/rerun_extension.py` and `validate/compare_rerun.py`.

Site:

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

`npm run preview` serves on 127.0.0.1. Set `SITE_BASE` to the path the host serves the site under before `npm run build` (default `./`). `python3 website/tools/check_export.py <export.json>` checks an exported pair.

## Evidence labels

Each claim carries one label: `actual local execution` (run here), `locally frozen` (sealed in PROTOCOL.md before the evaluation), `separately implemented local validation`, `clean rerun`, `locally QA checked` (the site), and `unrun` for anything not run.

## Limits

- One annealing implementation with our own schedule (up to 15 passes of 2,000,000 swap moves, cooling from T = 2.0 to T = 0.05), because the paper does not report its search settings, so the result describes this search on orders 31 to 40, not the paper's search, larger orders or existence beyond 52.
- 4 orders with 6 seeds each; a larger cohort or another schedule could separate the two objectives.
- Not run: Table 1 orders 43 to 52, an existence search beyond n = 52, a cohort large enough for the precision floor, the Lean proof build and the paper's LLM agent sessions.
- Search times are recorded and not compared with the paper's Table 1, which comes from different code on different hardware.
- This does not contradict the paper, which reports no comparison of the two objectives by moves.

## Licenses and credits

Our code and text: MIT (LICENSE). Dependencies and their licenses: DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md. The paper's definitions are described in our own words; the Zenodo Lean archive (CC BY 4.0 per its record) was read and not copied.

Built by Harsh Kashyap.

An independent study of Agentic Neurosymbolic Collaboration for Mathematical Discovery: A Case Study in Combinatorial Design; not affiliated with or endorsed by its authors.

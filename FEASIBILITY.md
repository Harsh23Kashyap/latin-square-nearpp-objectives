# FEASIBILITY

Checked 2026-12-01 on the package laptop (Apple silicon, macOS 25.6, CPU only).

## Tools and versions

- uv 0.11.31 (Homebrew), CPython 3.13.14 selected by uv.
- numpy 2.2.6, numba 0.68.1, llvmlite 0.50.0, pytest 8.3.4 (plus iniconfig 2.3.1, packaging 26.4, pluggy 1.7.0), all from `environment/uv.lock`.
- Toolkit `prt` for the heavy-job lock, receipts and the seal.

## Install commands used

```
cd environment
uv lock --python 3.13     # resolved 9 packages in 888 ms
uv sync --python 3.13     # installed 7 packages from the shared uv cache
```

## Inputs

No external data: every permutation and Latin square is generated. The paper inputs used for definitions and reported values are pinned in SOURCES.md (arXiv v2 PDF sha256 94b0f6eb66802c7cbf43652df6d6ba8897f4eb23c5de35a08d4300a4611c897a; LaTeX source sha256 1cec12ffe300c48c416724c8a267674a1ae26b2eb31a8524ae7d4a5487cb6e81). No third-party code is copied: the Zenodo Lean archive has no LICENSE file and is not used.

## Preflight

- `pytest -q tests`: 17 passed (order-4 count and minimum, fixed sum and parity, Proposition 5 on the full square, sigma versus sigma inverse, cost zero only at near-PPs, seal and overwrite refusals, analysis labels).
- Baseline: 54 search calls on orders 4 to 28 took 132.5 s in total under the heavy lock; the six order-28 calls took 1.2 to 2.7 s each.
- Rate: at most 1.35 microseconds per move at order 28 (the one call that used its full 2,000,000 moves took 2.7 s, including a process start of 1 to 2 s).
- Extension estimate from the development fit: median moves per call about 4.5 x 10^5 (order 31) to 9.2 x 10^6 (order 40); expected about 6 to 7 minutes for 48 calls, worst case about 47 minutes if every call runs to its cap of 30,000,000 moves.
- Not feasible here: existence search beyond n = 52 (about 1.4 x 10^9 moves per call at n = 55 by the same fit), the Lean build, the LLM sessions.

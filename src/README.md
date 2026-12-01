# src

- `sbls.py`: full-square imbalance in exact integers, the circulant builder L[i][j] = (i + sigma^{-1}(j)) mod n, the near-PP check and the numba annealing search with two objectives (near-PP and imbalance).
- `runner.py`: seal check, write-once run directories, one gzip receipt per search call, certificate verification.

Both are used by `scripts/` and tested by `tests/` (`environment/.venv/bin/python -m pytest -q tests` from the package folder). numba writes its compile cache to `src/__pycache__/`.

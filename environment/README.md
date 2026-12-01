# Environment

Python 3.13 with numpy 2.2.6, numba 0.68.1 (llvmlite 0.50.0) and pytest 8.3.4, pinned in `pyproject.toml` and locked in `uv.lock` (9 packages). All are wheels from PyPI; nothing is compiled from source.

Fresh machine (macOS arm64 or Linux x86_64, uv 0.11 or later):

```
cd environment
uv sync --python 3.13 --frozen
.venv/bin/python -m pytest -q ../tests
```

Runs:

```
.venv/bin/python ../scripts/run_baseline.py        # development slice, writes results/baseline/ once
.venv/bin/python ../scripts/run_extension.py       # sealed extension, refuses without results/freeze.json
```

On the original laptop each run goes through the toolkit lock: `cd toolkit && python3 -m prt heavy -- <command>`. Search calls run in a subprocess with only PATH, HOME, LANG and PYTHONHASHSEED set, so no credentials reach them. numba writes its compile cache to `src/__pycache__/`.

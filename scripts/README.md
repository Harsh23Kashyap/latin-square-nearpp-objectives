# scripts

Run from the package folder with `environment/.venv/bin/python`.

- `sa_worker.py`: one annealing call (order, seed, arm, moves, temperatures, passes); prints a JSON result. Called in a subprocess with only PATH, HOME, LANG and PYTHONHASHSEED set.
- `run_baseline.py`: development slice (order 4 enumeration, Table 1 orders 4 to 28, seeds 0 to 2); writes `results/baseline/` once.
- `run_extension.py`: the sealed comparison (orders 31, 34, 37, 40, seeds 10 to 15, both arms); refuses to run unless `results/freeze.json` matches, and writes `results/extension/` once. About 10 minutes on a laptop CPU.
- `summarise_extension.py`: secondary measures from the saved run into `results/extension-secondary.json`; written after the run, not sealed.

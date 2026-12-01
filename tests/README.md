# tests

- `test_sbls.py`: the order-4 minimum over all squares, fixed sum and parity of row distances, Proposition 5 on the full square, circulant shift distances, the sigma inverse build, both search costs and the bounds.
- `test_runner.py`: refusal without a seal or with a changed sealed file, refusal to overwrite results, certificate verification and the analysis labels.

Run from the package folder after `uv sync` in `environment/`: `environment/.venv/bin/python -m pytest -q tests`. The pre-seal run passed 17 tests (`results/pytest-preseal.log`).

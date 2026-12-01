# validate

Written separately from the search code; none of these import `src/` or `scripts/`.

- `validate_extension.py`: rebuilds every full circulant square from the 48 receipts, recomputes 3I in exact integers, the near-PP and mechanism checks, censoring and the primary endpoint, then runs 10 planted corruptions. Its saved report is `results/extension-validation.json` (15 of 15 checks pass, 10 of 10 corruptions rejected). The script refuses to overwrite that file; to run it again, pass a temporary output path as shown in the package README.
- `rerun_extension.py`: the clean rerun of the 48 calls into `results/rerun-1/` with empty bytecode and numba caches. Needs `environment/.venv` and the toolkit on the path; refuses to write into an existing `results/rerun-1/`.
- `compare_rerun.py`: compares the rerun with the sealed run field by field and writes `results/rerun.json` once (48 of 48 matched, 0 differences).

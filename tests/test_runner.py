import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import runner  # noqa: E402


def test_refuses_without_seal(tmp_path):
    with pytest.raises(SystemExit, match="no seal"):
        runner.require_seal(str(tmp_path))


def test_refuses_when_sealed_file_changed(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "PROTOCOL.md").write_text("v1")
    runner.integrity.seal(str(tmp_path), ["PROTOCOL.md"])
    runner.require_seal(str(tmp_path))
    (tmp_path / "PROTOCOL.md").write_text("v2")
    with pytest.raises(SystemExit, match="changed"):
        runner.require_seal(str(tmp_path))


def test_refuses_to_overwrite_results(tmp_path):
    runner.new_run_dir(str(tmp_path), "extension")
    with pytest.raises(SystemExit, match="overwrite"):
        runner.new_run_dir(str(tmp_path), "extension")


def test_verify_flags_a_non_near_pp():
    out = runner.verify([0, 1, 2, 3, 4, 5, 6])
    assert out["latin"] and not out["attains_bound"] and out["above_naive"]
    json.dumps(out)


def _rows(rx, ratio_by_seed):
    rows = []
    for n in rx.ORDERS:
        for s in rx.SEEDS:
            for arm, m in (("nearpp", 100_000), ("imbalance", int(100_000 * ratio_by_seed(s)))):
                rows.append({"n": n, "arm": arm, "seed": s, "found": True, "moves_used": m,
                             "verification": {"latin": True, "attains_bound": True, "shifts_at_a_plus_2": 1,
                                              "predicted_shifts_at_a_plus_2": 1, "f_symmetric": True,
                                              "half_shift_at_a_plus_2": None}})
    return rows


def test_analysis_labels_tie_and_direction():
    sys.path.insert(0, os.path.join(runner.PKG, "scripts"))
    import run_extension as rx
    assert rx.analyse(_rows(rx, lambda s: 1.0 + 0.01 * (s % 2)))["verdict"] == "tie"
    assert rx.analyse(_rows(rx, lambda s: 0.1 + 0.001 * s))["verdict"] == "imbalance objective faster"
    assert rx.analyse(_rows(rx, lambda s: 10 + 0.01 * s))["verdict"] == "near-PP objective faster"
    assert rx.analyse(_rows(rx, lambda s: 0.05 if s % 2 else 20))["verdict"] == "inconclusive"

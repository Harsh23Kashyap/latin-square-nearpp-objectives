import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from sbls import (anneal, bound3, circulant, circulant_without_inverse, imbalance3, is_latin, is_near_pp,  # noqa: E402
                  latin_squares, naive3, near_pp_target, row_distances, search_cost, shift_correlation)


def test_order4_minimum_over_all_squares():
    squares = latin_squares(4)
    assert len(squares) == 576
    assert all(is_latin(L) for L in squares)
    assert min(imbalance3(L) for L in squares) == bound3(4) == 16
    assert naive3(4) == 6


@pytest.mark.parametrize("n", [4, 5, 7])
def test_fixed_sum_and_parity(n):
    rng = np.random.default_rng(n)
    for L in latin_squares(4) if n == 4 else [circulant(rng.permutation(n)) for _ in range(20)]:
        d = row_distances(L)
        iu = np.triu_indices(L.shape[0], k=1)
        m = L.shape[0]
        assert d[iu].sum() == m * m * (m * m - 1) // 6
        assert np.all(d[iu] % 2 == 0)


@pytest.mark.parametrize("n", [7, 10, 13])
def test_proposition5_on_full_square(n):
    sigma, cost, _ = anneal(n, 0, "nearpp", 200_000)
    assert cost == 0 and is_near_pp(sigma)
    L = circulant(sigma)
    assert is_latin(L)
    assert imbalance3(L) == bound3(n)


def test_circulant_rows_have_shift_distances():
    rng = np.random.default_rng(3)
    sigma = rng.permutation(11)
    d = row_distances(circulant(sigma))
    f = shift_correlation(sigma)
    assert all(d[0, k] == f[k] for k in range(11))


def test_without_inverse_uses_the_inverse_permutation():
    rng = np.random.default_rng(5)
    sigma = rng.permutation(13)
    inv = np.empty(13, dtype=np.int64)
    inv[sigma] = np.arange(13)
    assert imbalance3(circulant_without_inverse(sigma)) == imbalance3(circulant(inv))


def test_costs_zero_only_at_near_pp():
    rng = np.random.default_rng(7)
    for _ in range(200):
        sigma = rng.permutation(10)
        assert (search_cost(sigma, 1) == 0) == is_near_pp(sigma) == (search_cost(sigma, 2) == 0)


def test_imbalance_arm_is_affine_in_circulant_imbalance():
    rng = np.random.default_rng(9)
    n = 13
    for _ in range(50):
        sigma = rng.permutation(n)
        i3 = imbalance3(circulant(sigma))
        assert 2 * i3 == n * (4 * search_cost(sigma, 2) + 8 * (n - 1) // 3)


def test_bounds_reject_other_residues():
    with pytest.raises(ValueError):
        bound3(6)
    assert near_pp_target(13) == 60

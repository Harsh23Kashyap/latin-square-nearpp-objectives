"""Latin square imbalance (Eq. 1), circulant squares from permutations and the near-PP search of arXiv 2603.08322v2, Section 4."""
import itertools

import numpy as np
from numba import njit

ARMS = {"nearpp": 1, "imbalance": 2}


def positions(L):
    """pos[r, s] is the column of symbol s in row r."""
    L = np.asarray(L, dtype=np.int64)
    n = L.shape[0]
    pos = np.empty((n, n), dtype=np.int64)
    pos[np.repeat(np.arange(n), n), L.ravel()] = np.tile(np.arange(n), n)
    return pos


def is_latin(L):
    L = np.asarray(L)
    n = L.shape[0]
    if L.ndim != 2 or L.shape != (n, n):
        return False
    full = np.arange(n)
    rows = all(np.array_equal(np.sort(L[i]), full) for i in range(n))
    cols = all(np.array_equal(np.sort(L[:, j]), full) for j in range(n))
    return bool(rows and cols)


def row_distances(L):
    pos = positions(L)
    return np.abs(pos[:, None, :] - pos[None, :, :]).sum(axis=2)


def imbalance3(L):
    """Three times I(L), an exact integer: the sum over r1 < r2 of |3 d(r1, r2) - n(n+1)|, computed on the full square."""
    L = np.asarray(L, dtype=np.int64)
    n = L.shape[0]
    d = row_distances(L)
    iu = np.triu_indices(n, k=1)
    return int(np.abs(3 * d[iu] - n * (n + 1)).sum())


def bound3(n):
    """Three times the Theorem 3 bound 4n(n-1)/9 (n mod 3 = 1)."""
    if n % 3 != 1:
        raise ValueError("Theorem 3 covers n mod 3 = 1 only")
    return 4 * n * (n - 1) // 3


def naive3(n):
    """Three times the naive bound n(n-1)/6."""
    return n * (n - 1) // 2


def circulant(sigma):
    """L[i][j] = (i + sigma^{-1}(j)) mod n, the construction of Proposition 5."""
    sigma = np.asarray(sigma, dtype=np.int64)
    n = sigma.size
    inv = np.empty(n, dtype=np.int64)
    inv[sigma] = np.arange(n)
    return (np.arange(n)[:, None] + inv[None, :]) % n


def circulant_without_inverse(sigma):
    """L[i][j] = (i + sigma(j)) mod n, the first-draft construction the paper says formalization caught."""
    sigma = np.asarray(sigma, dtype=np.int64)
    n = sigma.size
    return (np.arange(n)[:, None] + sigma[None, :]) % n


def shift_correlation(sigma):
    """f[delta] = sum over j of |sigma(j + delta) - sigma(j)|, indices mod n."""
    sigma = np.asarray(sigma, dtype=np.int64)
    return np.array([int(np.abs(np.roll(sigma, -d) - sigma).sum()) for d in range(sigma.size)], dtype=np.int64)


def near_pp_target(n):
    return (n * (n + 1) - 2) // 3


def is_near_pp(sigma):
    n = len(sigma)
    a = near_pp_target(n)
    f = shift_correlation(sigma)[1:]
    return bool(np.all((f == a) | (f == a + 2)))


def latin_squares(n):
    perms = list(itertools.permutations(range(n)))
    found = []

    def extend(rows):
        if len(rows) == n:
            found.append(np.array(rows, dtype=np.int64))
            return
        for p in perms:
            if all(p[c] != r[c] for r in rows for c in range(n)):
                extend(rows + [p])

    extend([])
    return found


def search_cost(sigma, weight_under):
    """Cost in units of x = (f - a)/2 summed over shifts: (x - 1)+ plus weight_under times (-x)+. Zero exactly at a near-PP."""
    n = len(sigma)
    a = near_pp_target(n)
    return int(sum(_term(int(v), a, weight_under) for v in shift_correlation(sigma)[1:]))


@njit(cache=True)
def _term(fv, a, wu):
    x2 = fv - a
    if x2 > 2:
        return (x2 - 2) // 2
    if x2 < 0:
        return wu * ((-x2) // 2)
    return 0


@njit(cache=True)
def _anneal(sigma, max_moves, t0, t1, wu, seed):
    np.random.seed(seed)
    n = sigma.size
    a = (n * (n + 1) - 2) // 3
    f = np.zeros(n, dtype=np.int64)
    for d in range(1, n):
        s = 0
        for t in range(n):
            s += abs(sigma[(t + d) % n] - sigma[t])
        f[d] = s
    cost = 0
    for d in range(1, n):
        cost += _term(f[d], a, wu)
    if cost == 0:
        return sigma, 0, 0
    newf = np.zeros(n, dtype=np.int64)
    ts = np.zeros(4, dtype=np.int64)
    ratio = (t1 / t0) ** (1.0 / max_moves)
    temp = t0
    for move in range(1, max_moves + 1):
        i = np.random.randint(n)
        j = np.random.randint(n - 1)
        if j >= i:
            j += 1
        vi = sigma[i]
        vj = sigma[j]
        dcost = 0
        for d in range(1, n):
            ts[0] = i
            ts[1] = j
            ts[2] = (i - d) % n
            ts[3] = (j - d) % n
            df = 0
            for q in range(4):
                t = ts[q]
                dup = False
                for r in range(q):
                    if ts[r] == t:
                        dup = True
                if dup:
                    continue
                u = (t + d) % n
                st = vj if t == i else (vi if t == j else sigma[t])
                su = vj if u == i else (vi if u == j else sigma[u])
                df += abs(su - st) - abs(sigma[u] - sigma[t])
            newf[d] = f[d] + df
            dcost += _term(newf[d], a, wu) - _term(f[d], a, wu)
        if dcost <= 0 or np.random.random() < np.exp(-dcost / temp):
            sigma[i] = vj
            sigma[j] = vi
            for d in range(1, n):
                f[d] = newf[d]
            cost += dcost
            if cost == 0:
                return sigma, 0, move
        temp *= ratio
    return sigma, cost, max_moves


def anneal(n, seed, arm, max_moves, t0=2.0, t1=0.05):
    """One simulated annealing pass from a seeded random permutation. Returns (sigma, final cost, moves used)."""
    rng = np.random.default_rng(seed)
    sigma = rng.permutation(n).astype(np.int64)
    sigma, cost, moves = _anneal(sigma, int(max_moves), float(t0), float(t1), ARMS[arm], int(seed))
    return sigma, int(cost), int(moves)

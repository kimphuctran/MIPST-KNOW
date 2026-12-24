"""Controlled changes in the number, size and classes of protected rules.

Run from the replication package with python study/leaf_scaling.py.
Requires pool.py and robust_family.py from the same directory.
Only synthetic data are used. The output files are
  results/leaf_scaling.csv       one row per setting
  results/leaf_scaling_runs.csv  per-run dimensions, objective and timings.
"""
import csv
from itertools import combinations, product
from pathlib import Path
from statistics import median
import platform
import numpy as np
import scipy
from pool import solve

OUT = Path(__file__).resolve().parent / 'results'
SEED = 1224
REPEATS = 5
# Cap, number of references, number of classes, leaves per reference.
CASES = [(2, m, 4, 4) for m in (1, 2, 4, 8, 12)] + [
    (2, 4, k, 4) for k in (2, 8, 10)
] + [(2, 4, 4, L) for L in (2, 3)] + [(3, 4, 4, L) for L in (2, 3, 4, 6, 8)]


def instance(B, m, k, L):
    """The first m references and k class profiles are nested.

    A fixed reference uses a cyclic order within its own group and expands
    the shallowest leaf, breaking ties in lexicographic order (zero first).
    Only the leaf predictions and within-group bivariate tables use the
    generating product law. The local LP never imposes independence.
    """
    assert B in (2, 3) and 2 <= L <= 2**B and 1 <= m <= 12
    n = 12
    groups = [i % 4 for i in range(n)]
    rates = np.random.default_rng(SEED).uniform(.10, .90, size=(k, n))
    prior = np.full(k, 1/k)
    def prob(indices, bits):
        q = rates[:, list(indices)]
        return np.prod(np.where(bits, q, 1-q), axis=1)
    moments = {}
    for i, j in combinations(range(n), 2):
        if groups[i] == groups[j]:
            pair = np.column_stack([prob((i, j), bits) for bits in product([0, 1], repeat=2)])
            moments[i, j] = pair, pair
    paths = [()]
    while len(paths) < L:
        path = paths.pop(0)
        paths.extend([path+(v,) for v in (0, 1)])
    refs = []
    for j in range(m):
        order = [(j + 4*i) % n for i in range(3)]
        leaves = []
        for bits in paths:
            scope = order[:len(bits)]
            x = [-1]*n
            for i, v in zip(scope, bits):
                x[i] = v
            mode = int(np.argmax(prior*prob(scope, bits)))
            leaves.append((tuple(x), mode, len(bits)))
        refs.append(leaves)
    return dict(prior=prior, sizes=[2]*n, costs=[1]*n, budget=B,
                prereq=[0]*n, refs=refs, moments=moments, price=.02,
                tau=.05, epsilon=0., groups=groups)


def trial(B, m, k, L):
    args = instance(B, m, k, L)
    result = solve(**args)['stats']
    N = 73 if B == 2 else 105
    # Bellman purchase rows correspond to 12 root actions, 24*2 actions
    # at depth one, and (B=3 only) 48 at depth two.
    assert result['states'] == N and result['treewidth'] == 2 and result['bags'] == 4
    assert result['obligations'] == 2*m and result['leaves'] == m*L
    assert result['variables'] == N + 2*m + 2*m*k*(8 + 24*L)
    assert result['equalities'] == 1 + 2*m*k*(1 + 12*3 + 3*L)
    assert result['inequalities'] == N*k + (60 if B == 2 else 108)
    assert result['residual'] < 1e-7
    result['total_s'] = sum(result[a] for a in ('build_s', 'solve_s', 'verify_s'))
    return result


def write(stem, rows):
    OUT.mkdir(exist_ok=True)
    with (OUT / (stem + '.csv')).open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def main():
    trial(2, 1, 4, 4)   # One unrecorded warm-up to initialise HiGHS.
    records = {case: [] for case in CASES}
    rng = np.random.default_rng(20261224)
    runs = []
    for run in range(REPEATS):
        for i in rng.permutation(len(CASES)):
            case = B, m, k, L = CASES[i]
            metadata = dict(B=B, m=m, k=k, L=L, seed=SEED, python=platform.python_version(),
                            numpy=np.__version__, scipy=scipy.__version__)
            data = trial(*case)
            row = dict(**metadata, **data)
            records[case].append(row)
            runs.append(dict(run=run+1, **row))
            print(run+1, case, data['variables'], 'columns', round(data['total_s'], 4), 's', flush=True)
    summary = []
    for case, rows in records.items():
        ref = rows[0]
        assert max(abs(ref['value']-r['value']) for r in rows) <= 1e-8
        keys = ('B', 'm', 'k', 'L', 'seed', 'n', 'states', 'bags', 'treewidth', 'obligations',
                'leaves', 'variables', 'equalities', 'inequalities', 'nonzeros', 'value')
        out = {key: ref[key] for key in keys}
        out['repetitions'] = len(rows)
        for key in ('build_s', 'solve_s', 'verify_s', 'total_s'):
            out['median_' + key] = median(r[key] for r in rows)
        out['max_residual'] = max(r['residual'] for r in rows)
        summary.append(out)
    # Every B=2 policy remains feasible under B=3 with the very same references.
    for L in (2, 3, 4):
        assert records[3, 4, 4, L][0]['value'] <= records[2, 4, 4, L][0]['value'] + 1e-8
    for m, m2 in zip((1,2,4,8), (2,4,8,12)):
        assert records[2, m, 4, 4][0]['value'] <= records[2, m2, 4, 4][0]['value'] + 1e-8
    write('leaf_scaling_runs', runs)
    write('leaf_scaling', summary)


if __name__ == '__main__':
    main()

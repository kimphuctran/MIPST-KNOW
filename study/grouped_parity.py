"""Reproduce the two-purchase, four-group information-gap example.

Place next to pool.py and robust_family.py and run python grouped_parity.py.
Only NumPy and SciPy are needed. All (class, 8-bit response) atoms are used.
The known-law calculation checks a witness. The uniform upper bound for W
is the second-moment argument in the article, not a search over a grid.
"""
import csv
from itertools import product
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

import pool


N = 8
X = np.array(list(product((0, 1), repeat=N)))
GROUPS = [(i, i + 4) for i in range(4)]
PARITY = X[:, :3] ^ X[:, 4:7]
# States of the two bits in each group, ordered 00, 01, 10, 11.
CELLS = 2 * X[:, :4] + X[:, 4:]
OUT = Path(__file__).resolve().parent / "results"
TOL = 1e-8


def design():
    refs, moments = [], {}
    for j, pair in enumerate(GROUPS):
        if j == 3:
            table = np.full((2, 4), 0.25)
        else:
            table = np.array([[3, 2, 2, 3], [2, 3, 3, 2]]) / 10
            leaves = []
            for a, b in product((0, 1), repeat=2):
                leaf = [-1] * N
                leaf[pair[0]], leaf[pair[1]] = a, b
                leaves.append((tuple(leaf), a ^ b, 2))
            refs.append(leaves)
        moments[pair] = (table, table)
    return dict(prior=[0.5, 0.5], sizes=[2] * N, costs=[1] * N,
                budget=2, prereq=[0] * N, refs=refs, moments=moments,
                price=0.0, tau=0.0, epsilon=None, groups=[i % 4 for i in range(N)])


def law(counts):
    """counts maps sets (tuples) of wrong reference indices to weights / 5."""
    joint = np.zeros((2, len(X)))
    for h in range(2):
        for wrong, count in counts.items():
            mask = np.array([j in wrong for j in range(3)])
            keep = ((PARITY != h) == mask).all(axis=1)
            # Three independent fair masks and two extra fair bits.
            if keep.sum() != 32:
                raise ArithmeticError("Wrong number of atoms")
            joint[h, keep] += 0.5 * (count / 5) / keep.sum()
    return joint


def check_marginals(joint, spec):
    np.testing.assert_allclose(joint.sum(axis=1), spec["prior"], atol=TOL, rtol=0)
    for j, pair in enumerate(GROUPS):
        actual = joint @ np.eye(4)[CELLS[:, j]]
        np.testing.assert_allclose(actual, 0.5 * spec["moments"][pair][0], atol=TOL, rtol=0)


def harm_matrix(joint):
    """64 rows are all four group choices times all 16 binary response maps.

    For harm alone a complete pair can emulate stopping without a purchase
    or after one bit. This spans all feasible deterministic decisions.
    """
    codes = np.array(list(product((0, 1), repeat=4)))
    pred = np.vstack([codes[:, CELLS[:, j]] for j in range(4)])
    return sum(((pred != h) * joint[h]) @ (PARITY == h) for h in range(2))


def primal(payoffs):
    """Minimum worst column payoff over all mixtures of the 64 rows."""
    n, m = payoffs.shape
    sol = linprog(np.r_[np.zeros(n), 1.0], A_ub=np.c_[payoffs.T, -np.ones(m)],
                  b_ub=np.zeros(m), A_eq=[np.r_[np.ones(n), 0.0]], b_eq=[1.0],
                  bounds=(0, None), method="highs")
    if not sol.success:
        raise ArithmeticError(sol.message)
    return sol.fun


def run():
    spec = design()
    local = pool.solve(**spec)["stats"]
    full, _ = pool.full(**spec)

    columns = []
    for i in range(3):
        others = tuple(j for j in range(3) if j != i)
        challenge = law({(i,): 2, others: 2, (): 1})
        check_marginals(challenge, spec)
        columns.append(harm_matrix(challenge)[:, i])
    restricted = np.column_stack(columns)

    witness = law({(0,): 2, (1,): 1, (2,): 1, (1, 2): 1})
    check_marginals(witness, spec)
    fixed_matrix = harm_matrix(witness)
    weights = np.array([3, 2, 2]) / 7
    # A full-scope constraint fixes this one law, leaving the menu unchanged.
    known = dict(spec, moments={tuple(range(N)): (2 * witness, 2 * witness)})
    known_local = pool.solve(**known)["stats"]
    known_full, _ = pool.full(**known)

    rows = []
    for case, lp, independent, game, w, expected in (
        ("commitment", local, full, restricted, np.ones(3) / 3, 4 / 15),
        ("informed_witness", known_local, known_full, fixed_matrix, weights, 8 / 35),
    ):
        data = dict(local_lp=lp["value"], full_primal=independent,
                    matrix_primal=primal(game), weighted_min=float((game @ w).min()))
        err = max(abs(v - expected) for v in data.values())
        if err > TOL or lp["residual"] > TOL:
            raise ArithmeticError((case, data, err, lp["residual"]))
        rows.append(dict(case=case, states=lp["states"], bags=lp["bags"],
                         width=lp["treewidth"], columns=lp["variables"],
                         theory=expected, **data, max_value_error=err, residual=lp["residual"]))
    np.testing.assert_allclose(local["value"] / known_local["value"], 7 / 6, atol=TOL, rtol=0)
    return rows


if __name__ == "__main__":
    results = run()
    OUT.mkdir(exist_ok=True)
    with (OUT / "grouped_parity.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)
    for row in results:
        print(row)

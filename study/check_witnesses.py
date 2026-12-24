"""Compare archived finite witnesses with the two sets of analytical formulae."""
from itertools import product
from pathlib import Path
import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parent / "results"


def close(x, y):
    np.testing.assert_allclose(x, y, atol=1e-9, rtol=0)


def disjoint():
    rows = pd.read_csv(OUT / "disjoint_rows.csv")
    grid = list(product([3, 4, 5, 6, 8, 10, 16, 24], [0, .001, .01, .05, .1, .25, .5]))
    assert len(rows) == len(grid) == 56
    close(rows[["m", "width"]].sort_values(["m", "width"]), grid)
    m, delta = rows.m, rows.width
    close(rows.n, 1 + 2*m*(m-1))
    close(rows.budget, 4*m + 1)
    close(rows.incumbent_cost, 2*(m-1))
    close(rows.unobservable_certified, (m*(m-1) > rows.budget).astype(int))
    close(rows.count_pairs, m*m)
    close(rows.V_lower, .225)
    close(rows.W_witness_LP, .225/m)
    close(rows.W_upper, .45*(.5 + (m-1)*delta)/m + delta)
    close(rows.ratio_lower, .225/rows.W_upper)
    assert (rows.ratio_lower + 1e-9 >= (9/67)*np.minimum(m, 1/delta)).all()
    full = (m == 3) & (delta == 0)
    for key in ["full_V", "rechecked_V"]:
        assert (rows[key].notna() == full).all()
        close(rows.loc[full, key], .225)
    print("Verified 56 disjoint-row settings and the recorded three-incumbent full LP check.")


def overlap():
    rows = pd.read_csv(OUT / "overlap_cube.csv").sort_values("q")
    close(rows.q, range(2, 10))
    q, m = rows.q, 2**rows.q
    close(rows.m, m)
    close(rows.classes, 2*q + 1)
    close(rows.binary_tests, [2*(int(n)-1).bit_length() for n in m*q])
    close(rows.oriented_edges, m*q)
    close(rows.V_challenge_LP, .5)
    close(rows.W_star_LP, 1/(1+np.sqrt(q))**2)
    close(rows.ratio, rows.V_challenge_LP / rows.W_star_LP)
    assert rows.max_error.between(0, 1e-9, inclusive="left").all()
    assert (rows.forests_checked.notna() == (q <= 4)).all()
    close(rows.loc[q <= 4, "forests_checked"], [4, 64, 4096])
    print("Verified 16 cube witness LP values and the three recorded enumeration counts.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    disjoint()
    overlap()

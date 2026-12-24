"""Check the leaf-scaling outputs without resolving the 75 LPs."""
from pathlib import Path
import numpy as np
import pandas as pd

out = Path(__file__).resolve().parent / "results"
df = pd.read_csv(out / "leaf_scaling.csv")
runs = pd.read_csv(out / "leaf_scaling_runs.csv")
keys = ["B", "m", "k", "L"]
assert len(df) == 15 and not df.duplicated(keys).any()
assert len(runs) == 75 and not runs.duplicated(keys + ["run"]).any()
assert runs.residual.max() < 1e-7
for d in (df, runs):
    assert (d.states == np.where(d.B == 2, 73, 105)).all()
    assert (d.variables == d.states + 2*d.m + 2*d.m*d.k*(8+24*d.L)).all()
    assert (d.equalities == 1+2*d.m*d.k*(37+3*d.L)).all()
    assert (d.inequalities == d.states*d.k + np.where(d.B == 2, 60, 108)).all()
    assert d.treewidth.eq(2).all() and d.bags.eq(4).all()
    assert (d.obligations == 2*d.m).all() and (d.leaves == d.m*d.L).all()
np.testing.assert_allclose(runs.total_s, runs.build_s+runs.solve_s+runs.verify_s, atol=1e-10)
grouped = runs.groupby(keys)
summary = df.set_index(keys).sort_index()
assert grouped.size().eq(5).all() and grouped.size().index.equals(summary.index)
for metric in ("build_s", "solve_s", "verify_s", "total_s"):
    np.testing.assert_allclose(grouped[metric].median(), summary["median_"+metric])
for metric in ("variables", "equalities", "inequalities", "nonzeros", "value"):
    for fun in ("max", "min"):
        np.testing.assert_allclose(grouped[metric].agg(fun), summary[metric], atol=1e-8)
np.testing.assert_allclose(grouped.residual.max(), summary.max_residual, atol=1e-12)
assert (np.diff([summary.loc[(2,m,4,4),"value"] for m in (1,2,4,8,12)]) >= -1e-8).all()
for L in (2,3,4):
    assert summary.loc[(3,4,4,L),"value"] <= summary.loc[(2,4,4,L),"value"] + 1e-8
print("Verified 15 reference settings, 75 LP runs and all median timings.")

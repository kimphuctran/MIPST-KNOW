"""Generate the detailed empirical joint policy replay used on the project page."""
from pathlib import Path
from itertools import combinations
import argparse
import numpy as np
import pandas as pd
from sklearn.tree import DecisionTreeClassifier
from benchmark import OUT, PRICE, SEED, datasets, play
from transfer_check import reference_rules
from paired_design import empirical


def evaluate(name, x, y, tr, pl, targets):
    n, k = x.shape[1], int(y.max()+1)
    g = np.arange(n) % 4
    stumps = [DecisionTreeClassifier(criterion='entropy',max_depth=1,min_samples_leaf=2,
               random_state=SEED+i).fit(x[tr,i],y[tr]) for i in range(n)]
    z = np.column_stack([model.apply(x[:,i]) == 2 for i,model in enumerate(stumps)]).astype(int)
    pairs = [(i,j) for i,j in combinations(range(n),2) if g[i] == g[j]]
    _, labels, key = reference_rules(z,y,tr,pairs,g,k)
    opt, policy = empirical(z[pl], y[pl], labels[:,pl], g, k)
    q, cost = play(z,k,policy,g)
    for tag, sel in {'plan':pl, **targets}.items():
        if tag != 'plan':
            assert not ((pl|tr)&sel).any()
        hits = labels[:,sel] == y[sel]
        misses = 1 - q[sel,y[sel]]
        harm = (misses * hits).mean(1)
        J = misses.mean() + PRICE * cost[sel].mean()
        yield dict(dataset=name, target=str(tag), refs=key, policy='emp_joint',
                   H=harm.max(), H1=harm[0], H2=harm[1], H3=harm[2],
                   union=misses[hits.any(0)].sum()/sel.sum(), err=misses.mean(),
                   tests=cost[sel].mean(), J=J, gap=J-((~hits).mean(1).min()+PRICE*2),
                   worst_fit=opt)


def check(df):
    ref = pd.read_csv(OUT/'paired_design.csv', dtype={'target': str})
    keys = ['dataset','target','refs','policy']
    first = ref[(ref.design == 0) & (ref.policy == 'emp_joint')].set_index(keys).sort_index()
    second = df.set_index(keys).sort_index()
    assert len(second) == 14 and first.index.equals(second.index)
    np.testing.assert_allclose(first[['H','J','gap','optimum']],
                               second[['H','J','gap','worst_fit']], atol=2e-7, rtol=0)
    print('Verified all 14 empirical joint replay rows.')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('inputs', type=Path, nargs='?')
    args = cli.parse_args()
    file = OUT/'empirical_replay.csv'
    if args.inputs:
        rows = pd.DataFrame([row for data in datasets(args.inputs) for row in evaluate(*data)])
        check(rows)
        rows.to_csv(file,index=False)
    else:
        check(pd.read_csv(file,dtype={'target':str}))

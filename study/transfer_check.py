"""Empirical membership and class-mix shifts for the eight held-out logs.

Run after benchmark.py, passing the same directory of prepared inputs.
Diagnostics use held-out labels only after fitting. A table outside a set is
an empirical non-membership statement, not an inference about its population.
"""
import argparse
from itertools import combinations
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.tree import DecisionTreeClassifier

from benchmark import OUT, PRICE, SEED, datasets, direct, play
from pool import solve

TOL = 2e-7


def conditional(labels, codes, mask, k, base):
    counts = np.bincount(base * labels[mask] + codes[mask],
                         minlength=base * k).reshape(k, base)
    assert np.all(counts.sum(1) > 0)  # all classes observed on every split
    return counts / counts.sum(1, keepdims=True)


def reference_rules(bits, y, training, pairs, groups, k):
    """Refit the three group winners, using the training split only."""
    winners = {}
    n = bits.shape[1]
    fallback = np.bincount(y[training], minlength=k).argmax()
    for i, j in pairs:
        code = 2 * bits[:, i] + bits[:, j]
        counts = np.bincount(k * code[training] + y[training],
                             minlength=4 * k).reshape(4, k)
        decision = np.where(counts.sum(1), counts.argmax(1), fallback)
        pred = decision[code]
        rank = (int((pred[training] != y[training]).sum()), i, j)
        if groups[i] in winners and winners[groups[i]][0] < rank:
            continue
        leaves = []
        for pattern, label in enumerate(decision):
            state = [-1] * n
            state[i], state[j] = divmod(pattern, 2)
            leaves.append((tuple(state), int(label), 2))
        winners[groups[i]] = (rank, leaves, pred)
    top = sorted(winners.values(), key=lambda v: v[0])[:3]
    return ([v[1] for v in top], np.stack([v[2] for v in top]),
            '|'.join(f'{i}-{j}' for (_, i, j), _, _ in top))


def diagnose(log, name, x, y, train, plan, targets):
    n, k = x.shape[1], int(y.max()) + 1
    groups = np.arange(n) % 4
    pairs = [(i, j) for i, j in combinations(range(n), 2) if groups[i] == groups[j]]
    stumps = [DecisionTreeClassifier(criterion='entropy', max_depth=1, min_samples_leaf=2,
                                    random_state=SEED+i).fit(x[train, i], y[train])
              for i in range(n)]
    bits = np.column_stack([stump.apply(x[:, i]) == 2 for i, stump in enumerate(stumps)]).astype(int)
    refs, predictions, key = reference_rules(bits, y, train, pairs, groups, k)
    correct = predictions == y
    p = np.bincount(y[plan], minlength=k) / plan.sum()
    codes = {(i,): bits[:, i] for i in range(n)}
    codes.update({(i, j): 2 * bits[:, i] + bits[:, j] for i, j in pairs})
    moments = {}
    for scope, code in codes.items():
        fit = conditional(y, code, plan, k, 2**len(scope))
        moments[scope] = (fit, fit)
    joint = solve(p, [2]*n, [1]*n, 2, [0]*n, refs, moments, price=PRICE,
                  tau=.05, epsilon=0., groups=groups)
    stats = joint['stats']
    if name == 'gas':
        # The smallest robust harm tolerance allowing no priced deterioration.
        # Fit on batch 7 only. Store both endpoints, with numerical residuals.
        def trial(t):
            a = solve(p,[2]*n,[1]*n,2,[0]*n,refs,moments,price=PRICE,tau=t,
                      epsilon=0.,groups=groups)['stats']
            return dict(tolerance=t, psi=a['value'], residual=a['residual'])
        lo, hi = trial(.05), trial(.25)
        assert lo['psi'] > 0 and hi['psi'] <= 0
        for _ in range(17):
            mid = trial((lo['tolerance'] + hi['tolerance']) / 2)
            if mid['psi'] > 0:
                lo = mid
            else:
                hi = mid
        pd.DataFrame([lo,hi]).to_csv(OUT/'gas_threshold.csv', index=False)

    rules = {'joint': joint['policy'],
             'minJ': direct(bits[plan], y[plan], predictions[:, plan], groups, n, k, 'minJ')}
    losses = {}
    for method, rule in rules.items():
        q, spend = play(bits, k, rule, groups)
        errors = 1 - q[np.arange(len(y)), y]
        losses[method] = errors * correct
        for tag, mask in {'plan': plan, **targets}.items():
            rec = log.loc[name, tag, method]
            assert key == rec.refs
            js = errors[mask].mean() + PRICE * spend[mask].mean()
            harms = losses[method][:, mask].mean(axis=1)
            np.testing.assert_allclose([js, *harms, max(harms)],
                                       [rec.J, rec.H1, rec.H2, rec.H3, rec.H], rtol=0, atol=TOL)
    plan_fit = log.loc[name, 'plan', 'joint']
    assert int(plan_fit.variables) == stats['variables']
    assert abs(plan_fit.worst_fit - stats['value']) < TOL
    for tag, test in targets.items():
        assert not ((train | plan) & test).any()
        pt = np.bincount(y[test], minlength=k) / test.sum()
        delta = {1: 0., 2: 0.}
        for scope, code in codes.items():
            dim = len(scope)
            freq = conditional(y, code, test, k, 2**dim)
            delta[dim] = max(delta[dim], abs(freq - moments[scope][0]).max())
        tv = abs(pt - p).sum()/2
        # Maximise over the same three references at each of the three stages.
        row = dict(dataset=name, target=tag, prior_tv=tv, singleton_max=delta[1],
                   pair_max=delta[2], in_single=int(max(tv, delta[1]) <= 1e-12),
                   in_pairs=int(max(tv, *delta.values()) <= 1e-12), pairs=len(pairs),
                   **{s: stats[s] for s in ('n', 'states', 'treewidth', 'leaves',
                                            'variables', 'full_variables')},
                   classes=k, psi=stats['value'], plan_gap=plan_fit.gap,
                   target_gap=log.loc[name, tag, 'joint'].gap)
        for method, loss in losses.items():
            per_class = np.column_stack([loss[:, plan & (y == h)].mean(1) for h in range(k)])
            stages = [per_class @ p, per_class @ pt, loss[:, test].mean(1)]
            for label, h in zip(('plan', 'mix', 'target'), stages):
                row[f'{method}_{label}'] = h.max()
                row[f'{method}_refs_{label}'] = '|'.join(
                    f'R{j+1}' for j in np.flatnonzero(h >= h.max()-1e-10))
            np.testing.assert_allclose(stages[0], loss[:, plan].mean(1), rtol=0, atol=1e-12)
            assert abs(stages[1].max()-stages[0].max()) <= tv + 1e-12
        diff = [row['joint_'+s]-row['minJ_'+s] for s in ('plan', 'mix', 'target')]
        row.update(d_plan=diff[0], class_mix=diff[1]-diff[0], conditional=diff[2]-diff[1],
                   d_target=diff[2])
        yield row


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inputs', type=Path)
    args = parser.parse_args()
    data = pd.read_csv(OUT/'benchmark.csv', dtype={'target': str})
    log = data.set_index(['dataset', 'target', 'policy'], verify_integrity=True)
    records = [row for item in datasets(args.inputs) for row in diagnose(log, *item)]
    out = pd.DataFrame(records)
    assert len(out) == 8
    out.to_csv(OUT/'coverage.csv', index=False)
    print(out[['dataset','target','prior_tv','singleton_max','pair_max','psi',
               'd_plan','class_mix','conditional','d_target']].to_string(index=False))

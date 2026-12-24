"""Offline cross-check on the four-panel TEX-KNOW knitting aggregates.

Run from the replication root with python study/textile_check.py.
The only data input is textile_data/frontier_inputs.json, described in
textile_data/README.md. No row-level records, network access or refit needed.
"""
from pathlib import Path
from itertools import product, combinations
import hashlib
import json
import numpy as np
import pandas as pd
from pool import solve, full
from planning import intervals

HERE = Path(__file__).resolve().parent
SHA = '0eae4ece5050fe4383efc243bee4d4c8764c32d2d2c41f4af01ab6ceb3e1ca73'
X = np.array(list(product(range(3), repeat=4)))  # machine, construction, yarn, stitch
PRICE = .10
FEE = .25
PREREQ = [0, 0, 2, 0]  # construction (index 1) before yarn (index 2)
TOL = 2.e-7


def inputs():
    raw = (HERE / 'textile_data' / 'frontier_inputs.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SHA
    obj = json.loads(raw)
    assert obj['order'] == ['G1', 'L0', 'P0']
    labels = np.array(obj['labels'])
    spend = np.array(obj['spend'])
    log = {k: np.array(v, dtype=int) for k,v in obj['counts'].items()}
    assert labels.shape == spend.shape == (3, 81)
    assert all(v.shape == (81, 3) and np.all(v >= 0) for v in log.values())
    assert np.array_equal(log['July'].sum(0), [1077, 1789, 1002])
    assert log['August'].sum() == 4300 and log['new_lots'].sum() == 1168
    assert np.all(log['new_lots'] <= log['August'])
    # Build equivalent terminal cylinders. G1 reads stitch. L0 and P0
    # read construction and yarn, then stitch iff the yarn message is 2.
    # Check every label and price on all 81 tuples, including unseen ones.
    refs = []
    for j in range(3):
        part = {}
        for (m, c, y, s), label, cost in zip(X, labels[j], spend[j]):
            hist = (-1,-1,-1,s) if j==0 else (-1,c,y,s if y==2 else -1)
            assert cost == FEE * sum(v >= 0 for v in hist)
            val = (int(label), float(cost))
            assert part.setdefault(hist, val) == val
        refs.append([(h,a,t) for h,(a,t) in sorted(part.items())])
    assert list(map(len,refs)) == [3,15,15]
    return log, labels, spend, refs


def information(counts, scopes, cells=None):
    """Condition on July class counts, without smoothing."""
    nh = counts.sum(0)[:,None]
    tables = {}
    for scope in scopes:
        size = 3**len(scope)
        code = np.ravel_multi_index(tuple(X[:,scope].T), (3,)*len(scope))
        a = np.zeros((size,3), dtype=int)
        np.add.at(a, code, counts)
        assert np.array_equal(a.sum(0), nh[:,0])
        f = a.T/nh
        lo,hi = (f,f) if cells is None else intervals(a.T,nh,cells)
        assert np.all((lo<=f) & (f<=hi))
        tables[scope] = lo,hi
    return tables


def decode(policy, budget):
    """Integrate over the fitted actions for every possible message tuple."""
    pred = np.zeros((81,3))
    cost = np.zeros(81)
    def step(state, ids, w):
        if w <= 1.e-11:
            return
        mask = sum(1 << i for i,t in enumerate(state) if t != -1)
        assert FEE * mask.bit_count() <= budget
        act = policy[state]
        pred[ids] += w * act[:3]
        for j in np.flatnonzero(act[3:] > 0):
            assert state[j] == -1 and mask & PREREQ[j] == PREREQ[j]
            v = w * act[3+j]
            cost[ids] += FEE * v
            for z in range(3):
                child = list(state)
                child[j] = z
                step(tuple(child), ids[X[ids,j]==z], v)
    step((-1,)*4, np.arange(81), 1.)
    assert np.max(abs(pred.sum(1)-1)) < TOL and cost.max() <= budget + TOL
    return pred, cost


def evaluate(counts, refs, spend, q, cost):
    p = counts / counts.sum()
    mass = p.sum(1)
    miss = (1-q)*p
    harm = miss[np.arange(81),refs].sum(1)
    incumbent_J = 1-p[np.arange(81),refs].sum(1) + PRICE*(spend@mass)
    j = miss.sum() + PRICE*(cost@mass)
    return dict(H=harm.max(), J=j, gap=j-incumbent_J.min(),
                G1=harm[0], L0=harm[1], P0=harm[2], expected_cost=cost@mass)


def experiment():
    logs, labels, spend, refs = inputs()
    counts = logs['July']
    p = counts.sum(0)/counts.sum()
    single = [(i,) for i in range(4)]
    pairs = single + list(combinations(range(4),2))
    # The per-design 95% construction uses 36 and 198 binomial cells.
    # Also use 198 on singletons alone to compare nested sets at equal width.
    settings = [('single','point',single,None), ('pairs','point',pairs,None),
                ('full','point',[(0,1,2,3)],None),
                ('single','band',single,36), ('single','common_band',single,198),
                ('pairs','band',pairs,198)]
    rows = []
    for cap, tau in [(.75,.05),(1.,.05),(1.,.03)]:
        vals = {}
        for menu,method,scopes,cells in settings:
            moments = information(counts,scopes,cells)
            args = dict(prior=p,sizes=[3]*4,costs=[FEE]*4,budget=cap,prereq=PREREQ,
                        refs=refs,moments=moments,price=PRICE,tau=tau,epsilon=0.)
            local = solve(**args)
            alt,_ = full(**args)
            st = local['stats']
            psi = st['value']
            assert abs(psi-alt) < TOL and st['residual'] < TOL
            vals[menu,method] = psi
            q,cost = decode(local['policy'],cap)
            row = dict(cap=cap,tau=tau,menu=menu,method=method,
                       cells=3*sum(3**len(e) for e in scopes),adjustment=cells or 0,
                       psi=psi,independent_psi=alt,agreement=abs(psi-alt),
                       states=st['states'],variables=st['variables'],residual=st['residual'])
            for name,log in logs.items():
                ev = evaluate(log, labels, spend, q, cost)
                if name=='July':
                    violation = max(ev['H']-tau,ev['gap'])
                    assert violation <= psi+TOL
                    if menu=='full':
                        assert abs(violation-psi)<TOL
                row.update({name+'_'+k:v for k,v in ev.items()})
            print(cap,tau,menu,method,psi,row['August_H'],row['August_gap'],flush=True)
            rows.append(row)
        assert vals['single','point']+TOL >= vals['pairs','point'] >= vals['full','point']-TOL
        assert vals['single','common_band']+TOL >= vals['single','band'] >= vals['single','point']-TOL
        assert vals['single','common_band']+TOL >= vals['pairs','band'] >= vals['pairs','point']-TOL
    out = pd.DataFrame(rows)
    for _,v in out.groupby(['menu','method']):
        wide = v.loc[(v.cap==1.) & (v.tau==.05),'psi'].item()
        assert np.all(v.psi>=wide-TOL)
    return out


if __name__ == '__main__':
    out = experiment()
    (HERE/'results').mkdir(exist_ok=True)
    out.to_csv(HERE/'results'/'textile_check.csv', index=False)
    print('Maximum independent LP difference', out.agreement.max())

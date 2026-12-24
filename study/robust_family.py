"""Robust replacement against several frozen policies under marginal bands.

Run python robust_family.py to execute independent small games and the modular
family. Values are numerical LP solutions.
A policy may mix trees independently of the unobserved (class, messages).
Each obligation admits its own worst law, but that law is shared by the
candidate and reference and remains fixed through all decisions.
"""
import argparse
import csv
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

OUT = Path(__file__).resolve().parent / 'results'
TOL = 1e-8


def _lp(c, A, b, E, f, bounds=(0, None)):
    result = linprog(c, A_ub=A, b_ub=b, A_eq=E, b_eq=f, bounds=bounds,
                     method='highs', options={'primal_feasibility_tolerance': 1e-9,
                                              'dual_feasibility_tolerance': 1e-9})
    if not result.success:
        raise ArithmeticError(result.message)
    return result


def _matrix(rows, width):
    i, j, v = [], [], []
    for row, terms in enumerate(rows):
        for col, val in terms:
            if val:
                i.append(row)
                j.append(col)
                v.append(val)
    return coo_matrix((v, (i, j)), shape=(len(rows), width)).tocsr()


def _histories(sizes, costs, budget, prereq):
    # A tuple records each outcome or -1 if unpurchased. Every edge increases
    # the number purchased, so discovery in breadth-first order is topological.
    root = (-1,) * len(sizes)
    states, index, edges = [root], {root: 0}, []
    for s in states:
        mask = sum(1 << i for i, a in enumerate(s) if a != -1)
        spent = sum(c for a, c in zip(s, costs) if a != -1)
        choices = {}
        for i, size in enumerate(sizes):
            if s[i] != -1 or spent + costs[i] > budget or mask & prereq[i] != prereq[i]:
                continue
            children = []
            for v in range(size):
                t = s[:i] + (v,) + s[i+1:]
                if t not in index:
                    index[t] = len(states)
                    states.append(t)
                children.append(index[t])
            choices[i] = children
        edges.append(choices)
    return states, edges


def solve(prior, lower, upper, costs, budget, price, refs, ref_costs,
          tau, epsilon=None, prereq=None):
    """Minimise the largest worst-case violation over randomised legal trees.

    lower[i], upper[i] have shape (k, m_i) for class-conditional probabilities.
    refs and ref_costs have one row per reference and one column per full
    message vector in lexicographic order (last coordinate varies fastest).
    Costs, reference spend and budget use the same units. Prefer integer credits.
    prereq[i] contains the bit mask required before panel i can be acquired.
    tau and epsilon can be scalars or vectors, one entry per reference. None
    omits that type of obligation. The returned action vectors at reachable
    observation states list stop labels 0,...,k-1, then panel indices 0,...,n-1.
    """
    p = np.asarray(prior, dtype=float)
    k, n = len(p), len(costs)
    if p.ndim != 1 or not k or np.any(p < 0) or not np.isclose(p.sum(), 1, atol=1e-10, rtol=0):
        raise ValueError('Expected a probability vector')
    if not n or len(lower) != n or len(upper) != n:
        raise ValueError('Expected one band pair per panel')
    if min(costs) <= 0 or budget < 0 or price < 0 or not np.isfinite([*costs, budget, price]).all():
        raise ValueError('Invalid costs, budget or price')
    prereq = (0,) * n if prereq is None else tuple(prereq)
    if len(prereq) != n or any(not 0 <= b < 2**n for b in prereq):
        raise ValueError('Invalid prerequisite masks')
    lo, hi = [[np.asarray(m, dtype=float) for m in bands] for bands in (lower, upper)]
    for a, b in zip(lo, hi):
        if (a.ndim != 2 or a.shape[0] != k or a.shape != b.shape
                or not ((0 <= a) & (a <= b) & (b <= 1)).all()
                or (a.sum(1) > 1+1e-12).any() or (b.sum(1) < 1-1e-12).any()):
            raise ValueError('Invalid categorical marginal bands')
    sizes = [a.shape[1] for a in lo]
    X = np.array(list(product(*(range(m) for m in sizes))))
    d = len(X)
    R, C = np.asarray(refs), np.asarray(ref_costs, dtype=float)
    if (R.ndim != 2 or R.shape[1] != d or C.shape != R.shape or not len(R)
            or not np.isin(R, np.arange(k)).all() or not np.isfinite(C).all() or (C < 0).any()):
        raise ValueError('Expected labels and spend for every reference and message vector')
    obligations = []
    for kind, threshold in [('harm', tau), ('excess', epsilon)]:
        if threshold is not None:
            for j, t in enumerate(np.broadcast_to(threshold, (len(R),))):
                if not np.isfinite(t):
                    raise ValueError('Nonfinite threshold')
                obligations.append((kind, j, float(t)))
    if not obligations:
        raise ValueError('At least one obligation is required')
    L = len(obligations)
    S, edges = _histories(sizes, costs, budget, prereq)
    # Variables are weights, scaled joint masses q[l,h,x], free values v[s].
    q = np.arange(L*k*d).reshape(L, k, d) + L
    start = L + q.size
    width = start + len(S)
    c = np.zeros(width)
    c[start] = -1
    eq = [[(l, 1) for l in range(L)]]
    ub = []
    offset = np.empty((L, k, d))
    stop = np.empty((L, k, d, k))
    excess = np.zeros(L, dtype=bool)
    error = (np.arange(k)[:, None, None] != np.arange(k)[None, None, :]).astype(float)
    for l, (kind, j, t) in enumerate(obligations):
        correct = np.arange(k)[:, None] == R[j]
        excess[l] = kind == 'excess'
        if excess[l]:
            stop[l] = error
            offset[l] = t - (~correct).astype(float) - price*C[j]
        else:
            stop[l] = correct[:, :, None]*error
            offset[l] = -t
        c[q[l]] = -offset[l]
        for h in range(k):
            eq.append([(l, -p[h])] + [(z, 1) for z in q[l, h]])
            for i, size in enumerate(sizes):
                for a in range(size):
                    cols = q[l, h, X[:, i] == a]
                    ub.append([(l, -p[h]*hi[i][h, a])] + [(z, 1) for z in cols])
                    ub.append([(l, p[h]*lo[i][h, a])] + [(z, -1) for z in cols])
    # Each stop bound integrates over all completions of the current
    # observation. Acquisition costs apply only to excess-loss obligations.
    first = len(ub)
    owners, match = [], []
    for s, state in enumerate(S):
        ids = np.flatnonzero(((X == state) | (np.array(state) == -1)).all(axis=1))
        match.append(ids)
        for a in range(k):
            ub.append([(start+s, 1)] + list(zip(q[:, :, ids].ravel(),
                                                -stop[:, :, ids, a].ravel())))
            owners.append((s, a))
        for i, children in edges[s].items():
            terms = [(start+s, 1)] + [(start+t, -1) for t in children]
            terms += [(z, -price*costs[i]) for z in q[excess][:, :, ids].ravel()]
            ub.append(terms)
            owners.append((s, k+i))
    A, E = _matrix(ub, width), _matrix(eq, width)
    rhs = np.r_[1., np.zeros(len(eq)-1)]
    res = _lp(c, A, np.zeros(len(ub)), E, rhs,
              [(0, None)]*start + [(None, None)]*len(S))
    value = -res.fun
    # The dual Bellman multipliers form a realisation plan. Each child
    # receives the whole parent action weight, not a posterior probability.
    flow = np.zeros((len(S), k+n))
    for (s, a), v in zip(owners, -res.ineqlin.marginals[first:]):
        flow[s, a] = max(v, 0)
    reach = np.zeros(len(S))
    reach[0] = 1
    actions = {}
    decision = np.zeros((d, k))
    spend = np.zeros(d)
    for s, state in enumerate(S):
        mass = flow[s].sum()
        if mass:
            actions[state] = flow[s] / mass
        decision[match[s]] += flow[s, :k]
        for i, children in edges[s].items():
            reach[children] += flow[s, k+i]
            spend[match[s]] += costs[i] * flow[s, k+i]
    residual = max(np.abs(E @ res.x - rhs).max(), (A @ res.x).max(),
                   -res.x[:start].min(), abs(flow.sum(1)-reach).max(),
                   abs(decision.sum(1)-1).max(), (spend-budget).max())
    # Independent separation for the recovered policy. With only conditional
    # singleton bands, Nature's optimisation decomposes by class.
    onehot = np.vstack([np.eye(m)[X[:, i]].T for i, m in enumerate(sizes)])
    lower_h, upper_h = np.hstack(lo), np.hstack(hi)
    worst = []
    for l in range(L):
        payoff = offset[l] + np.einsum('hxa,xa->hx', stop[l], decision)
        if excess[l]:
            payoff += price*spend
        total = 0.
        for h in range(k):
            adv = _lp(-payoff[h], np.vstack([onehot, -onehot]),
                      np.r_[upper_h[h], -lower_h[h]], np.ones((1, d)), [1])
            total -= p[h]*adv.fun
        worst.append(total)
    residual = max(residual, abs(max(worst)-value))
    if residual > TOL:
        raise ArithmeticError(f'Policy, adversary or feasibility residual {residual}')
    return dict(value=value, obligations=obligations, weights=res.x[:L],
                sublaws=res.x[q], actions=actions, worst=np.array(worst),
                residual=residual, states=len(S), variables=width,
                inequalities=len(ub), equalities=len(eq))


def _vertices(lo, hi):
    """Independent 2x2 enumeration via triples of active inequality planes."""
    # Atom order 00,01,10,11. Use positive singleton probabilities only.
    M = np.array([[0, 0, 1, 1], [0, 1, 0, 1]])
    A = np.vstack([-np.eye(4), M, -M])
    b = np.r_[np.zeros(4), hi, -lo]
    corners = []
    for ids in combinations(range(len(b)), 3):
        F = np.vstack([np.ones(4), A[list(ids)]])
        if abs(np.linalg.det(F)) < 1e-10:
            continue
        x = np.linalg.solve(F, np.r_[1., b[list(ids)]])
        if np.max(A@x-b) <= 1e-10:
            corners.append(x)
    return np.unique(np.round(corners, 12), axis=0)


def _trees(costs, cap, pre):
    """Enumerate all legal binary trees as labels and spend on all four atoms."""
    X = np.array(list(product(range(2), repeat=2)))

    @lru_cache(None)
    def recurse(mask, left):
        rows = [(np.full(4, a), np.zeros(4)) for a in range(2)]
        for i, cost in enumerate(costs):
            if mask & (1 << i) or pre[i] & ~mask or cost > left:
                continue
            children = recurse(mask | (1 << i), left-cost)
            for (a, c), (b, d) in product(children, repeat=2):
                rows.append((np.where(X[:, i], b, a), cost + np.where(X[:, i], d, c)))
        return rows
    return tuple(np.stack(v) for v in zip(*recurse(0, cap)))


def _direct(laws, pred, spent, price, refs, ref_costs, tau, epsilon):
    """Direct policy-by-(law, obligation) matrix game, independent of Bellman LP."""
    labels = np.arange(2)[None, :, None]
    error = (pred[:, None, :] != labels).astype(float)
    matrices = []
    for j, (r, c) in enumerate(zip(refs, ref_costs)):
        ok = r == labels
        matrices.append(np.einsum('mhx,thx->mt', laws, error*ok) - tau[j])
        if epsilon is not None:
            loss = error - (~ok).astype(float) + price*(spent[:, None, :] - c)
            matrices.append(np.einsum('mhx,thx->mt', laws, loss) + epsilon[j])
    game = np.vstack(matrices)
    m, t = game.shape
    return _lp(np.r_[np.zeros(t), 1.], np.c_[game, -np.ones(m)], np.zeros(m),
               np.array([np.r_[np.ones(t), 0.]]), [1],
               [(0, None)]*t + [(None, None)]).fun


def checks():
    costs = (1, 2)
    for seed in range(4):
        rng = np.random.default_rng(241226 + seed)
        p = rng.dirichlet([2, 2])
        means = rng.integers(10, 91, size=(2, 2)) / 100
        price = rng.uniform(.01, .12)
        for width in (0., .09):
            lo, hi = means - width, means + width
            vertices = [_vertices(a, b) for a, b in zip(lo, hi)]
            laws = np.array(list(product(*vertices))) * p[None, :, None]
            lower = [np.c_[1-b, a] for a, b in zip(lo.T, hi.T)]
            upper = [np.c_[1-a, b] for a, b in zip(lo.T, hi.T)]
            for name, cap, pre in [('free', 3, (0, 0)), ('ordered', 3, (0, 1)),
                                   ('limited', 2, (0, 0))]:
                pred, spent = _trees(costs, cap, pre)
                idx = rng.choice(len(pred), size=2, replace=False)
                refs, rc = pred[idx], spent[idx]
                tau = np.array([.03, .07])
                for eps in (None, np.array([.02, .04])):
                    sol = solve(p, lower, upper, costs, cap, price, refs, rc, tau, eps, pre)
                    direct = _direct(laws, pred, spent, price, refs, rc, tau, eps)
                    gap = abs(sol['value'] - direct)
                    if gap > TOL:
                        raise ArithmeticError(f'Direct game differs by {gap}')
                    yield dict(seed=241226+seed, width=width, workflow=name, cap=cap,
                               mode='harm' if eps is None else 'combined', trees=len(pred),
                               laws=len(laws), states=sol['states'], lp=sol['value'],
                               direct=direct, gap=gap, residual=sol['residual'])


def modular():
    """Two uniform messages and k shifted modular references, no thresholds."""
    for k in range(2, 6):
        X = np.array(list(product(range(k), repeat=2)))
        d = len(X)
        R = (np.arange(k)[:, None] + X.sum(1)) % k
        bands = [np.full((k, k), 1/k)] * 2
        sol = solve(np.full(k, 1/k), bands, bands, [1, 1], 2, 0,
                    R, np.full_like(R, 2), 0.)
        # If Nature moves first with a single law, a least favourable
        # law mixes two modular shifts uniformly. Solve the full-information
        # response explicitly (one probability vector per message pair).
        law = .5/d * ((np.arange(k)[:, None] == R[0]).astype(float)
                       + (np.arange(k)[:, None] == R[1]))
        for i in range(2):
            np.testing.assert_allclose(law @ np.eye(k)[X[:, i]], 1/k**2)
        harm = law[R, np.arange(d)][:, :, None] * (R[:, :, None] != np.arange(k))
        oracle = _lp(np.r_[np.zeros(k*d), 1], np.c_[harm.reshape(k, -1), -np.ones(k)],
                     np.zeros(k), np.c_[np.repeat(np.eye(d), k, axis=1), np.zeros(d)],
                     np.ones(d)).fun
        np.testing.assert_allclose([sol['value'], oracle], [1-1/k, .25], atol=TOL, rtol=0)
        yield dict(k=k, states=sol['states'], variables=sol['variables'],
                   robust_lp=sol['value'], robust_formula=1-1/k,
                   known_law_witness_lp=oracle, known_law_formula=.25,
                   gap=sol['value']-oracle, residual=sol['residual'])


def ratio():
    """Two panels with one fixed and one free singleton for each main class.

    The extra symbol m identifies class 2, of prior mass 0.1. In combined
    mode both reference panels are always bought. With epsilon=tau=0 the
    excess priced loss is bounded by the associated harm on every atom.
    """
    p = np.array([.45, .45, .10])
    for m in range(2, 7):
        X = np.array(list(product(range(m+1), repeat=2)))
        a, b = X.T
        d = len(X)
        lo = np.zeros((2, 3, m+1))
        lo[0, 0, :m] = lo[1, 1, :m] = 1/m
        lo[:, 2, m] = 1
        hi = lo.copy()
        hi[0, 1, :m] = hi[1, 0, :m] = 1
        j = np.arange(m)[:, None]
        R = np.where(b == j, 0, np.where(a == j, 1, 2))
        # A worst single law puts equal class-0 and class-1 mass on
        # each off-diagonal ordinary pair, with the remaining mass at (m,m).
        law = np.zeros((3, d))
        law[:2, (a != b) & (a < m) & (b < m)] = .45/(m*(m-1))
        law[2, -1] = .10
        for i in range(2):
            marg = (law @ np.eye(m+1)[X[:, i]]) / p[:, None]
            if (marg < lo[i]-TOL).any() or (marg > hi[i]+TOL).any():
                raise ArithmeticError('Infeasible single-law witness')
        # Direct full-information response for this witness. The reference
        # and the full-information response have identical spend.
        correct = law[R, np.arange(d)][:, :, None]
        harm = correct * (R[:, :, None] != np.arange(3))
        excess = correct - law.T[None, :, :]
        for mode, eps in [('harm', None), ('combined', 0.)]:
            sol = solve(p, lo, hi, [1, 1], 2, .1, R, np.full_like(R, 2), 0., eps)
            payoffs = harm if eps is None else np.concatenate([harm, excess])
            rows = len(payoffs)
            oracle = _lp(np.r_[np.zeros(3*d), 1],
                         np.c_[payoffs.reshape(rows, -1), -np.ones(rows)], np.zeros(rows),
                         np.c_[np.repeat(np.eye(d), 3, axis=1), np.zeros(d)], np.ones(d)).fun
            expected = .45*(m-1)/m
            np.testing.assert_allclose([sol['value'], oracle, sol['value']/oracle],
                                       [expected, .45/m, m-1], atol=TOL, rtol=0)
            yield dict(m=m, mode=mode, prior_extra=p[2], states=sol['states'],
                       variables=sol['variables'], robust_lp=sol['value'],
                       robust_formula=expected, known_law_witness_lp=oracle,
                       known_law_formula=.45/m, ratio=sol['value']/oracle,
                       ratio_formula=m-1, residual=sol['residual'])


def main():
    OUT.mkdir(exist_ok=True)
    runs = [('checks', checks), ('modular', modular), ('ratio', ratio)]
    for name, fn in runs:
        rows = list(fn())
        with (OUT / f'robust_family_{name}.csv').open('w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
        print(name, len(rows), 'max residual', max(r['residual'] for r in rows))
        if name == 'checks':
            print('max direct game gap', max(r['gap'] for r in rows))
        else:
            for row in rows:
                print(row)


if __name__ == '__main__':
    main()

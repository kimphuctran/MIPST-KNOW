"""Exact simultaneous protection by local tables tagged by incumbent leaves.

The name "pool" denotes the finite pool of protected *incumbents*. Candidate
actions span every legal tree. This implementation never enumerates complete
response vectors except in the independent small-instance check.

Run: python study/pool.py
Outputs: study/results/pool_{checks,scale}.csv
Requires Python >=3.10, scipy, numpy and robust_family.py from this directory.
"""
from collections import defaultdict
from functools import lru_cache
from itertools import combinations, product
from math import prod
from pathlib import Path
from time import perf_counter
import argparse
import csv
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
from robust_family import _histories

OUT = Path(__file__).resolve().parent / 'results'


def _pick(x, cols):
    return tuple(x[i] for i in cols)


def _atoms(cols, sizes):
    return product(*(range(sizes[i]) for i in cols))


def _known(x):
    return tuple(i for i, v in enumerate(x) if v >= 0)


def _lp(c, A, E, rhs, bounds, b=None):
    if b is None:
        b = np.zeros(A.shape[0])
    z = linprog(c, A_ub=A, b_ub=b, A_eq=E, b_eq=rhs, bounds=bounds,
                method='highs', options={'primal_feasibility_tolerance':1e-9,
                                         'dual_feasibility_tolerance':1e-9})
    if not z.success:
        raise ArithmeticError(z.message)
    return z


def _mat(rows, n):
    i, j, v = [], [], []
    for r, terms in enumerate(rows):
        for a, b in terms:
            if b:
                i.append(r)
                j.append(a)
                v.append(b)
    return coo_matrix((v,(i,j)),shape=(len(rows),n)).tocsr()


def decompose(n, scopes):
    """Min-fill elimination, maximal bags, then max-overlap spanning tree.

    The resulting representation is exact regardless of the heuristic order.
    No claim is made that the width is minimal.
    """
    adj = {i:set() for i in range(n)}
    for scope in scopes:
        for i,j in combinations(scope,2):
            adj[i].add(j)
            adj[j].add(i)
    cliques = []
    while adj:
        def score(i):
            nb = adj[i]
            return sum(b not in adj[a] for a,b in combinations(nb,2)), len(nb), i
        i = min(adj,key=score)
        nb = adj.pop(i)
        cliques.append(frozenset({i}|nb))
        for j in nb:
            adj[j].discard(i)
            adj[j].update(nb-{j})
    maximal = [b for b in cliques if not any(b < d for d in cliques)]
    root = maximal[0]
    groups, links = [root], []
    remaining = set(maximal[1:])
    # Prim's algorithm with deterministic tie breaking.
    best = {d:(len(d & root), 0) for d in remaining}
    while remaining:
        child = min(remaining,key=lambda d:(-best[d][0],tuple(sorted(d))))
        u = best[child][1]
        v = len(groups)
        links.append((u,v,tuple(sorted(groups[u] & child))))
        groups.append(child)
        remaining.remove(child)
        for d in remaining:
            if len(d & child) > best[d][0]:
                best[d] = len(d & child),v
    # In a tree, k occurrences of a variable form a connected subtree iff
    # the induced subgraph has k-1 edges.
    for i in range(n):
        assert sum(i in b for b in groups) == 1+sum(i in s for _,_,s in links)
    assert all(any(set(a) <= b for b in groups) for a in scopes)
    return [tuple(sorted(b)) for b in groups], links


def _validate(p, sizes, refs, moments):
    assert len(sizes) >= 1 and min(sizes) > 0 and min(p) >= 0 and abs(sum(p)-1)<1e-10
    for leaves in refs:
        # A leaf is a partial assignment (-1 for an unrevealed panel), a
        # terminal prediction, and a cost. Its cylinder must be disjoint
        # from every other leaf and the cylinders must cover all outcomes.
        mass = 0
        for x,a,cost in leaves:
            assert len(x)==len(sizes) and 0<=a<len(p) and cost >= 0
            assert all(-1<=v<s for v,s in zip(x,sizes))
            mass += prod(s for v,s in zip(x,sizes) if v<0)
        assert mass == prod(sizes)
        for (x,_,_),(y,_,_) in combinations(leaves,2):
            assert any(a>=0 and b>=0 and a!=b for a,b in zip(x,y))
    for scope,(lo,hi) in moments.items():
        assert sorted(set(scope))==list(scope) and scope and min(scope)>=0 and max(scope)<len(sizes)
        assert lo.shape == hi.shape == (len(p),prod(_pick(sizes,scope)))
        assert np.all((0<=lo)&(lo<=hi)&(hi<=1))
        assert np.all(lo.sum(1)<=1+1e-9) and np.all(hi.sum(1)>=1-1e-9)


def obligations(refs,tau,epsilon):
    return [(kind,j,float(t)) for kind,target in [('harm',tau),('gap',epsilon)]
            if target is not None
            for j,t in enumerate(np.broadcast_to(target,(len(refs),)))]


def histories(sizes, costs, budget, prereq, groups=None):
    """Enumerate assignments in topological order, respecting optional lock-in."""
    if groups is None:
        return _histories(sizes,costs,budget,prereq)
    assert len(groups)==len(sizes)
    states = [(-1,)*len(sizes)]
    ids = {states[0]:0}
    edges = []
    for state in states:
        known = _known(state)
        mask = sum(1<<j for j in known)
        spent = sum(costs[j] for j in known)
        options = {}
        for i,size in enumerate(sizes):
            if (state[i]!=-1 or spent+costs[i]>budget or
                prereq[i]&mask!=prereq[i] or
                (known and groups[known[0]]!=groups[i])):
                continue
            options[i] = []
            for v in range(size):
                child = state[:i]+(v,)+state[i+1:]
                if child not in ids:
                    ids[child] = len(states)
                    states.append(child)
                options[i].append(ids[child])
        edges.append(options)
    return states,edges


def variable_count(sizes, k, bags, refs, obs, states, untagged=(), correctness=()):
    """Count LP columns before generating any leaf-indexed assignment table."""
    cell_count = 0
    for d, (_, j, _) in enumerate(obs):
        if d in correctness:
            cell_count += 2*sum(prod(int(sizes[i]) for i in bag) for bag in bags)
        elif d in untagged:
            cell_count += sum(prod(int(sizes[i]) for i in bag) for bag in bags)
        else:
            cell_count += sum(prod(int(sizes[i]) for i in bag if leaf[i] < 0)
                              for leaf, _, _ in refs[j] for bag in bags)
    return int(states)+len(obs)+int(k)*cell_count


def solve(prior, sizes, costs, budget, prereq, refs, moments,
          price=.01, tau=0., epsilon=None, groups=None, bag_limit=1000000, column_limit=None,
          untag_prices=False, bit_harm=False):
    """Maximise the worst-law lower bound and recover a minimising policy.

    moments[scope] = (lower,upper) gives class-conditional bounds, sorted
    scope and lexicographic assignments. Reference leaves are triples
    (partial assignment, prediction, cost). The reference label need not
    be the posterior mode. A general leaf partition can also represent a
    fixed reference from a different workflow. If groups is a vector of group
    identifiers, the first acquisition commits the candidate to its group.
    Set untag_prices=True to use plain bag marginals in every priced-loss
    block whose reference leaf scopes fit in existing bags. This criterion
    tests containment directly, independently of reference path legality.
    Set bit_harm=True to index harm blocks by a binary correctness tag
    instead of the leaf, provided all leaf scopes fit in existing bags
    and the new table has strictly fewer raw columns. All other blocks
    retain the original leaf-indexed representation.
    """
    tic = perf_counter()
    p = np.asarray(prior)
    k,n = len(p),len(sizes)
    _validate(p,sizes,refs,moments)
    assert len(costs)==len(prereq)==n and min(costs)>0 and budget>=0 and price>=0
    S,edges = histories(sizes,costs,budget,prereq,groups)
    scopes = {_known(x) for x in S} | set(moments)
    bags,links = decompose(n,scopes)
    if max(prod(_pick(sizes,b)) for b in bags)>bag_limit:
        raise ValueError('Dense scope graph: bag size exceeds configured limit')
    owner = {a:next(i for i,b in enumerate(bags) if set(a)<=set(b)) for a in scopes}
    obs = obligations(refs,tau,epsilon)
    L = len(obs)
    assert L>0
    # For type 2, the comparator loss is additive across leaf events.
    # A distinct bag may be used for each event. No scope is added to
    # the graph. Use the original tagged formulation if a scope is absent.
    untagged = {}
    correctness = {}
    if untag_prices or bit_harm:
        raw = sum(prod(int(sizes[i]) for i in bag) for bag in bags)
        for d,(kind,j,_) in enumerate(obs):
            if kind=='gap' and not untag_prices:
                continue
            if kind=='harm':
                if not bit_harm:
                    continue
                tagged = sum(prod(int(sizes[i]) for i in bag if leaf[i] < 0)
                             for leaf, _, _ in refs[j] for bag in bags)
                if tagged <= 2*raw:
                    continue
            placement = []
            for x,_,_ in refs[j]:
                scope = _known(x)
                u = owner.get(scope)
                if u is None:
                    u = next((i for i,b in enumerate(bags) if set(scope)<=set(b)), None)
                if u is None:
                    break
                placement.append((u,scope,_pick(x,scope)))
            else:
                if kind=='gap':
                    untagged[d] = placement
                else:
                    correctness[d] = placement
    predicted = variable_count(sizes,k,bags,refs,obs,len(S),untagged,correctness)
    if column_limit is not None and predicted > column_limit:
        raise ValueError(f'Predicted {predicted} LP columns exceed limit {column_limit}')
    # Cell record = (local assignment, leaf index, start of the k columns).
    # Contradictory assignments are omitted. The same leaf tag b appears on
    # every bag, but we need only one reference's tags in each obligation.
    cells = {}
    col = L
    for d,(_,j,_) in enumerate(obs):
        # A single unrestricted cylinder implements an untagged block.
        if d in untagged or d in correctness:
            # One unrestricted copy for prices, two copies for the
            # binary harm tag. Incompatible values are fixed below.
            index = [((-1,)*n, None, None)]*(2 if d in correctness else 1)
        else:
            index = refs[j]
        for u,bag in enumerate(bags):
            block = []
            for b,(leaf,_,_) in enumerate(index):
                grid = [(leaf[i],) if leaf[i]>=0 else range(sizes[i]) for i in bag]
                for x in product(*grid):
                    block.append((x,b,col))
                    col += k
            cells[d,u] = block
    start,width = col,col+len(S)
    assert width == predicted
    bounds = [(0,None)]*start+[(None,None)]*len(S)
    c = np.zeros(width)
    c[start] = -1
    eq = [[(d,1.) for d in range(L)]]
    ub = []

    @lru_cache(None)
    def by_pattern(d,u,scope):
        keep = [bags[u].index(i) for i in scope]
        tab = defaultdict(list)
        for x,b,g in cells[d,u]:
            tab[_pick(x,keep)].append((b,g))
        return tab

    # Nature sets the weights, then a single unknown law within each
    # obligation. Class masses are fixed; leaf masses are endogenous.
    for d,(kind,j,tgt) in enumerate(obs):
        leaves = refs[j]
        for h in range(k):
            eq.append([(d,-p[h])] + [(g+h,1.) for _,_,g in cells[d,0]])
        if d in correctness:
            # The unique leaf of a complete tuple identifies the true
            # correctness bit in its assigned bag. The separator rows
            # for each (class,bit) carry this bit through the whole tree.
            for (u,scope,val),(_,a,_) in zip(correctness[d],leaves):
                for bit,g in by_pattern(d,u,scope)[val]:
                    for h in range(k):
                        if bit!=int(h==a):
                            bounds[g+h] = (0,0)
            for _,_,g in cells[d,0]:
                c[g:g+k] = tgt
        elif d in untagged:
            # The solver minimises the negative game objective. Sum
            # (incumbent error + fee - saving) once per realised leaf.
            for (u,scope,val),(_,a,fee) in zip(untagged[d],leaves):
                for _,g in by_pattern(d,u,scope)[val]:
                    for h in range(k):
                        c[g+h] += (a!=h)+price*fee-tgt
        else:
            for _,b,g in cells[d,0]:
                _,a,fee = leaves[b]
                for h in range(k):
                    c[g+h] = tgt if kind=='harm' else (a!=h)+price*fee-tgt
        for u,v,separator in links:
            left,right = by_pattern(d,u,separator),by_pattern(d,v,separator)
            # Runs over leaf-consistent assignments to the separator.
            for val in sorted(left.keys() | right.keys()):
                terms = defaultdict(list)
                for b,g in left[val]:
                    terms[b].append((g,1.))
                for b,g in right[val]:
                    terms[b].append((g,-1.))
                for row in terms.values():
                    for h in range(k):
                        eq.append([(g+h,w) for g,w in row])
        for a,(lo,hi) in moments.items():
            block = by_pattern(d,owner[a],a)
            exact = np.array_equal(lo,hi)
            for i,val in enumerate(_atoms(a,sizes)):
                if exact and i==lo.shape[1]-1:
                    # Inferred from the class total.
                    continue
                for h in range(k):
                    terms = [(g+h,1.) for _,g in block[val]]
                    if exact:
                        eq.append(terms+[(d,-p[h]*lo[h,i])])
                    else:
                        ub.append(terms+[(d,-p[h]*hi[h,i])])
                        ub.append([(g,-1.) for g,_ in terms]+[(d,p[h]*lo[h,i])])
    first = len(ub)
    owners = []
    for s,state in enumerate(S):
        scope = _known(state)
        val = _pick(state,scope)
        stops = [[(start+s,1.)] for _ in range(k)]
        cost_cells = []
        for d,(kind,j,_) in enumerate(obs):
            here = by_pattern(d,owner[scope],scope)[val]
            for b,g in here:
                if d in correctness and b==0:
                    continue
                labelled = kind=='harm' and d not in correctness
                ref = refs[j][b][1] if labelled else None
                for h in range(k):
                    if labelled and ref!=h:
                        continue
                    if kind=='gap':
                        cost_cells.append(g+h)
                    for a in range(k):
                        if a!=h:
                            stops[a].append((g+h,-1.))
        for a,row in enumerate(stops):
            ub.append(row)
            owners.append((s,a))
        for i,children in edges[s].items():
            ub.append([(start+s,1.)]+[(start+v,-1.) for v in children]+
                      [(g,-price*costs[i]) for g in cost_cells])
            owners.append((s,k+i))
    A,E = _mat(ub,width),_mat(eq,width)
    rhs = np.r_[1.,np.zeros(len(eq)-1)]
    build = perf_counter()-tic
    sol = _lp(c,A,E,rhs,bounds)
    elapsed = perf_counter()-tic
    # Negative dual marginals on the Bellman rows are the primal flow,
    # conditional on a compatible tuple. Each purchase sends its whole flow
    # to every possible child; zero-flow states can be ignored.
    z = np.maximum(0.,-sol.ineqlin.marginals[first:])
    reach = np.zeros(len(S))
    reach[0] = 1.
    flow = np.zeros((len(S),k+n))
    for (s,a),v in zip(owners,z):
        flow[s,a] = v
        if a>=k:
            reach[edges[s][a-k]] += v
    policy = {state:flow[s]/flow[s].sum() for s,state in enumerate(S) if flow[s].sum()>1e-12}
    # Reconstruct the action flows of the normalised policy in topological
    # order. A state below the numerical cutoff defaults to label zero.
    # Each purchase sends its whole mass to every compatible child.
    actual = np.zeros_like(flow)
    entered = np.zeros(len(S))
    entered[0] = 1.
    for s,state in enumerate(S):
        if state in policy:
            actual[s] = entered[s]*policy[state]
        else:
            actual[s,0] = entered[s]
        for i,children in edges[s].items():
            entered[children] += actual[s,k+i]
    fixed_flow = np.array([actual[s,a] for s,a in owners])
    # Fix these flows and maximise over the scaled local masses again,
    # including the bounds defining the binary tag, without Bellman rows.
    sep_c = c[:start]+A[first:,:start].T@fixed_flow
    check = _lp(sep_c,A[:first,:start],E[:,:start],rhs,bounds[:start] if correctness else (0,None))
    resid = max(abs(sol.fun-check.fun),np.max(abs(flow.sum(1)-reach)),
                np.max(abs(fixed_flow-z)),
                np.max(abs(E@sol.x-rhs)),np.max(A@sol.x),-sol.x[:start].min())
    if correctness:
        fixed = [i for i in range(start) if bounds[i][1]==0]
        resid = max(resid,np.abs(sol.x[fixed]).max(),np.abs(check.x[fixed]).max())
    if resid>1e-7:
        raise ArithmeticError(resid)
    stats = dict(n=n,states=len(S),bags=len(bags),treewidth=max(map(len,bags))-1,
                 obligations=L,leaves=sum(map(len,refs)),variables=width,
                 full_variables=len(S)+L*(1+k*prod(sizes)),
                 equalities=E.shape[0],inequalities=A.shape[0],nonzeros=E.nnz+A.nnz,
                 value=-sol.fun,primal=-check.fun,residual=resid,build_s=build,
                 solve_s=elapsed-build,verify_s=perf_counter()-tic-elapsed,
                 purchased_panels=int(np.sum(flow[:,k:].max(0)>1e-9)),
                 mixed_states=int(sum(np.sum(x>1e-9)>1 for x in policy.values())))
    by_pattern.cache_clear()
    if bit_harm:
        stats['bit_harm'] = len(correctness)
        stats['fixed_zeros'] = len(fixed) if correctness else 0
    if untag_prices:
        stats['untagged_prices'] = len(untagged)
    return dict(stats=stats,policy=policy,weights=sol.x[:L])


def full(prior,sizes,costs,budget,prereq,refs,moments,price=.01,tau=0.,
         epsilon=None,groups=None):
    """Independent, exponentially sized primal policy LP for validation.

    Realization flows are the decision variables. For every obligation the
    dual of Nature's moment LP prices the *complete* outcomes. No leaf tags,
    separators, Bellman multipliers or posterior transitions are used.
    """
    tic = perf_counter()
    p = np.asarray(prior)
    K,n = len(p),len(sizes)
    X = list(_atoms(range(n),sizes))
    obs = obligations(refs,tau,epsilon)
    states,edges = histories(sizes,costs,budget,prereq,groups)
    options = [(s,a) for s,ed in enumerate(edges)
               for a in list(range(K))+[K+i for i in ed]]
    eq = [[] for _ in states]
    for v,(s,a) in enumerate(options):
        eq[s].append((v,1.))
        if a>=K:
            for t in edges[s][a-K]:
                eq[t].append((v,-1.))
    compatible = []
    for x in X:
        compatible.append([(v,a,sum(costs[i] for i in _known(states[s])))
                           for v,(s,a) in enumerate(options)
                           if a<K and all(u<0 or u==w for u,w in zip(states[s],x))])
    t = len(options)
    bounds = [(0,None)]*t+[(None,None)]
    ub,rhs = [],[]
    for kind,j,target in obs:
        avg = [(t,-1.)]
        table = []
        for x in X:
            labels = [(a,f) for leaf,a,f in refs[j]
                      if all(v<0 or v==b for v,b in zip(leaf,x))]
            assert len(labels)==1
            table.append(labels[0])
        for h in range(K):
            intercept = len(bounds)
            bounds.append((None,None))
            avg.append((intercept,p[h]))
            cover = [[(intercept,-1.)] for _ in X]
            for a,(lo,hi) in moments.items():
                for i,val in enumerate(_atoms(a,sizes)):
                    z = len(bounds)
                    bounds.extend([(0,None)]*2)
                    avg.extend([(z,p[h]*hi[h,i]),(z+1,-p[h]*lo[h,i])])
                    for u,x in enumerate(X):
                        if _pick(x,a)==val:
                            cover[u].extend([(z,-1.),(z+1,1.)])
            for u,(label,fee) in enumerate(table):
                if kind=='harm':
                    cover[u].extend((v,float(a!=h and label==h)) for v,a,_ in compatible[u])
                    rhs.append(target)
                else:
                    cover[u].extend((v,(a!=h)+price*spend) for v,a,spend in compatible[u])
                    rhs.append((label!=h)+price*fee-target)
                ub.append(cover[u])
        ub.append(avg)
        rhs.append(0.)
    total = len(bounds)
    c = np.zeros(total)
    c[t] = 1.
    z = _lp(c,_mat(ub,total),_mat(eq,total),np.r_[1.,np.zeros(len(states)-1)],bounds,rhs)
    return z.fun,perf_counter()-tic


def synthetic(n,seed=1224,info='single',width=0.):
    """Binary routing test followed by a hub and at most one local test.

    The first three hubs anchor the references. All n tests are available
    to the candidate. A latent binary regime creates a coherent population
    used only to define marginal information and fit the reference labels.
    """
    assert n>=7 and info in ('single','pairs')
    rng = np.random.default_rng(seed)
    p = np.array([.50,.50])
    root = 0
    hubs = list(range(1,n-1,2))
    kids = {h:[h+1] for h in hubs}
    if n%2==0:
        kids[hubs[-1]].append(n-1)
    costs = [1]*n
    pre = [0]*n
    for h in hubs:
        costs[h] = 2
        pre[h] = 1<<root
        for i in kids[h]:
            pre[i] = 1<<h
    # Conditional on class and regime, the binary reports are independent.
    # A hub is more useful on one side of the routing test. Vary quality
    # across locations independently of the evaluation procedure.
    P = np.empty((n,2,2))
    P[root] = [[.1,.9],[.1,.9]]
    for j,h in enumerate(hubs):
        for i in [h]+kids[h]:
            for y in range(2):
                for r in range(2):
                    good = r==(j%2)
                    # Later hubs progressively improve both regimes. This
                    # avoids benchmarking a menu expanded only with weak
                    # panels. Reference procedures always use hubs 0--2.
                    if j<3:
                        acc = rng.uniform(.78,.90) if good else rng.uniform(.51,.68)
                    else:
                        progress = (j-2)/(j+7)
                        acc = (.88 if good else .63)+(.14 if good else .28)*progress
                        acc = min(.995,acc+rng.uniform(-.01,.01))
                    P[i,y,r] = acc if y==1 else 1-acc
    def conditional(a,x):
        z = np.ones((2,2))
        for i,t in zip(a,x):
            z *= P[i] if t else 1-P[i]
        return z.mean(1)
    size = [2]*n
    if info=='single':
        scopes = [(i,) for i in range(n)]
    else:
        scopes = sorted({a for h in hubs for j in kids[h]
                         for a in combinations((root,h,j),2)})
    moments = {}
    for a in scopes:
        q = np.stack([conditional(a,x) for x in _atoms(a,size)],axis=1)
        moments[a] = (np.maximum(q-width,0.),np.minimum(1.,q+width))
    refs = []
    for j in range(3):
        leaves = []
        for r in range(2):
            h = hubs[(j+r)%3]
            child = kids[h][0]
            for a in range(2):
                # Stop on positive or negative evidence as specified by j.
                # For j=2 use the local report on both branches.
                stop = j<2 and a==j
                scope = (root,h) if stop else (root,h,child)
                for z in [None] if stop else (0,1):
                    val = (r,a) if stop else (r,a,z)
                    x = [-1]*n
                    for i,b in zip(scope,val):
                        x[i] = b
                    label = int(np.argmax(p*conditional(scope,val)))
                    leaves.append((tuple(x),label,3 if stop else 4))
        refs.append(leaves)
    return dict(prior=p,sizes=size,costs=costs,budget=4,prereq=pre,
                refs=refs,moments=moments,price=.015)


def save(name,rows):
    OUT.mkdir(exist_ok=True)
    with (OUT/f'pool_{name}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def checks():
    rows = []
    for n in (7,8):
        for width in (0.,.015):
            for info in ('single','pairs'):
                args = synthetic(n,seed=1224+n,info=info,width=width)
                for mode in ('harm','combined','gap'):
                    eps = None if mode=='harm' else [.001,.003,.005]
                    tau = .0 if mode=='harm' else [.03,.04,.05] if mode=='combined' else None
                    stats = solve(**args,tau=tau,epsilon=eps)['stats']
                    value,secs = full(**args,tau=tau,epsilon=eps)
                    gap = abs(stats['value']-value)
                    if gap>1e-8:
                        raise ArithmeticError(gap)
                    rows.append(dict(info=info,mode=mode,width=width,
                                     full=value,gap=gap,full_s=secs,**stats))
    save('checks',rows)
    print('Independent full-table checks',len(rows),'max gap',max(r['gap'] for r in rows))


def scale(sizes):
    rows = []
    for n in sizes:
        for info in ('single','pairs'):
            args = synthetic(n,info=info)
            for mode in ('harm','combined'):
                tau,eps = (0.,None) if mode=='harm' else (.04,0.)
                stats = solve(**args,tau=tau,epsilon=eps)['stats']
                rows.append(dict(seed=1224,info=info,mode=mode,**stats))
                print(n,info,mode,stats['variables'],round(stats['value'],7),
                      'wall',round(sum(stats[x+'_s'] for x in ['build','solve','verify']),3),
                      'panels used',stats['purchased_panels'],flush=True)
        for a,b in zip(rows[-4:-2],rows[-2:]):
            assert b['value']<=a['value']+1e-7
    save('scale',rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sizes',nargs='+',type=int,default=[15,20,30,60])
    args = parser.parse_args()
    checks()
    scale(args.sizes)


if __name__=='__main__':
    main()

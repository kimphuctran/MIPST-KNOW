"""Reproduce the comparison of leaf, price and correctness representations.

From the replication root, run python study/price_blocks.py for the
experiments or python study/price_blocks.py --check for offline checks.
Fixed problem instances and solver tolerances. No remote data required.
"""
import argparse
from itertools import product
from pathlib import Path
import os
for key in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[key]='1'
import numpy as np
import pandas as pd
import scipy
import platform
from pool import solve, full, synthetic
from leaf_scaling import instance

OUT = Path(__file__).resolve().parent/'results'
SIZES = (15, 20, 30, 60)
SEED = 251226
REPS = 5
TOL = 1e-8
FAMILY = ['tagged','prices','both']


def run(args, variant):
    return solve(**args, untag_prices=variant!='tagged', bit_harm=variant=='both')


def small_instance(width):
    # The candidate can buy one test. Each reference uses two tests.
    # Only the first reference's leaf scopes are covered by an existing
    # bag. Test 2 has a non-binary alphabet. Test 3 is isolated.
    sizes = [2,3,2]
    prior = np.array([.2,.3,.5])
    def ref(i,j):
        leaves = []
        for v,u in product(range(sizes[i]),range(sizes[j])):
            leaf = [-1]*3
            leaf[i],leaf[j] = v,u
            leaves.append((tuple(leaf),(v+u)%3,2))
        return leaves
    joint = np.random.default_rng(2026).dirichlet(np.ones(6),size=3)
    return dict(prior=prior,sizes=sizes,costs=[1]*3,budget=1,
                prereq=[0]*3,refs=[ref(0,1),ref(1,2)],
                moments={(0,1):(np.maximum(0,joint-width),np.minimum(1,joint+width))},
                price=.06)


def settings():
    for n,w,info in product([7,8],[0.,.015],['single','pairs']):
        yield 'router',n,w,info,synthetic(n,seed=1224+n,info=info,width=w),3
    for w in [0.,.015]:
        yield 'outside_menu',3,w,'pairs',small_instance(w),1


def policy_check(args,policy):
    """Integrate the policy for each tuple, then maximise on full atoms.

    These small checks use prerequisite masks and no group lock. The
    empirical sizes in compare_sizes are intentionally not enumerated.
    """
    from scipy.optimize import linprog
    assert args.get('groups') is None
    sizes,p,price = [args[i] for i in ('sizes','prior','price')]
    n,k = len(sizes),len(p)
    X = np.array(list(product(*(range(r) for r in sizes))))
    probs = np.zeros((len(X),k))
    spend = np.zeros(len(X))
    def walk(state,ids,w):
        if not len(ids) or not w:
            return
        mask = sum(1<<j for j,z in enumerate(state) if z>=0)
        fee = sum(c for j,c in enumerate(args['costs']) if state[j]>=0)
        assert fee<=args['budget']
        act = policy.get(state)
        if act is None:
            assert w<1e-7
            probs[ids,0] += w
            spend[ids] += w*fee
            return
        probs[ids] += w*act[:k]
        spend[ids] += w*act[:k].sum()*fee
        for i in np.flatnonzero(act[k:]):
            assert state[i]<0 and mask & args['prereq'][i]==args['prereq'][i]
            for z in range(sizes[i]):
                next_state = state[:i]+(z,)+state[i+1:]
                walk(next_state,ids[X[ids,i]==z],w*act[k+i])
    walk((-1,)*n,np.arange(len(X)),1.)
    assert np.max(abs(probs.sum(1)-1))<1e-9
    A,lo,hi = [],[],[]
    for scope,(left,right) in args['moments'].items():
        dims = tuple(sizes[i] for i in scope)
        loc = np.ravel_multi_index(tuple(X[:,scope].T),dims)
        A.extend(np.eye(int(np.prod(dims)))[loc].T)
        lo.extend(left.T)
        hi.extend(right.T)
    A = np.asarray(A)
    b = np.concatenate([hi,-np.asarray(lo)],axis=0)
    A = np.vstack([A,-A])
    vals = []
    for j,ref in enumerate(args['refs']):
        decision = np.full(len(X),-1)
        cost = np.zeros(len(X))
        for pattern,a,v in ref:
            s = np.array(pattern)
            ids = ((s<0)|(X==s)).all(axis=1)
            assert np.all(decision[ids]==-1)
            decision[ids] = a
            cost[ids] = v
        assert np.all(decision>=0)
        for what in ['tau','epsilon']:
            if args[what] is None: continue
            t = np.broadcast_to(args[what],(len(args['refs']),))[j]
            total = 0.
            for h in range(k):
                error = 1-probs[:,h]
                y = (error*(decision==h)-t if what=='tau' else
                     error-(decision!=h)+price*(spend-cost)+t)
                z = linprog(-y,A_ub=A,b_ub=b[:,h],A_eq=np.ones((1,len(X))),
                            b_eq=[1.],method='highs',options={
                                'primal_feasibility_tolerance':1e-9,
                                'dual_feasibility_tolerance':1e-9})
                assert z.success
                total -= p[h]*z.fun
            vals.append(total)
    return max(vals)


def compare_small():
    rows = []
    for case,n,w,info,args,count in settings():
        m = len(args['refs'])
        for mode in ('harm','combined','gap'):
            eps = None if mode=='harm' else [.001,.003,.005][:m]
            tau = .0 if mode=='harm' else [.03,.04,.05][:m] if mode=='combined' else None
            args.update(epsilon=eps,tau=tau)
            outputs = [run(args,v) for v in FAMILY]
            a,b,c = [o['stats'] for o in outputs]
            expected = count if eps is not None else 0
            assert b['untagged_prices']==c['untagged_prices']==expected
            assert c['bit_harm']==(count if tau is not None else 0)
            z = full(**args)[0]
            # A separate maximisation on complete tuples verifies the
            # returned policies without using either type of local table.
            separated = [policy_check(args,o['policy']) for o in outputs]
            rows.append(dict(case=case,n=n,width=w,info=info,mode=mode,
                             untagged=expected,bits=c['bit_harm'],full=z,
                             tagged=a['value'],prices=b['value'],both=c['value'],
                             tagged_cols=a['variables'],prices_cols=b['variables'],
                             both_cols=c['variables'],fixed_zeros=c['fixed_zeros'],
                             checked_tagged=separated[0],checked_prices=separated[1],
                             checked_both=separated[2],
                             residual=max(a['residual'],b['residual'],c['residual'])))
    return pd.DataFrame(rows)


def experiments():
    base = {}
    for n,info in product(SIZES, ['single','pairs']):
        base[f'router-{n}-{info}'] = dict(**synthetic(n,info=info),tau=.04,epsilon=0.)
    for B,m,k,L in [(2,12,4,4),(2,4,10,4),(3,4,4,8)]:
        base[f'group-{B}-{m}-{k}-{L}'] = instance(B,m,k,L)
    return base


def compare_sizes():
    # One untimed warm-up per formulation. Shuffle instances, then
    # randomise formulation order inside each instance/repetition.
    cases = experiments()
    for variant in FAMILY:
        run(cases['router-15-pairs'],variant)
    rng = np.random.default_rng(SEED)
    rows = []
    for repeat in range(1,REPS+1):
        for case in rng.permutation(list(cases)):
            args = cases[case]
            for rank,variant in enumerate(rng.permutation(FAMILY)):
                s = run(args,variant)['stats']
                rows.append(dict(case=case,repeat=repeat,order=rank+1,variant=variant,
                              n=s['n'],B=args['budget'],m=len(args['refs']),k=len(args['prior']),
                              leaves=s['leaves'],bags=s['bags'],states=s['states'],
                              variables=s['variables'],rows=s['equalities']+s['inequalities'],
                              nonzeros=s['nonzeros'],untagged=s.get('untagged_prices',0),
                              bits=s.get('bit_harm',0),fixed_zeros=s.get('fixed_zeros',0),
                              value=s['value'],separated=s['primal'],residual=s['residual'],build_s=s['build_s'],
                              solve_s=s['solve_s'],verify_s=s['verify_s'],
                              total_s=sum(s[x+'_s'] for x in ('build','solve','verify')),
                              python=platform.python_version(),scipy=scipy.__version__,
                              numpy=np.__version__,seed_order=SEED))
                print(repeat,case,variant,s['variables'],round(rows[-1]['total_s'],4),flush=True)
    return pd.DataFrame(rows)


def summarize(df):
    return df.groupby(['case','variant'],as_index=False).agg(
        n=('n','first'),B=('B','first'),m=('m','first'),k=('k','first'),
        leaves=('leaves','first'),variables=('variables','first'),rows=('rows','first'),
        nonzeros=('nonzeros','first'),fixed_zeros=('fixed_zeros','first'),value=('value','first'),max_residual=('residual','max'),
        repetitions=('repeat','count'),median_build_s=('build_s','median'),
        median_solve_s=('solve_s','median'),median_verify_s=('verify_s','median'),
        median_total_s=('total_s','median'))


def verify():
    small = pd.read_csv(OUT/'price_blocks_small.csv')
    keys = ['case','n','width','info','mode']
    assert len(small)==30 and not small.duplicated(keys).any()
    assert len(small[small.case=='outside_menu'])==6
    expect = np.where(small['mode']=='harm',0,np.where(small.case=='outside_menu',1,3))
    assert np.array_equal(small.untagged.to_numpy(),expect)
    expect_bits = np.where(small['mode']=='gap',0,np.where(small.case=='outside_menu',1,3))
    assert np.array_equal(small.bits.to_numpy(),expect_bits)
    assert (small.tagged_cols>=small.prices_cols).all()
    assert (small.prices_cols>=small.both_cols).all()
    certified = max(abs(small['checked_'+v]-small.full).max() for v in FAMILY)
    assert certified<TOL
    gap = max(abs(small[v]-small.full).max() for v in FAMILY)
    assert gap<TOL and small.residual.max()<1e-7
    runs = pd.read_csv(OUT/'price_blocks_runs.csv')
    med = pd.read_csv(OUT/'price_blocks.csv')
    assert set(runs.case)==set(experiments()) and set(runs.variant)==set(FAMILY)
    assert len(runs)==11*3*REPS and set(runs.repeat)==set(range(1,REPS+1))
    assert not runs.duplicated(['case','repeat','variant']).any()
    assert runs.groupby(['case','repeat']).order.sum().eq(6).all()
    assert (runs.untagged==runs.m*(runs.variant!='tagged')).all()
    assert (runs.bits==runs.m*(runs.variant=='both')).all()
    assert (runs.fixed_zeros==runs.bits*runs.k*8).all()
    assert (runs.value-runs.separated).abs().max()<1e-7
    assert runs.residual.max()<1e-7
    timing = runs[['build_s','solve_s','verify_s']]
    assert timing.min().min()>0
    np.testing.assert_allclose(runs.total_s,timing.sum(axis=1),rtol=0,atol=1.e-10)
    dims = ['variables','rows','nonzeros','states','leaves','bags']
    assert runs.groupby(['case','variant'])[dims].nunique().eq(1).all().all()
    diff = runs.groupby('case').value.agg(lambda v:v.max()-v.min()).max()
    assert diff<TOL
    pd.testing.assert_frame_equal(summarize(runs),med,check_exact=False,atol=1e-10,rtol=1e-10)
    a = runs[runs.variant=='tagged'].set_index(['case','repeat']).sort_index()
    c = runs[runs.variant=='both'].set_index(['case','repeat']).sort_index()
    b = runs[runs.variant=='prices'].set_index(['case','repeat']).sort_index()
    # All bags here contain 3 binary tests. Untagging replaces half
    # the original table columns by m*k*bags*8 variables.
    overhead = a.states+2*a.m
    assert (b.variables == overhead+(a.variables-overhead)//2+8*a.m*a.k*a.bags).all()
    assert (c.variables == overhead+24*a.m*a.k*a.bags).all()
    assert (b.variables>c.variables).all()
    assert (a.variables>b.variables).all()
    assert (a.rows>=b.rows).all() and (a.nonzeros>b.nonzeros).all()
    assert (b.rows>=c.rows).all() and (a.nonzeros>c.nonzeros).all()
    # Fewer columns do not imply fewer matrix entries. At ten classes
    # the bit formulation duplicates more class/decision coefficients
    # than it saves in the two-class examples.
    exceptions = b.index.get_level_values('case')=='group-2-4-10-4'
    assert (b.nonzeros[exceptions] < c.nonzeros[exceptions]).all()
    assert (b.nonzeros[~exceptions] > c.nonzeros[~exceptions]).all()
    print('30 independent full-atom comparisons. Max gap',gap,'max policy gap',certified)
    print(len(runs),'timed solves. Max objective difference',diff,'max residual',runs.residual.max())


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true',help='Check the included files without rerunning the benchmark')
    if not cli.parse_args().check:
        OUT.mkdir(exist_ok=True,parents=True)
        compare_small().to_csv(OUT/'price_blocks_small.csv',index=False)
        runs = compare_sizes()
        runs.to_csv(OUT/'price_blocks_runs.csv',index=False)
        summarize(runs).to_csv(OUT/'price_blocks.csv',index=False)
    verify()

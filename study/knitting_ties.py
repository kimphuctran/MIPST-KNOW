"""Sensitivity of August replay over the near-optimal July policy set.

From the replication root run python study/knitting_ties.py, after
textile_check.py. This program NEVER selects a deployment policy. The
evaluation logs are used only to describe an already defined policy set.
The independent complete-tuple flow LP has one column for each legal action
at each of 208 observable states. Six dual certificates enforce the July
requirements. Each endpoint is checked by solving the six adversarial
problems again as primal probability-table LPs.
"""
from pathlib import Path
from itertools import combinations, product
import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy.sparse import block_diag, csr_matrix, hstack, vstack
from textile_check import inputs, information, PRICE, FEE, X

OUT = Path(__file__).resolve().parent / 'results'
DELTA = 1e-8
TOL = 1e-9
OPT = dict(primal_feasibility_tolerance=1e-10, dual_feasibility_tolerance=1e-10)


def lp(c, A, b, E, d, bounds):
    r = linprog(c, A_ub=A, b_ub=b, A_eq=E, b_eq=d, bounds=bounds,
                method='highs', options=OPT)
    if not r.success:
        raise ArithmeticError(r.message)
    assert np.abs(E@r.x-d).max() < TOL
    assert (A@r.x-b).max() < TOL
    return r


def flows():
    # Coordinates are machine, construction, yarn, stitch. Requiring
    # construction before yarn excludes exactly 48 of the 256 states.
    states = [s for s in product(range(-1,3), repeat=4) if s[2]<0 or s[1]>=0]
    idx = {s:i for i,s in enumerate(states)}
    assert len(states)==208 and idx[(-1,)*4]==0
    actions = [(s,a) for s in states for a in range(7)
               if a<3 or (s[a-3]<0 and (a!=5 or s[1]>=0))]
    e = np.zeros((len(states),len(actions)))
    stop = np.zeros((81,3,len(actions)))
    for i,(s,a) in enumerate(actions):
        e[idx[s],i] = 1
        if a<3:
            match = np.all((np.array(s)==-1)|(X==s),axis=1)
            stop[match,a,i] = 1
        else:
            c = a-3
            for v in range(3):
                child = s[:c]+(v,)+s[c+1:]
                e[idx[child],i] = -1
    cost = FEE*stop.sum(axis=1)@np.diag([sum(j>=0 for j in s) for s,a in actions])
    return csr_matrix(e),np.eye(len(states))[0],stop,cost


def nature(july, scopes, adjust):
    """Primal f(x,h)>=0 with E f=p and A f<=b. One class per tuple column."""
    p = july.sum(axis=0)/july.sum()
    E = np.tile(np.eye(3),(1,len(X)))
    upper, lower, rows = [],[],[]
    for D,(lo,hi) in information(july,scopes,adjust).items():
        code = np.ravel_multi_index(tuple(X[:,D].T),(3,)*len(D))
        for h in range(3):
            for i in range(3**len(D)):
                row = np.zeros_like(july,dtype=float)
                row[code==i,h] = 1
                rows.append(row.ravel())
                lower.append(p[h]*lo[h,i])
                upper.append(p[h]*hi[h,i])
    A = csr_matrix(rows)
    A,b = vstack([A,-A]), np.r_[upper,-np.array(lower)]
    f = july.ravel()/july.sum()
    assert abs(E@f-p).max()<TOL and (A@f-b).max()<TOL
    return A,b,csr_matrix(E),p


def scores(stop,cost,labels,spend):
    """For flows z, F[r]@z gives a score on each (x,h) for obligation r.
    The first three scores are H_j and the last three are J-J_j.
    """
    wrong = stop.sum(axis=1)[:,None,:]-stop
    ans = []
    for kind in ['harm','gap']:
        for j in range(3):
            correct = labels[j,:,None]==np.arange(3)
            if kind=='harm':
                val = correct[:,:,None]*wrong
            else:
                val = wrong + PRICE*cost[:,None,:]
                ref = (~correct) + PRICE*spend[j,:,None]
                val -= ref[:,:,None]*stop.sum(axis=1)[:,None,:]
            ans.append(csr_matrix(val.reshape(243,-1)))
    return ans


def planning_constraints(E,d,F,nature_lp,tau):
    # For each risk, dualise max_f f'Fz. If A f<=b, E0 f=p and
    # f>=0, then A' u+E0' v >= Fz, u>=0, b'u+p'v <= t+threshold.
    A,b,E0,p = nature_lp
    threshold = np.r_[np.full(3,tau),np.zeros(3)]
    m = E.shape[1]
    cover = hstack([A.T,E0.T])
    prices = csr_matrix(np.r_[b,p][None,:])
    U = vstack([hstack([vstack(F),-block_diag([cover]*6),csr_matrix((6*243,1))]),
                hstack([csr_matrix((6,m)),block_diag([prices]*6),-np.ones((6,1))])],format='csr')
    g = np.r_[np.zeros(6*243),threshold]
    R = hstack([E,csr_matrix((len(d),U.shape[1]-m))],format='csr')
    bounds = [(0,None)]*m+([(0,None)]*len(b)+[(None,None)]*3)*6+[(None,None)]
    c = np.zeros(len(bounds))
    c[-1] = 1.
    psi = lp(c,U,g,R,d,bounds).fun
    bounds[-1] = (None,psi+DELTA)
    # A separate free epigraph coordinate permits optimisation of max_j.
    U = hstack([U,csr_matrix((len(g),1))],format='csr')
    R = hstack([R,csr_matrix((len(d),1))],format='csr')
    return U,g,R,d,bounds+[(None,None)],psi,threshold


def envelopes(spec,table,labels,spend,refs,stop,cost,E,d,F,logs):
    menu,method,tau,scopes,adjust = spec
    key = table.loc[(1.,tau,menu,method)]
    nat = nature(logs['July'],scopes,adjust)
    U,g,R,rhs,bounds,psi,offset = planning_constraints(E,d,F,nat,tau)
    assert abs(key.psi-psi)<TOL
    m = E.shape[1]
    A,b,E0,p = nat
    for target in ['August','new_lots']:
        f = logs[target].ravel()/logs[target].sum()
        w = np.vstack([np.asarray(f@Q).ravel() for Q in F])
        def solve(obj, C=None, h=None):
            if C is None:
                L,b0 = U,g
            else:
                extra = hstack([csr_matrix(C),csr_matrix((len(h),len(bounds)-m-1)),
                                -np.ones((len(h),1))])
                L,b0 = vstack([U,extra],format='csr'),np.r_[g,h]
            sol = lp(obj,L,b0,R,rhs,bounds)
            z = sol.x[:m]
            assert abs((stop@z).sum(1)-1).max()<TOL and (cost@z).max()<=1+TOL
            # Recheck the worst planning violation without dual prices.
            val = max(-lp(-(M@z),A,b,E0,p,(0,None)).fun-t for M,t in zip(F,offset))
            assert psi-TOL<=val<=psi+DELTA+TOL,(psi,val)
            return sol.fun
        def extremes(c,shift):
            obj = np.zeros(len(bounds))
            obj[-1] = 1
            low = solve(obj,c,shift)
            obj[-1] = 0
            high = -np.inf
            for row,t in zip(c,shift):
                obj[:m] = -row
                high = max(high,-solve(obj)-t)
            return low,high
        lo,hi = extremes(w[:3],np.zeros(3))
        # The best incumbent is fixed for this target. It suffices to
        # optimise against that incumbent for the price gap.
        jref = (1-logs[target][np.arange(81),labels].sum(axis=1)/logs[target].sum()
                + PRICE*(spend@logs[target].sum(axis=1))/logs[target].sum())
        j = jref.argmin()
        gaplo,gaphi = extremes(w[[3+j]],np.zeros(1))
        zlo,zhi = extremes(w[[0,1,2,3+j]],offset[[0,1,2,3+j]])
        H,gap = key[target+'_H'],key[target+'_gap']
        z = max(H-tau,gap)
        assert lo-TOL<=H<=hi+TOL and gaplo-TOL<=gap<=gaphi+TOL
        assert max(lo-tau,gaplo)-TOL<=zlo<=z+TOL and z<=zhi+TOL
        assert abs(zhi-max(hi-tau,gaphi))<TOL
        yield dict(tau=tau,menu=menu,method=method,target=target,psi=psi,slack=DELTA,
                   H_min=lo,H_returned=H,H_max=hi,gap_min=gaplo,gap_returned=gap,
                   gap_max=gaphi,Z_min=zlo,Z_returned=z,Z_max=zhi)


def run():
    logs,labels,spend,refs = inputs()
    table = pd.read_csv(OUT/'textile_check.csv').set_index(['cap','tau','menu','method'])
    E,d,stop,cost = flows()
    F = scores(stop,cost,labels,spend)
    pairs = [(i,) for i in range(4)]+list(combinations(range(4),2))
    specs = [('pairs','point',.05,pairs,None), ('pairs','band',.05,pairs,198),
             ('pairs','point',.03,pairs,None), ('full','point',.03,[(0,1,2,3)],None)]
    rows = []
    for spec in specs:
        for row in envelopes(spec,table,labels,spend,refs,stop,cost,E,d,F,logs):
            print(row,flush=True)
            rows.append(row)
    result = pd.DataFrame(rows)
    result.to_csv(OUT/'knitting_ties.csv',index=False)
    return result


if __name__=='__main__':
    run()

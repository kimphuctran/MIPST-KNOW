"""Near-optimal policy sensitivity for one-group, two-test binary designs.

Run after prepare.py and benchmark.py, supplying the prepared archive
directory. This is a separate primal LP using group assignments and a
reference-correctness flag. All replays optimise over a fixed near-optimal
planning set. No test label determines this set or the chosen policy.
"""
from pathlib import Path
from itertools import product,combinations
import argparse
import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy.sparse import hstack,vstack,block_diag,csr_matrix
from sklearn.tree import DecisionTreeClassifier
from benchmark import SEED, PRICE, datasets
from transfer_check import reference_rules

OUT=Path(__file__).resolve().parent/'results'
TAU=.05
DELTA=1.e-8
TOL=1.e-9
OPT=dict(primal_feasibility_tolerance=1e-10, dual_feasibility_tolerance=1e-10)


def lp(c,A,b,E,d,bounds):
    sol=linprog(c,A_ub=A,b_ub=b,A_eq=E,b_eq=d,bounds=bounds,method='highs',options=OPT)
    if not sol.success: raise ArithmeticError(sol.message)
    assert np.abs(E@sol.x-d).max() < TOL
    assert (A@sol.x-b).max() < TOL
    return sol


def flow(k,groups,pairs):
    # A history is (), one observation or two from the same group.
    states=[()]+[((i,x),) for i in range(len(groups)) for x in [0,1]]
    states.extend(((i,x),(j,y)) for i,j in pairs for x,y in product(range(2),repeat=2))
    loc={s:i for i,s in enumerate(states)}
    eq=[];stops=[]
    for s in states:
        e=np.zeros(len(states))
        e[loc[s]]=1.
        for h in range(k):
            stops.append((len(eq),s,h))
            eq.append(e)
        if len(s)==2: continue
        for i,g in enumerate(groups):
            if s and (s[0][0]==i or groups[s[0][0]]!=g):continue
            u=e.copy()
            for x in [0,1]:
                u[loc[tuple(sorted(s+((i,x),)))]]=-1.
            eq.append(u)
    return csr_matrix(np.array(eq).T),np.eye(len(states))[0],stops


def score(bits,y,R,mask,stops,m):
    """Expected loss and new errors as linear forms on terminal flows."""
    loss=np.zeros(m)
    harm=np.zeros((3,m))
    X,h=bits[mask],y[mask]
    correct=R[:,mask]==h
    for v,s,a in stops:
        hit=np.ones(len(X),dtype=bool)
        for i,w in s:
            hit &= X[:,i]==w
        err=hit&(h!=a)
        loss[v]=err.mean()+PRICE*len(s)*hit.mean()
        harm[:,v]=(correct&err).mean(axis=1)
    return loss,harm,(~correct).mean(axis=1).min()+PRICE*2


def adversary(j,ref,bits,y,R,plan,groups,k,stops,m):
    """Construct E f=d and W for max_f f'Wz.

    For each class and group, f is the joint mass of (group bits, flag)
    with the flag denoting reference j's correct prediction. The flag is
    deterministic in the reference's group. All groups share its marginal.
    A joint law is obtained by conditional independence given class and flag.
    All tests are binary so totals, singleton means and product means
    enforce the complete one- and two-test tables.
    """
    parts=[];rhs=[];maps=[]
    pair=[i for i,a in enumerate(ref[0][0]) if a>=0]
    anchor=groups[pair[0]]
    assert len(pair)==2 and groups[pair[1]]==anchor
    for g in range(4):
        ids=np.flatnonzero(groups==g)
        grid=list(product([0,1],repeat=len(ids)))
        actions=[(v,s,a) for v,s,a in stops if (groups[s[0][0]] if s else 0)==g]
        for h in range(k):
            mask=plan&(y==h)
            # All masses are unconditional. Marginalise over the other groups.
            tuples=[]
            for x in grid:
                assign=dict(zip(ids,x))
                if g==anchor:
                    labels=[a for s,a,_ in ref if all(s[i]==assign[i] for i in pair)]
                    assert len(labels)==1
                    flags=[int(labels[0]==h)]
                else:flags=[0,1]
                for b in flags:tuples.append((assign,b))
            mat=np.zeros((len(tuples),m))
            for i,(assign,b) in enumerate(tuples):
                if not b:continue
                for v,s,a in actions:
                    if a!=h and all(assign[l]==w for l,w in s):mat[i,v]=1
            maps.append(csr_matrix(mat))
            tests=[()]+[(i,) for i in ids]+list(combinations(ids,2))
            rows=[]
            for D in tests:
                rows.append([int(all(x[i] for i in D)) for x,b in tuples])
                rhs.append((np.all(bits[mask][:,D],axis=1).sum() if D else mask.sum())/plan.sum())
            if g!=anchor:
                rows.append([b for x,b in tuples])
                rhs.append((R[j,mask]==h).sum()/plan.sum())
            parts.append(csr_matrix(rows))
    return block_diag(parts,format='csr'),np.array(rhs),vstack(maps,format='csr')


def model(E,d,loss,Jbest,adv):
    m=E.shape[1]
    # Every terminal cylinder is a known singleton or pair or the whole space.
    # Its probability and the expected priced loss are fixed by the tables.
    if adv:
        W=vstack([u[2] for u in adv])
        T=block_diag([u[0].T for u in adv])
        totals=block_diag([u[1].reshape(1,-1) for u in adv])
        A=vstack([hstack([W,-T,csr_matrix((W.shape[0],1))]),
                  hstack([csr_matrix((3,m)),totals,-np.ones((3,1))]),
                  hstack([csr_matrix(loss[None,:]),csr_matrix((1,T.shape[1])),-np.ones((1,1))])],format='csr')
        b=np.r_[np.zeros(W.shape[0]),np.full(3,TAU),Jbest]
    else:
        A=csr_matrix(np.r_[loss,-1.][None,:])
        b=np.array([0.])
    R=hstack([E,csr_matrix((len(d),A.shape[1]-m))],format='csr')
    bounds=[(0,None)]*m+[(None,None)]*(A.shape[1]-m)
    obj=np.zeros(len(bounds));obj[-1]=1.
    val=lp(obj,A,b,R,d,bounds).fun
    bounds[-1]=(None,val+DELTA)
    A=hstack([A,csr_matrix((len(b),1))],format='csr')
    R=hstack([R,csr_matrix((len(d),1))],format='csr')
    return A,b,R,d,bounds+[(None,None)],val


def ranges(model_args,measures,loss,Jbest,adv):
    A,b,R,d,bounds,val=model_args
    m=len(loss)
    def optimise(obj,C=None,shift=None):
        L,t=A,b
        if C is not None:
            extra=hstack([csr_matrix(C),csr_matrix((len(shift),len(bounds)-m-1)),
                          -np.ones((len(shift),1))])
            L,t=vstack([A,extra],format='csr'),np.r_[b,shift]
        sol=lp(obj,L,t,R,d,bounds)
        z=sol.x[:m]
        # Independent maximisation of each conditional harm under the
        # exact planning moments checks each proposed extremal strategy.
        chk=loss@z
        if adv:
            chk-=Jbest
            for E,p,W in adv:
                res=linprog(-(W@z),A_eq=E,b_eq=p,bounds=(0,None),method='highs',options=OPT)
                assert res.success
                chk=max(chk,-res.fun-TAU)
        assert val-TOL<=chk<=val+DELTA+TOL,(val,chk)
        return sol.fun
    def limits(C,shift):
        obj=np.zeros(len(bounds));obj[-1]=1
        lo=optimise(obj,C,shift)
        obj[-1]=0
        hi=-np.inf
        for row,t in zip(C,shift):
            obj[:m]=-row
            hi=max(hi,-optimise(obj)-t)
        return lo,hi
    c,H,J=measures
    lo,hi=limits(H,np.zeros(3))
    gl,gh=limits(c[None,:],np.array([J]))
    zl,zh=limits(np.vstack([H,c]),np.r_[np.full(3,TAU),J])
    assert abs(zh-max(hi-TAU,gh))<TOL and zl>=max(lo-TAU,gl)-TOL
    return dict(H_min=lo,H_max=hi,gap_min=gl,gap_max=gh,Z_min=zl,Z_max=zh)


def experiment(run,log):
    name,x,y,train,plan,targets=run
    n=x.shape[1];k=len(np.unique(y[train]))
    g=np.arange(n)%4
    pairs=[(i,j) for i,j in combinations(range(n),2) if g[i]==g[j]]
    bits=np.column_stack([DecisionTreeClassifier(criterion='entropy',max_depth=1,
          min_samples_leaf=2,random_state=SEED+i).fit(x[train,i],y[train]).apply(x[:,i])==2
          for i in range(n)]).astype(int)
    refs,R,key=reference_rules(bits,y,train,pairs,g,k)
    E,d,stops=flow(k,g,pairs)
    m=E.shape[1]
    J0,H0,best=score(bits,y,R,plan,stops,m)
    for rule in ['joint','minJ']:
        record=log.loc[name,'plan',rule]
        assert key==record.refs
        adv=([adversary(j,ref,bits,y,R,plan,g,k,stops,m)
              for j,ref in enumerate(refs)] if rule=='joint' else [])
        base=model(E,d,J0,best,adv)
        val=base[-1]
        assert abs(val-(record.worst_fit if adv else record.J))<TOL
        for tag,test in targets.items():
            assert not ((train|plan)&test).any()
            report=ranges(base,score(bits,y,R,test,stops,m),J0,best,adv)
            row=log.loc[name,tag,rule]
            for label,v in [('H',row.H),('gap',row.gap),('Z',max(row.H-TAU,row.gap))]:
                assert report[label+'_min']-TOL<=v<=report[label+'_max']+TOL
                report[label+'_returned']=v
            yield dict(dataset=name,target=tag,rule=rule,optimum=val,slack=DELTA,**report)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inputs',type=Path)
    parser.add_argument('--hyd3-only',action='store_true')
    args=parser.parse_args()
    log=pd.read_csv(OUT/'benchmark.csv',dtype={'target':str}).set_index(['dataset','target','policy'])
    rows=[]
    for run in datasets(args.inputs):
        if args.hyd3_only and run[0]!='hyd3':continue
        for result in experiment(run,log):
            print(result,flush=True)
            rows.append(result)
    if not args.hyd3_only:
        assert len(rows)==16
        pd.DataFrame(rows).to_csv(OUT/'binary_ties.csv',index=False)


if __name__=='__main__':
    main()

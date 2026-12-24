"""Near-optimal empirical six-constraint comparator for the original grouping."""
import argparse
from pathlib import Path
from itertools import combinations
import numpy as np
import pandas as pd
from scipy.sparse import hstack,vstack,csr_matrix
from sklearn.tree import DecisionTreeClassifier
from benchmark import SEED,datasets
from transfer_check import reference_rules
from binary_ties import lp,flow,score,TAU,TOL,DELTA

OUT=Path(__file__).resolve().parent/'results'


def experiment(item,table):
    name,x,y,train,plan,targets=item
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
    # The least costly incumbent determines the maximum empirical price gap.
    A=np.vstack([H0,J0])
    offset=np.r_[np.full(3,TAU),best]
    E=hstack([E,csr_matrix((len(d),1))])
    c=np.r_[np.zeros(m),1.]
    bounds=[(0,None)]*m+[(None,None)]
    opt=lp(c,np.c_[A,-np.ones(4)],offset,E,d,bounds).fun
    assert key==table.loc[(name,'plan'),'refs']
    assert abs(opt-table.loc[(name,'plan'),'optimum'])<TOL
    M=np.c_[A,np.zeros(4)]
    u=offset+opt+DELTA
    def optimise(obj,U,t):
        sol=lp(obj,U,t,E,d,bounds)
        chk=max(A@sol.x[:m]-offset)
        assert opt-TOL<=chk<=opt+DELTA+TOL
        return sol.fun
    def limits(C,shift):
        low=optimise(c,np.vstack([M,np.c_[C,-np.ones(len(C))]]),np.r_[u,shift])
        high=max(-optimise(np.r_[-v,0],M,u)-r for v,r in zip(C,shift))
        return low,high
    for target,mask in targets.items():
        assert not ((train|plan)&mask).any()
        J,H,p=score(bits,y,R,mask,stops,m)
        row=table.loc[name,target]
        record=dict(dataset=name,target=target,rule='emp_joint',optimum=opt,slack=DELTA)
        for tag,D,sh in [('H',H,np.zeros(3)),('gap',J[None,:],np.array([p])),
                         ('Z',np.vstack([H,J]),np.r_[np.full(3,TAU),p])]:
            lo,hi=limits(D,sh)
            assert lo-TOL<=row[tag]<=hi+TOL
            record[tag+'_min']=lo
            record[tag+'_returned']=row[tag]
            record[tag+'_max']=hi
        yield record


def check():
    from check_ties import check_bounds
    t=pd.read_csv(OUT/'paired_design.csv',dtype={'target':str})
    log=t.query('policy=="emp_joint" and design==0').set_index(['dataset','target'],verify_integrity=True)
    b=pd.read_csv(OUT/'empirical_ties.csv',dtype={'target':str})
    assert len(b)==8 and b.rule.eq('emp_joint').all()
    assert not b.duplicated(['dataset','target']).any()
    for _,r in b.iterrows():
        x=log.loc[r.dataset,r.target]
        assert abs(r.optimum-x.optimum)<TOL
        check_bounds(r,.05,x.H,x.gap)
    print(b[['H_min','H_returned','H_max','Z_min','Z_returned','Z_max']].mean())


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inputs',type=Path,nargs='?')
    args=parser.parse_args()
    if args.inputs:
        data=pd.read_csv(OUT/'paired_design.csv',dtype={'target':str})
        table=data.query('policy=="emp_joint" and design==0').set_index(['dataset','target'])
        out=pd.DataFrame([row for item in datasets(args.inputs) for row in experiment(item,table)])
        out.to_csv(OUT/'empirical_ties.csv',index=False)
    check()

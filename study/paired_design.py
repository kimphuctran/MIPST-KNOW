"""Matched empirical and robust joint optimisation. Deterministic regrouping audit.

Run on the same features and split as benchmark.py. All training and planning
choices precede target evaluation. The original three references remain fixed.
"""
from pathlib import Path
import argparse
from itertools import combinations
import numpy as np
import pandas as pd
from scipy.optimize import linprog
from sklearn.tree import DecisionTreeClassifier
from benchmark import OUT, PRICE, SEED, datasets, histories, play, solve
from transfer_check import reference_rules, conditional

def empirical(X, y, R, groups, k):
    n=X.shape[1]
    states,edges=histories([2]*n,[1]*n,2,[0]*n,groups)
    costs=[]; harm=[]; ids=[]; cols=[]
    for i,s in enumerate(states):
        idx=[j for j,z in enumerate(s) if z!=-1]
        ok=(X[:,idx]==np.array(s)[idx]).all(1)
        for act in list(range(k))+[k+a for a in edges[i]]:
            v=np.zeros(len(states));v[i]=1
            if act>=k:v[edges[i][act-k]]=-1
            cols.append(v);ids.append((s,act))
            loss=ok&(y!=act) if act<k else np.zeros(len(y),bool)
            costs.append(loss.mean() if act<k else PRICE*ok.mean())
            harm.append((loss[None,:]&(R==y)).mean(1))
    A=np.array(cols).T
    payoff=np.vstack((np.array(harm).T, np.broadcast_to(costs,(3,len(costs)))))
    limit=np.r_[np.full(3,.05),(R!=y).mean(axis=1)+2*PRICE]
    z=linprog(np.r_[np.zeros(len(ids)),1],A_ub=np.c_[payoff,-np.ones(6)],b_ub=limit,
        A_eq=np.c_[A,np.zeros(len(A))],b_eq=np.eye(len(A))[0],
        bounds=[(0,None)]*len(ids)+[(None,None)],method='highs',
        options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
    if not z.success: raise RuntimeError(z.message)
    weights={}
    for (s,a),v in zip(ids,z.x[:-1]):
        if v>1e-12:weights.setdefault(s,np.zeros(n+k))[a]=v
    return z.fun,{s:u/u.sum() for s,u in weights.items()}

def groupings(n,refs,number):
    group=np.arange(n)%4
    locked=set(i for ref in refs for i,v in enumerate(ref[0][0]) if v!=-1)
    free=sorted(set(range(n))-locked)
    assert len(locked)==6
    yield group.copy()
    rng=np.random.default_rng(20261225)
    used={tuple(group)}
    for _ in range(number):
        for t in range(1000):
            a=group.copy()
            a[free]=rng.permutation(a[free])
            if tuple(a) not in used:break
        else: raise RuntimeError('Distinct partitions exhausted')
        used.add(tuple(a))
        yield a

def fit(name,x,y,tr,pl,targets,number):
    n,k=x.shape[1],int(y.max()+1)
    g=np.arange(n)%4
    stumps=[DecisionTreeClassifier(criterion='entropy',max_depth=1,min_samples_leaf=2,
             random_state=SEED+i).fit(x[tr,i],y[tr]) for i in range(n)]
    z=np.column_stack([stump.apply(x[:,i])==2 for i,stump in enumerate(stumps)]).astype(int)
    pairs=[(i,j) for i,j in combinations(range(n),2) if g[i]==g[j]]
    refs,R,key=reference_rules(z,y,tr,pairs,g,k)
    p=np.bincount(y[pl],minlength=k)/pl.sum()
    for b,g in enumerate(groupings(n,refs,number)):
        funcs={(i,):z[:,i] for i in range(n)}
        funcs.update({(i,j):2*z[:,i]+z[:,j] for i,j in combinations(range(n),2) if g[i]==g[j]})
        moments={}
        for scope,code in funcs.items():
            f=conditional(y,code,pl,k,2**len(scope))
            moments[scope]=(f,f)
        ans=solve(p,[2]*n,[1]*n,2,[0]*n,refs,moments,price=PRICE,tau=.05,epsilon=0.,groups=g)
        joint=ans['stats']['value']
        ev,ep=empirical(z[pl],y[pl],R[:,pl],g,k)
        assert ev<=joint+2e-7
        for method,value,pi in [('emp_joint',ev,ep),('joint',joint,ans['policy'])]:
            q,spend=play(z,k,pi,g)
            miss=1-q[np.arange(len(y)),y]
            for tag,I in {'plan':pl,**targets}.items():
                if tag!='plan':assert not ((tr|pl)&I).any()
                harm=((R[:,I]==y[I])*miss[None,I]).mean(1)
                J=miss[I].mean()+PRICE*spend[I].mean()
                gap=J-((R[:,I]!=y[I]).mean(1).min()+PRICE*2)
                score=max(max(harm)-.05,gap)
                if tag=='plan':
                    assert score<=value+2e-7
                    if method=='emp_joint':assert abs(score-value)<2e-7
                yield dict(dataset=name,target=tag,design=b,groups='g'+''.join(map(str,g)),refs=key,policy=method,
                           optimum=value,H=max(harm),J=J,gap=gap,Z=score,passes=int(score<=2e-7))
        print(name,b,'complete',flush=True)

def check():
    d=pd.read_csv(OUT/'paired_design.csv',dtype={'target':str})
    assert len(d)==21*2*14
    orig=pd.read_csv(OUT/'benchmark.csv',dtype={'target':str})
    index=['dataset','target','policy']
    ref=orig.query("policy=='joint'").set_index(index).sort_index()
    test=d.query("policy=='joint' and design==0").set_index(index).sort_index()
    assert ref.index.equals(test.index)
    assert ref.refs.equals(test.refs)
    for c in ('H','J','gap'):
        np.testing.assert_allclose(ref[c],test[c],rtol=0,atol=2e-7)
    np.testing.assert_allclose(ref.worst_fit,test.optimum,rtol=0,atol=2e-7)
    np.testing.assert_allclose(d.Z,np.maximum(d.H-.05,d.gap),atol=1e-9,rtol=0)
    assert (d.passes==(d.Z<=2e-7)).all()
    for name,g in d.groupby('dataset'):
        assert g.refs.nunique()==1 and g.groups.nunique()==21
        for group in g.groups.unique():
            assert sorted(group)==sorted(g.groups.iloc[0])
            for pair in g.refs.iloc[0].split('|'):
                i,j=map(int,pair.split('-'))
                assert group[i+1]==group[j+1]==str(i%4)
    df=d.pivot(index=['dataset','target','design'],columns='policy',values='optimum')
    assert (df.emp_joint<=df.joint+2e-7).all()
    orig['Z']=np.maximum(orig.H-.05,orig.gap)
    b=pd.concat([orig,d.query("policy=='emp_joint' and design==0")],ignore_index=True)
    b=b[b.target!='plan'].copy()
    assert len(b)==96
    b['passes']=(b.Z<=2e-7).astype(int)
    summary=b.groupby('policy').agg(H=('H','mean'),J=('J','mean'),meanZ=('Z','mean'),maxZ=('Z','max'),passes=('passes','sum')).sort_values('meanZ')
    print(summary)
    p=d[d.target!='plan'].groupby(['design','policy']).agg(Z=('Z','mean'),H=('H','mean'),J=('J','mean'),passes=('passes','sum')).unstack()
    assert len(p)==21
    delta=p['Z']['joint']-p['Z']['emp_joint']
    print('Original difference',delta.iloc[0],'regrouped min median max',delta.iloc[1:].quantile([0,.5,1]).to_numpy(),
          'strictly negative',(delta.iloc[1:]<-2e-7).sum())
    return summary,p

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('inputs',type=Path,nargs='?',help='Directory with prepared data. Omit to inspect archived results.')
    args=ap.parse_args()
    if args.inputs:
        rows=[]
        for item in datasets(args.inputs):
            rows.extend(fit(*item,20))
        pd.DataFrame(rows).to_csv(OUT/'paired_design.csv',index=False)
    check()

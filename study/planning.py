"""Finite-sample planning experiments. Run offline with python study/planning.py.

For the stratified public data, class weights are held fixed at the full
planning shares to isolate uncertainty in conditional frequencies. No
target records inform the fitted rules. A separate controlled experiment
has genuinely independent records within each class.
"""
from itertools import combinations
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from scipy.stats import beta
from sklearn.datasets import load_digits, load_wine
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from benchmark import OUT, SEED, PRICE, play
from transfer_check import reference_rules
from pool import solve

ALPHA = .05

def intervals(counts, n, cells, alpha=ALPHA):
    """Bonferroni-adjusted equal-tail Clopper-Pearson bands. Zero n is valid."""
    x = np.asarray(counts)
    n = np.broadcast_to(np.asarray(n), x.shape)
    tail = alpha / (2*cells)
    lower = np.zeros_like(x, dtype=float)
    upper = np.ones_like(x, dtype=float)
    pos, neg = x > 0, x < n
    lower[pos] = beta.ppf(tail, x[pos], n[pos] - x[pos] + 1)
    upper[neg] = beta.isf(tail, x[neg]+1, n[neg] - x[neg])
    return lower, upper

def estimate(z, y, k, scopes):
    tables, bands = {}, {}
    N = np.bincount(y, minlength=k)[:,None]
    assert N.min() > 0
    M = k*sum(2**len(a) for a in scopes)
    for a in scopes:
        size = 2**len(a)
        val = np.ravel_multi_index(tuple(z[:,a].T), (2,)*len(a))
        cnt = np.bincount(size*y + val, minlength=k*size).reshape(k, size)
        freq = cnt/N
        lo,hi = intervals(cnt,N,M)
        assert np.all((lo<=freq)&(freq<=hi))
        tables[a] = (freq,freq)
        bands[a] = (lo,hi)
    return tables,bands,M

def design(name,z,y,refs,p,truth=None,held=None,seed=0,part=''):
    k,n = len(p),z.shape[1]
    group = np.arange(n)%4
    scopes = [(i,) for i in range(n)] + [(i,j) for i,j in combinations(range(n),2)
                                             if group[i]==group[j]]
    point,band,M = estimate(z,y,k,scopes)
    row = dict(dataset=name,seed=seed,part=part,N=len(y),nmin=np.bincount(y).min(),
               nmax=np.bincount(y).max(),M=M)
    if truth is not None:
        row['covered'] = int(all(np.all((band[s][0]<=truth[s])&(truth[s]<=band[s][1]))
                                 for s in scopes))
    for label,moments in [('point',point),('band',band)]:
        res = solve(p,[2]*n,[1]*n,2,[0]*n,refs,moments,price=PRICE,tau=.05,
                    epsilon=0.,groups=group)
        st = res['stats']
        row[label] = st['value']
        row[label+'_resid'] = st['residual']
        if held is not None:
            X,Y,R = held
            prob,cost = play(X,k,res['policy'],group)
            miss = 1-prob[np.arange(len(Y)),Y]
            row[label+'_H'] = (miss*(R==Y)).mean(axis=1).max()
            row[label+'_J'] = miss.mean()+PRICE*cost.mean()
    assert row['band']>=row['point']-1e-7
    return row

def public(name,repeats):
    data = load_digits() if name=='digits' else load_wine()
    y,x = data.target, data.data
    X = (x.reshape(-1,4,2,4,2).transpose(0,1,3,2,4).reshape(-1,16,4)
         if name=='digits' else x[:,:,None])
    tr,rest = train_test_split(np.arange(len(y)),train_size=.5,stratify=y,random_state=SEED)
    pl,te = train_test_split(rest,test_size=.5,stratify=y[rest],random_state=SEED+1)
    train = np.isin(np.arange(len(y)),tr)
    n,k = X.shape[1],int(y.max()+1)
    g = np.arange(n)%4
    pairs = [(i,j) for i,j in combinations(range(n),2) if g[i]==g[j]]
    bits = np.column_stack([DecisionTreeClassifier(criterion='entropy',max_depth=1,
              min_samples_leaf=2,random_state=SEED+i).fit(X[train,i],y[train]).apply(X[:,i])==2
              for i in range(n)]).astype(int)
    refs,R,key = reference_rules(bits,y,train,pairs,g,k)
    log = pd.read_csv(OUT/'benchmark.csv')
    base = log[(log.dataset==name)&(log.policy=='joint')].set_index('target')
    assert key==base.at['plan','refs']
    p = np.bincount(y[pl])/len(pl)
    for r in range(repeats):
        rng = np.random.default_rng(7800+r)
        ids = [rng.permutation(np.sort(pl[y[pl]==h])) for h in range(k)]
        for divisor in ([4,2,1] if r==0 else [4,2]):
            ix = np.sort(np.concatenate([t[:len(t)//divisor] for t in ids]))
            assert set(ix)<=set(pl)
            row = design(name,bits[ix],y[ix],refs,p,held=(bits[te],y[te],R[:,te]),
                         seed=7800+r,part=1/divisor)
            if divisor==1:
                np.testing.assert_allclose([row['point'],row['point_H'],row['point_J']],
                      [base.at['plan','worst_fit'],base.at['test','H'],base.at['test','J']],
                      rtol=0,atol=2e-7)
            print(name,r,len(ix),row['point'],row['band'],flush=True)
            yield row

def simulation(repeats):
    refs = []
    for j in range(3):
        leaves = []
        for a,b in [(0,0),(0,1),(1,0),(1,1)]:
            x = [-1]*8
            x[j],x[j+4] = a,b
            leaves.append((tuple(x),a^b,2))
        refs.append(leaves)
    p = np.array([.5,.5])
    acc = np.array([.6,.6,.6,.99])
    truth = {(i,):np.full((2,2),.5) for i in range(8)}
    for j,a in enumerate(acc):
        truth[j,j+4] = np.array([[a,1-a,1-a,a],[1-a,a,a,1-a]])/2
    for r in range(repeats):
        rng = np.random.default_rng(9400+r)
        H = np.tile([0,1],4096)
        mask = rng.integers(0,2,(len(H),4))
        parity = H[:,None]^(rng.random((len(H),4))>=acc)
        Z = np.column_stack([mask,mask^parity])
        for nh in [64,256,1024,4096]:
            yield design('parity',Z[:2*nh],H[:2*nh],refs,p,truth=truth,seed=9400+r,part=nh)

def write(rows,dest):
    out = pd.DataFrame(rows)
    out.to_csv(OUT/dest,index=False)
    print(out.groupby(['dataset','N'])[['point','band']].median())
    print(out.assign(certified=out.band<=0).groupby(['dataset','N']).certified.sum())

if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('task',choices=['simulation','digits','wine','all'],nargs='?',default='all')
    args=cli.parse_args()
    OUT.mkdir(exist_ok=True,parents=True)
    for tag in ['simulation','wine','digits'] if args.task=='all' else [args.task]:
        write(simulation(300) if tag=='simulation' else public(tag,5),'planning_'+tag+'.csv')

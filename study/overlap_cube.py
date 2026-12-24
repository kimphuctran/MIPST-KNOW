"""Finite witness games for the overlapping-tests proposition.

All decisions condition on an observed oriented edge. Independent uniform mask
bits supply no further class information in these witnesses. The global upper
bound for W is analytic. These LPs check the two lower witnesses only.
"""
import csv
from pathlib import Path
from itertools import product
from math import sqrt
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

OUT=Path(__file__).resolve().parent/'results'

def all_forests(q):
    if q>4:return ''
    m=1<<q
    count=0
    families=[[(i,i^(1<<a)) for i in range(m) if not i&(1<<a)] for a in range(q)]
    for edges in product(*families):
        parents=list(range(m))
        def root(i):
            while parents[i]!=i:i=parents[i]
            return i
        for i,j in edges:
            x,y=root(i),root(j)
            assert x!=y
            parents[x]=y
        count+=1
    return count

def game(q,star):
    # For each edge, put probability x on the tail label and 1-x on the
    # head label. No other label can improve any of these witness payoffs.
    m=1<<q
    c=1/(1+sqrt(q));b=(1-c)/q
    edges=[(i,i^(1<<a),a) for i in range(m) for a in range(q)
           if not star or i in {0,1<<a}]
    rows=[];cols=[];data=[];base=np.zeros(m);masses=np.zeros((q,2))
    for z,(i,j,a) in enumerate(edges):
        lo=hi=1/(2*q)
        if star:
            lo*= (b if i==0 else c)/(b+c)
            hi*= (c if i==0 else b)/(b+c)
            masses[a]+=[lo,hi]
        rows.extend([i,j]);cols.extend([z,z]);data.extend([-lo,hi])
        base[i]+=lo
    if star:assert np.max(abs(masses-1/(2*q)))<1e-12
    else:assert np.max(abs(base-.5))<1e-12
    n=len(edges)
    rows.extend(range(m));cols.extend([n]*m);data.extend([-1.]*m)
    mat=coo_matrix((data,(rows,cols)),shape=(m,n+1)).tocsr()
    answer=linprog(np.r_[np.zeros(n),1.],A_ub=mat,b_ub=-base,
        bounds=[(0.,1.)]*n+[(0.,None)],method='highs')
    assert answer.success
    return answer.fun

def main():
    if not __debug__:raise RuntimeError('Run with assertions enabled')
    rows=[]
    for q in range(2,10):
        v,w=game(q,False),game(q,True)
        diff=max(abs(v-.5),abs(w-1/(1+sqrt(q))**2))
        assert diff<1e-9
        m=1<<q
        r=(m*q-1).bit_length()
        rows.append(dict(q=q,m=m,classes=2*q+1,binary_tests=2*r,
            oriented_edges=m*q,V_challenge_LP=v,W_star_LP=w,ratio=v/w,
            max_error=diff,forests_checked=all_forests(q)))
    OUT.mkdir(exist_ok=True)
    with (OUT/'overlap_cube.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        writer.writeheader();writer.writerows(rows)
    print('Checked 16 witness LPs, maximum difference',max(r['max_error'] for r in rows))
    print('Verified',sum(r['forests_checked'] or 0 for r in rows),'edge selections at q=2,3,4.')
if __name__=='__main__':main()

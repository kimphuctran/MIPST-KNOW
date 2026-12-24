"""Independent checks for the disjoint-row construction with singleton information.

Usage: python study/disjoint_rows.py. This program does not import the paper's
decision-tree solver. At m=3, B=n. An independent primal over arbitrary random
decisions on all 2^12 ordinary array responses solves the entire commitment
problem at width zero. The known-law calculation is a witness, not a search
over unknown laws. For m>3 the witness decision LP uses the observable pair
of selected rows. The proof in the paper supplies the global upper bounds.
"""
from pathlib import Path
from itertools import permutations, product, combinations
from fractions import Fraction
from math import comb
import csv
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

D = Fraction(9,20)
OUT = Path(__file__).resolve().parent/'results'
TOL = 1e-9

def reference(t,s,r):
    return 1 if (t,s)==(r,1) else 0 if (t,s)==(1,r) else 2

def row_checks(m):
    # Every binary row with t ones is equivalent under uniform sampling.
    # Check every pair of counts and both row-inequality directions exactly.
    r=m-1
    for t,s in product(range(m), repeat=2):
        u=reference(t,s,r)
        at=Fraction(comb(t,2),comb(r,2))
        bs=Fraction(comb(s,2),comb(r,2))
        assert r*at+int(u==0)<=t and r*bs+int(u==1)<=s
        assert (u!=0 or bs==1) and (u!=1 or at==1)
    return m*m

def witnesses(m):
    r=m-1
    pairs=list(permutations(range(m),2))
    blocks={}
    for a,b in pairs:
        t=np.zeros((m,r),int)
        s=t.copy()
        idx=lambda i,j:j-int(j>i)
        t[a,:]=1
        t[b,idx(b,a)]=1
        s[b,:]=1
        s[a,idx(a,b)]=1
        blocks[a,b]=np.stack((t,s))
    mass={}
    seen=set()
    for i in range(m):
        for h in (0,1):
            total=np.zeros((2,m,r),int)
            for other in (q for q in range(m) if q!=i):
                a,b=(other,i) if h==0 else (i,other)
                x=blocks[a,b]
                filler=np.zeros_like(x)
                filler[1-h]=1-x[1-h]
                total+=x+filler
                tag=tuple(reference(int(t),int(s),r) for t,s in x.sum(2).T)
                assert tag[i]==h and tag[a]==1 and tag[b]==0 and tag.count(2)==m-2
                assert all(reference(int(t),int(s),r)==2 for t,s in filler.sum(2).T)
                # Whatever two positions are probed, exactly row a of T
                # and exactly row b of S return two positive bits.
                for k,chosen in enumerate((a,b)):
                    for row in range(m):
                        assert all(bool(x[k,row,j]*x[k,row,l])==(row==chosen)
                                   for j,l in combinations(range(r),2))
                key=tuple(x.flat)
                seen.add(key)
                mass.setdefault(key,[Fraction(0),Fraction(0)])[h]+=D/(2*m*r)
            assert np.all(total[h]==1) and np.all(total[1-h]==r)
    assert len(seen)==m*r
    assert all(v[0]==v[1]==D/(2*m*r) for v in mass.values())
    assert sum(min(v) for v in mass.values())==D/2
    # In the averaged law, the only ordinary atoms on which incumbents
    # are correct have exactly one correct incumbent per class.
    a,b=np.array(pairs).T
    cost=float(D/(2*m*r))
    A=[];rhs=[]
    for i in range(m):
        A.append(np.r_[cost*((a==i).astype(float)-(b==i)),-1.])
        rhs.append(-cost*(b==i).sum())
    sol=linprog(np.r_[np.zeros(len(pairs)),1],A_ub=A,b_ub=rhs,
                bounds=[(0,1)]*len(pairs)+[(0,None)],method='highs')
    assert sol.success and abs(sol.fun-float(D/(2*m)))<TOL
    return float(sol.fun)

def full_m3():
    # G perfectly separates H=2 at width zero. On G=1 label 2 is dominated.
    # q[x] is the probability of choosing 0. For each incumbent/class, the
    # conditional moment adversary is dualised with 13 unrestricted variables.
    m=3
    x=np.array(list(product((0,1), repeat=12)),dtype=int)
    n=len(x)
    a=np.column_stack([np.ones(n),x])
    t,s=x.reshape(n,2,m,m-1).sum(axis=3).transpose(1,0,2)
    ref=np.full((n,m),2,int)
    ref[(t==2)&(s==1)]=1
    ref[(t==1)&(s==2)]=0
    moments=np.array([[1]+[.25]*6+[.5]*6,[1]+[.5]*6+[.25]*6])
    count=n+2*m*13+1
    rows=[];cols=[];vals=[];rhs=[]
    def add(ids,coeff,b):
        row=len(rhs)
        rhs.append(b)
        for j,c in zip(ids,coeff):
            if c:
                rows.append(row);cols.append(j);vals.append(c)
    for i in range(m):
        index=np.arange(n+26*i,n+26*(i+1)).reshape(2,13)
        add([*index.flat,count-1],[*(float(D)*moments).flat,-1.],0.)
        for h in (0,1):
            for u in range(n):
                hit=int(ref[u,i]==h)
                add([*index[h],u],[*(-a[u]),hit*(2*h-1)],-hit*(1-h))
    mat=coo_matrix((vals,(rows,cols)),shape=(len(rhs),count)).tocsr()
    sol=linprog(np.r_[np.zeros(count-1),1.],A_ub=mat,b_ub=rhs,
                bounds=[(0.,1.)]*n+[(None,None)]*(count-n),method='highs')
    assert sol.success,sol.message
    assert abs(sol.fun-float(D/2))<TOL
    # Independently maximise each recovered rule's class-conditional harm.
    worst=[]
    for i in range(m):
        harm=0.
        for h in (0,1):
            cost=(ref[:,i]==h)*((1-sol.x[:n]) if h==0 else sol.x[:n])
            adv=linprog(-cost,A_eq=a.T,b_eq=moments[h],method='highs')
            assert adv.success
            harm-=float(D)*adv.fun
        worst.append(harm)
    assert abs(max(worst)-sol.fun)<TOL
    return sol.fun,max(worst),n,count,mat.shape[0]

def main():
    if not __debug__:raise RuntimeError('Use Python with assertions enabled')
    v,recheck,natoms,nvars,ncons=full_m3()
    print('m=3 full decision LP:',natoms,'ordinary tuples,',nvars,'columns,',
          ncons,'inequalities, V =',v,'recheck =',recheck)
    rows=[]
    for m in (3,4,5,6,8,10,16,24):
        count=row_checks(m)
        w=witnesses(m)
        r=m-1
        for width in (0,1,10,50,100,250,500):
            delta=Fraction(width,1000)
            upper=D*(Fraction(1,2)+r*delta)/m+delta
            lower=D/2
            assert lower/upper>=Fraction(9,67)*(min(m,1/delta) if delta else m)
            rows.append(dict(m=m,n=1+2*m*r,budget=4*m+1,incumbent_cost=2*r,
                unobservable_certified=int(m*r>4*m+1),count_pairs=count,
                width=float(delta),V_lower=float(lower),W_witness_LP=w,
                W_upper=float(upper),ratio_lower=float(lower/upper),
                full_V=v if m==3 and not delta else '',
                rechecked_V=recheck if m==3 and not delta else ''))
    OUT.mkdir(exist_ok=True)
    with (OUT/'disjoint_rows.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        writer.writeheader();writer.writerows(rows)
    print('Checked 8 array sizes, 56 width settings,',sum(x['count_pairs'] for x in rows if x['width']==0),'row-count pairs.')
if __name__=='__main__':main()

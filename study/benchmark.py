"""Comparisons of legal two-test policies. Run after prepare.py."""
import argparse
from itertools import combinations, product
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import linprog
from sklearn.datasets import load_wine, load_digits
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.model_selection import train_test_split
from pool import solve, histories
OUT=Path(__file__).parent/'results'
SEED=241226
PRICE=.02

def datasets(root):
    gas=np.load(root/'gas.npz')
    t=gas['block']
    yield 'gas',gas['x'].reshape(len(t),16,8),gas['y'],t<=6,t==7,{str(q):t==q for q in (8,9,10)}
    hyd=np.load(root/'hyd.npz')
    t=hyd['block']
    for a,b,c in [(3,20,100),(20,100,3),(100,3,20)]:
        yield 'hyd'+str(c),hyd['x'].reshape(len(t),14,18),hyd['y'],t==a,t==b,{str(c):t==c}
    for name,obj in [('digits',load_digits()),('wine',load_wine())]:
        x,y=obj.data,obj.target
        if name=='digits':
            x=x.reshape(-1,4,2,4,2).transpose(0,1,3,2,4).reshape(-1,16,4)
        else:x=x[:,:,None]
        tr,rem=train_test_split(np.arange(len(y)),train_size=.5,stratify=y,random_state=SEED)
        pl,te=train_test_split(rem,test_size=.5,stratify=y[rem],random_state=SEED+1)
        mask=lambda ids:np.isin(np.arange(len(y)),ids)
        yield name,x,y,mask(tr),mask(pl),{'test':mask(te)}

def leaf_score(X,y,ref):
    labels=np.full(len(y),-1)
    for s,a,_ in ref:
        ids=[i for i,v in enumerate(s) if v!=-1]
        m=(X[:,ids]==np.array(s)[ids]).all(1)
        assert np.all(labels[m]==-1)
        labels[m]=a
    assert min(labels)>=0
    return labels

def direct(X,y,R,groups,n,k,mode):
    states,edges=histories([2]*n,[1]*n,2,[0]*n,groups)
    vals=[]; codes=[]; obj=[]; risks=[]
    for i,s in enumerate(states):
        idx=[j for j,z in enumerate(s) if z!=-1]
        ok=(X[:,idx]==np.array(s)[idx]).all(1)
        for act in list(range(k))+[k+a for a in edges[i]]:
            v=np.zeros(len(states));v[i]=1
            if act>=k:v[edges[i][act-k]]=-1
            vals.append(v);codes.append((s,act))
            loss=ok&(y!=act) if act<k else np.zeros(len(y),bool)
            obj.append(loss.mean() if act<k else PRICE*ok.mean())
            risks.append((loss[None,:]&(R==y)).mean(1))
    A=np.array(vals).T; H=np.array(risks).T
    b=np.zeros(len(states)); b[0]=1.
    kw=dict(A_eq=A,b_eq=b,method='highs',options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
    if mode=='floor':
        z=linprog(np.r_[np.zeros(len(obj)),1],A_ub=np.c_[H,-np.ones(len(R))],b_ub=np.zeros(len(R)),
                  A_eq=np.c_[A,np.zeros(len(A))],b_eq=b,method='highs')
        assert z.success
        z=linprog(obj,A_ub=H,b_ub=np.ones(len(R))*(z.fun+1e-10),**kw)
    else:z=linprog(np.array(obj)+(10*H.mean(0) if mode=='penalty' else 0),**kw)
    assert z.success
    pi={}
    for (s,a),v in zip(codes,z.x):
        if v>1e-12:pi.setdefault(s,np.zeros(n+k))[a]=v
    return {s:u/u.sum() for s,u in pi.items()}

def play(X,k,pi,groups):
    n=X.shape[1]; q=np.zeros((len(X),k));cost=np.zeros(len(X))
    def go(s,ids,prob):
        if not len(ids):return
        if s not in pi:
            assert prob<1e-7,(prob,s)
            q[ids,0]+=prob
            return
        p=pi[s];q[ids]+=prob*p[:k]
        opened=[j for j,v in enumerate(s) if v!=-1]
        assert len(opened)<=2 and len({groups[j] for j in opened})<=1
        for j in np.flatnonzero(p[k:]>0):
            assert s[j]==-1
            v=prob*p[k+j];cost[ids]+=v
            for z in [0,1]:
                a=list(s);a[j]=z
                go(tuple(a),ids[X[ids,j]==z],v)
    go((-1,)*n,np.arange(len(X)),1)
    assert np.max(abs(q.sum(1)-1))<1e-7 and max(cost)<=2+1e-7
    return q,cost

def run(name,X,y,tr,pl,targets):
    n=X.shape[1];k=int(y.max()+1)
    assert not (tr&pl).any() and set(y[pl])==set(range(k))==set(y[tr])
    group=np.arange(n)%4
    pairs=[p for p in combinations(range(n),2) if group[p[0]]==group[p[1]]]
    bits=[]
    for i in range(n):
        model=DecisionTreeClassifier(criterion='entropy',max_depth=1,min_samples_leaf=2,random_state=SEED+i)
        model.fit(X[tr,i],y[tr])
        bits.append((model.apply(X[:,i])==2).astype(int))
    z=np.column_stack(bits)
    train_pairs=[]
    for i,j in pairs:
        leaves=[]
        for a,b in product([0,1],repeat=2):
            ix=tr&(z[:,i]==a)&(z[:,j]==b)
            label=np.bincount(y[ix if ix.any() else tr],minlength=k).argmax()
            s=[-1]*n;s[i]=a;s[j]=b
            leaves.append((tuple(s),int(label),2))
        pred=leaf_score(z,y,leaves)
        train_pairs.append((np.mean(pred[tr]!=y[tr]),i,j,leaves,pred))
    best=sorted(min(p for p in train_pairs if group[p[1]]==g) for g in range(4))[:3]
    refs=[r[3] for r in best]; R=np.stack([r[4] for r in best])
    y0=y[pl];p=np.bincount(y0,minlength=k)/pl.sum()
    methods={}
    for mode in ('floor','penalty','minJ'):
        pi=direct(z[pl],y0,R[:,pl],group,n,k,mode)
        methods[mode]=(*play(z,k,pi,group),{})
    moments={}
    for dims in (1,2):
        for scope in ([(i,) for i in range(n)] if dims==1 else pairs):
            a=np.zeros((k,2**dims))
            np.add.at(a,(y0,np.ravel_multi_index(tuple(z[pl][:,scope].T),(2,)*dims)),1)
            a/=a.sum(1)[:,None]
            moments[scope]=(a,a)
        tags=['single'] if dims==1 else ['pair','joint']
        for tag in tags:
            ans=solve(p,[2]*n,[1]*n,2,[0]*n,refs,moments,price=PRICE,tau=.05 if tag=='joint' else 0.,
                       epsilon=0 if tag=='joint' else None,groups=group)
            methods[tag]=(*play(z,k,ans['policy'],group),ans['stats'])
    # Fixed raw-feature benchmark. Select by planning error, tie by panel IDs.
    raw=[]
    for i,j in pairs:
        xx=X[:,[i,j]].reshape(len(y),-1)
        clf=ExtraTreesClassifier(n_estimators=64,min_samples_leaf=2,random_state=SEED+n*i+j,n_jobs=1).fit(xx[tr],y[tr])
        pred=clf.predict(xx)
        raw.append(((pred[pl]!=y0).mean(),i,j,pred))
    raw=min(raw)
    methods['raw_fixed']=np.eye(k)[raw[-1]],np.ones(len(y))*2,{}
    methods['reference_mix']=np.eye(k)[R.T].mean(1),np.ones(len(y))*2,{}
    for a,r in enumerate(R):
        methods['R'+str(a+1)]=np.eye(k)[r],np.ones(len(y))*2,{}
    rows=[]
    for tag,I in {'plan':pl,**targets}.items():
        if tag!='plan':assert not ((pl|tr)&I).any()
        ref_correct=R[:,I]==y[I]
        Jbest=(~ref_correct).mean(1).min()+PRICE*2
        for key,(q,c,st) in methods.items():
            missed=1-q[I,y[I]]
            harm=(missed*ref_correct).mean(1)
            J=missed.mean()+PRICE*c[I].mean()
            obj=st.get('value',np.nan)
            if tag=='plan' and st:
                violation=max(harm.max()-.05,J-Jbest) if key=='joint' else harm.max()
                assert violation<obj+2e-7,(name,key,violation,obj)
            rows.append(dict(dataset=name,target=tag,panels=n,classes=k,train=tr.sum(),plan=pl.sum(),rows=I.sum(),
                  refs='|'.join(str(r[1])+'-'+str(r[2]) for r in best),raw_pair=f'{raw[1]}-{raw[2]}',
                  policy=key,H=harm.max(),union=missed[ref_correct.any(0)].sum()/I.sum(),
                  H1=harm[0],H2=harm[1],H3=harm[2],err=missed.mean(),tests=c[I].mean(),J=J,
                  gap=J-Jbest,worst_fit=obj,variables=st.get('variables'),residual=st.get('residual')))
    print(name,len(rows),'ok',flush=True)
    return rows

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('inputs',type=Path)
    args=ap.parse_args();rows=[];OUT.mkdir(exist_ok=True)
    for a in datasets(args.inputs):rows+=run(*a)
    out=pd.DataFrame(rows)
    out.to_csv(OUT/'benchmark.csv',index=False)
    print(out.query('target!="plan"').groupby('policy')[['H','J','union']].mean())

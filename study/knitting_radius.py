"""Find the largest common conditional-cell perturbation retaining joint feasibility.

The prior is held at the July proportions. Evaluate the movement of the
class-conditional tables separately, without treating it as prior stability.
"""
from pathlib import Path
from itertools import combinations
import numpy as np
import pandas as pd
from textile_check import inputs, information, PRICE, FEE, PREREQ
from pool import solve, full

def run():
    logs, _, _, refs = inputs()
    scopes = [(i,) for i in range(4)] + list(combinations(range(4),2))
    q = logs['July']
    p = q.sum(axis=0)/q.sum()
    center = information(q,scopes)
    def trial(width,stage):
        bands={s:(np.maximum(0,a-width),np.minimum(1,a+width)) for s,(a,_) in center.items()}
        args=dict(prior=p,sizes=[3]*4,costs=[FEE]*4,budget=1,prereq=PREREQ,refs=refs,
                  moments=bands,price=PRICE,tau=.05,epsilon=0.)
        local=solve(**args)['stats']
        val,_=full(**args)
        assert abs(local['value']-val)<1.e-7
        return dict(stage=stage,width=width,psi=local['value'],full=val,
                    residual=local['residual'],agreement=abs(local['value']-val))
    left,right=trial(0.,'lower'),trial(.05,'upper')
    rows=[left,right]
    assert left['psi']<0<right['psi']
    for i in range(16):
        mid = trial((left['width']+right['width'])/2,f'bisection_{i+1}')
        rows.append(mid)
        if mid['psi']<=0: left=mid
        else: right=mid
    df=pd.DataFrame(rows).sort_values('width')
    assert df.psi.diff().dropna().min()>=-1e-8
    for name in ['August','new_lots']:
        target = information(logs[name],scopes)
        q = logs[name].sum(axis=0)/logs[name].sum()
        df[name+'_tv_prior']=abs(q-p).sum()/2
        df[name+'_max_cell']=max(abs(target[s][0]-center[s][0]).max() for s in scopes)
    print(df.to_string(index=False))
    df.to_csv(Path(__file__).parent/'results'/'knitting_radius.csv', index=False)
if __name__=='__main__': run()

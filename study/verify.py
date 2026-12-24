"""Integrity checks on all published MIPST-KNOW aggregate outputs."""
from pathlib import Path
import pandas as pd
import numpy as np
if not __debug__:raise RuntimeError('Run without -O')
out=Path(__file__).parent/'results'
def load(s):return pd.read_csv(out/(s+'.csv'))
a=load('exact_binary')
assert len(a)==42
b=a[a.half_width==0]
assert len(b)==7
np.testing.assert_allclose(b.V_witness_lower,.225)
np.testing.assert_allclose(b.W_analytic_upper,.225/b.m)
np.testing.assert_allclose(b.V_outer_lp_upper,b.V_witness_lower)
np.testing.assert_allclose(b.W_analytic_upper,b.W_witness_lp_lower)
assert (a.witness_max_marginal_change<=a.half_width+1e-10).all()
assert (a.ratio_certified_lower<=a.m+1e-9).all()
assert (a.budget<=a.n_binary).all()
for file,n in [('pool_checks',24),('robust_family_checks',48)]:
    z=load(file);assert len(z)==n and z.gap.abs().max()<1e-8
z=load('pool_scale');assert len(z)==16
assert z.residual.max()<1e-7 and z.treewidth.max()==2
p=z.pivot(index=['n','mode'],columns='info',values='value')
assert (p.pairs<=p.single+1e-9).all() and p.loc[(60,'combined'),'pairs']<0<p.loc[(60,'combined'),'single']
for tag in ['ratio','modular']:
    a=load('robust_family_'+tag)
    np.testing.assert_allclose(a.robust_lp,a.robust_formula)
    np.testing.assert_allclose(a.known_law_witness_lp,a.known_law_formula)
b=load('benchmark')
assert not b.duplicated(['dataset','target','policy']).any()
assert len(b)==154 and b.tests.max()<2.0000001 and b.tests.min()>=0 and b.residual.max()<1e-7
assert b[b.target!='plan'].groupby('policy').size().eq(8).all()
np.testing.assert_allclose(b.err+.02*b.tests,b.J,atol=1e-8)
np.testing.assert_allclose(b.H,b[['H1','H2','H3']].max(axis=1),atol=1e-8)
assert (b.H<=b.union+1e-8).all() and (b.union<=b.err+1e-8).all()
p=b[b.target=='plan'].pivot(index='dataset',columns='policy',values='worst_fit')
assert (p.pair<=p.single+1e-7).all()
print('Verified 42 binary instances, 72 LP comparisons, 16 structured runs and 154 application rows.')

# Distinguish membership of empirical tables from validity in future use.
from pool import variable_count, obligations
a=load('coverage')
assert len(a)==8 and not (a.in_pairs.any() or a.in_single.any())
assert (a.singleton_max>0).all() and (a.pair_max>0).all()
assert a.treewidth.eq(3).all() and a.leaves.eq(12).all()
log=b.set_index(['dataset','target','policy'])
for x in a.itertuples():
    for method in ['joint','minJ']:
        for stage,label in [('plan','plan'),('target',x.target)]:
            v=log.loc[x.dataset,label,method]
            assert abs(v.H-getattr(x,method+'_'+stage))<2e-7
        assert abs(getattr(x,method+'_mix')-getattr(x,method+'_plan'))<=x.prior_tv+1e-10
    assert abs(x.d_plan+x.class_mix+x.conditional-x.d_target)<1e-10
    assert abs(x.class_mix)<=2*x.prior_tv+1e-10
    groups=[tuple(range(i,x.n,4)) for i in range(4)]
    pairs=log.loc[x.dataset,'plan','joint'].refs.split('|')
    refs=[]
    for pair in pairs:
        i,j=map(int,pair.split('-'))
        refs.append([(tuple(a if r==i else b if r==j else -1 for r in range(x.n)),0,2)
                     for a in range(2) for b in range(2)])
    assert variable_count([2]*x.n,x.classes,groups,refs,obligations(refs,.05,0),x.states)==x.variables
    if x.dataset=='gas':
        assert variable_count([2]*16,6,[tuple(range(16))],refs,obligations(refs,.05,0),513)==2359815
s=load('gas_threshold')
assert len(s)==2 and s.psi.iloc[0]>0>s.psi.iloc[1] and s.residual.max()<1e-7
assert 0<s.tolerance.iloc[1]-s.tolerance.iloc[0]<2e-6 and s.tolerance.min()>.05
print('Verified all eight coverage diagnostics, LP sizes and the gas planning bracket.')

"""Offline cross-checks of the stored policy sensitivity envelopes."""
from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parent / 'results'
TOL = 1.e-9


def check_bounds(row, tolerance, H, gap):
    assert row.slack==1e-8
    for name,val in [('H',H),('gap',gap),('Z',max(H-tolerance,gap))]:
        assert abs(row[name+'_returned']-val)<TOL
        assert row[name+'_min']-TOL<=val<=row[name+'_max']+TOL
    assert row.Z_min>=max(row.H_min-tolerance,row.gap_min)-TOL
    assert abs(row.Z_max-max(row.H_max-tolerance,row.gap_max))<TOL


def run():
    assert __debug__
    source = pd.read_csv(ROOT/'benchmark.csv',dtype={'target':str})
    log = source.set_index(['dataset','target','policy'],verify_integrity=True)
    b = pd.read_csv(ROOT/'binary_ties.csv',dtype={'target':str})
    assert len(b)==16 and set(b.rule)=={'joint','minJ'}
    assert not b.duplicated(['dataset','target','rule']).any()
    for _,r in b.iterrows():
        plan = log.loc[r.dataset,'plan',r.rule]
        val = plan.J if r.rule=='minJ' else plan.worst_fit
        assert abs(r.optimum-val)<TOL
        x = log.loc[r.dataset,r.target,r.rule]
        check_bounds(r,.05,x.H,x.gap)
    def by_rule(name):
        return b.loc[b.rule==name].set_index(['dataset','target']).sort_index()
    joint = by_rule('joint')
    loss = by_rule('minJ')
    assert len(joint)==8 and joint.index.equals(loss.index)
    win = joint.H_max+TOL<loss.H_min
    reversal = joint.H_min>loss.H_max+TOL
    assert set(joint[win].index)=={('gas','8'),('gas','9'),('gas','10'),('digits','test'),('hyd20','20')}
    assert set(joint[reversal].index)=={('hyd3','3')}
    assert joint.H_max.mean() < loss.H_min.mean()-.0804
    assert (joint.Z_max<=0).sum()==2 and (joint.Z_min<=0).sum()==3
    report = b.groupby('rule')[['H_min','H_returned','H_max','Z_min','Z_max']].mean()
    print('Means of log-specific endpoints (outer bounds because gas fits are shared)')
    print(report.to_string(float_format=lambda z:f'{z:.9f}'))
    print('Wins, reversals, unresolved',win.sum(),reversal.sum(),(~(win|reversal)).sum())
    k = pd.read_csv(ROOT/'knitting_ties.csv').set_index(
        ['tau','menu','method','target'],verify_integrity=True)
    assert len(k)==8
    base = pd.read_csv(ROOT/'textile_check.csv').set_index(
        ['cap','tau','menu','method'],verify_integrity=True)
    for (tau,menu,method,target),r in k.iterrows():
        x = base.loc[1.,tau,menu,method]
        assert abs(r.psi-x.psi)<TOL
        check_bounds(r,tau,x[target+'_H'],x[target+'_gap'])
    for method in ['point','band']:
        assert k.loc[(.05,'pairs',method,'August'),'Z_max']<0
        assert k.loc[(.05,'pairs',method,'new_lots'),'H_min']>.05
    p = k.loc[(.03,'pairs','point','August')]
    f = k.loc[(.03,'full','point','August')]
    assert p.H_max<.03 and p.gap_min<0<p.gap_max and p.Z_min<0<p.Z_max
    assert f.H_min>.03 and f.gap_min>0
    print('Checked 16 binary and eight knitting replay envelopes.')


if __name__=='__main__':
    run()

"""Consistency checks for the added experiments. Run without python -O."""
from pathlib import Path
import numpy as np
import pandas as pd
from planning import intervals
from paired_replay import summarise, pairs
from textile_check import inputs
from scipy.stats import binom

out=Path(__file__).parent/'results'
def tab(name):return pd.read_csv(out/(name+'.csv'))
def close(x,y,tol=2.e-7):np.testing.assert_allclose(x,y,rtol=0,atol=tol)

if not __debug__: raise RuntimeError('Assertions must be enabled')
a=tab('grouped_parity')
assert a.shape[0]==2 and a.max_value_error.max()<1.e-10
for key in ('theory','local_lp','full_primal','matrix_primal','weighted_min'):
    close(a[key],[4/15,8/35])
assert a.columns.is_unique and a['columns'].to_list()==[348,1572]
print('Checked both grouped game values and four numerical witnesses.')
for n in [0,1,7,44,64,256]:
    counts=np.arange(n+1)
    lo,hi=intervals(counts,n,64)
    assert lo[0]==0 and hi[-1]==1 and np.all(lo<=hi)
    if n:
        close(binom.sf(counts[1:]-1,n,lo[1:]),np.full(n,.05/128),1.e-10)
        close(binom.cdf(counts[:-1],n,hi[:-1]),np.full(n,.05/128),1.e-10)
s=tab('planning_simulation')
assert len(s)==1200 and s.M.eq(64).all() and s.groupby('seed').N.nunique().eq(4).all()
assert s.point.max()<=0 and s.groupby('N').size().eq(300).all()
assert s.groupby('N').covered.sum().to_list()==[294,292,288,295]
assert s.assign(ok=s.band<=0).groupby('N').ok.sum().to_list()==[0,0,300,300]
close(s.groupby('N').band.median(),[.197776383,.032042941,-.015002005,-.030097288])
log=pd.read_csv(out/'benchmark.csv',dtype={'target':str})
for task,sizes,M in [('digits',[110,221,449],1280),('wine',[10,21,44],258)]:
    z=tab('planning_'+task)
    assert z.M.eq(M).all() and z.groupby('N').size().to_dict()==dict(zip(sizes,[5,5,1]))
    assert z[['point_resid','band_resid']].max().max()<1.e-7
    assert (z.point<=z.band+1.e-7).all()
    base=log[(log.dataset==task)&(log.policy=='joint')].set_index('target')
    last=z.loc[z.N==max(sizes)].iloc[0]
    close([last.point,last.point_H,last.point_J],[base.at['plan','worst_fit'],base.at['test','H'],base.at['test','J']])
assert (s.point<=s.band+1.e-7).all() and s[['point_resid','band_resid']].max().max()<1.e-7
print('Checked binomial tails, 1,200 simulated fits and 22 stratified designs, each solved twice.')
for name,source in [('paired_correctness',pairs),('replay_weighting',summarise)]:
    y=pd.DataFrame(source(log))
    saved=tab(name)
    assert len(y)==len(saved)
    for k in y.select_dtypes('number'):close(y[k],saved[k])
w=tab('replay_weighting')
w=w[w.policy=='joint'].set_index('weighting')
assert w.loc['equal_environments','H_minus_raw']<0<w.loc['equal_datasets','H_minus_raw']
assert (w.H_minus_loss<0).all()
assert (log.query('target=="plan" and policy=="joint"').worst_fit<=0).sum()==2
a=log.query('target!="plan" and policy=="joint"')
assert ((a.H<=.05)&(a.gap<=0)).sum()==3
print('Checked all aggregate reweightings, signed planning decisions and paired correctness tables.')
inputs()
t=tab('textile_check')
assert len(t)==18 and t.agreement.max()<1e-8 and t.residual.max()<1e-7
z=t.query('cap==1 and tau==.05').set_index(['menu','method'])
assert z.at[('pairs','point'),'psi']<0<z.at[('pairs','band'),'psi']
assert z.at[('pairs','point'),'August_H']<.05<z.at[('pairs','point'),'new_lots_H']
for key,group in t.groupby(['menu','method']):
    assert z.at[key,'psi']<=group.psi.min()+1e-7
r=tab('knitting_radius').sort_values('width')
assert len(r)==18 and r.psi.diff().dropna().min()>=-1e-7 and r.agreement.max()<1.e-7
low=r[r.psi<=0].iloc[-1]
high=r[r.psi>0].iloc[0]
assert 0<high.width-low.width<1e-6 and r.August_max_cell.min()>high.width
close(r.psi.iloc[0],z.at[('pairs','point'),'psi'])
print('Checked 18 knitting specifications and 18 solutions for the perturbation threshold.')
print('Final numerical bracket',low.width,high.width)

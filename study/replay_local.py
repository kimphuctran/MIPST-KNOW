"""Refit the eleven original binary policies offline on Wine and Digits.

Compare each held-out and planning result to the archived table. A mismatch
can reflect software versions or a change in the optimiser returned at ties.
"""
import numpy as np
import pandas as pd
from sklearn.datasets import load_wine, load_digits
from sklearn.model_selection import train_test_split
from benchmark import SEED, OUT, run

targets = pd.read_csv(OUT/'benchmark.csv')
for name,data in [('wine',load_wine()),('digits',load_digits())]:
    y=data.target
    X = data.data.reshape(-1,4,2,4,2).transpose(0,1,3,2,4).reshape(-1,16,4) if name=='digits' else data.data[:,:,None]
    tr,rest=train_test_split(np.arange(len(y)),train_size=.5,stratify=y,random_state=SEED)
    pl,te=train_test_split(rest,test_size=.5,stratify=y[rest],random_state=SEED+1)
    def mask(t):
        return np.isin(np.arange(len(y)),t)
    rows=run(name,X,y,mask(tr),mask(pl),{'test':mask(te)})
    a=pd.DataFrame(rows).set_index(['target','policy']).sort_index()
    b=targets[targets.dataset==name].set_index(['target','policy']).sort_index()
    assert a.index.equals(b.index)
    for col in ['H','union','H1','H2','H3','err','tests','J','gap','worst_fit']:
        print(name,col,np.nanmax(np.abs(a[col]-b[col])),flush=True)
        np.testing.assert_allclose(a[col],b[col],atol=2e-7,rtol=0)

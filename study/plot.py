from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import PercentFormatter
root=Path(__file__).parent
out=root.parent/'paper'
out.mkdir(exist_ok=True)
x=pd.read_csv(root/'results/exact_binary.csv')
b=pd.read_csv(root/'results/benchmark.csv')
b=b[b.target!='plan']
plt.rcParams.update({'font.size':8,'axes.spines.right':False,'axes.spines.top':False,'axes.titlelocation':'left','axes.titleweight':'bold','axes.titlesize':10,'pdf.fonttype':42})
fig,(a,c)=plt.subplots(1,2,figsize=(7.1,2.95),layout='constrained',gridspec_kw={'width_ratios':[1,1.3]})
for e,col,sym in [(0,'#1c374f','o'),(.01,'#008875','s'),(.05,'#65599b','^')]:
 d=x[x.half_width==e];a.plot(d.m,d.ratio_certified_lower,marker=sym,c=col,label='Exact' if not e else f'±{100*e:.0f} pp',ms=4)
a.set(xticks=[2,4,6,8,10],xlabel='Number of references',ylabel='Information ratio',title='A   Binary construction')
a.grid(axis='y',alpha=.15);a.legend(frameon=False,loc='upper left')
tags=['Gas 8','Gas 9','Gas 10','Hyd. 100','Hyd. 3','Hyd. 20','Digits','Wine']
for k,col,sym,label in [('minJ','#65599b','^','Loss only'),('raw_fixed','#1c374f','s','Raw pair'),('joint','#008875','o','Combined')]:
 d=b[b.policy==k];c.scatter(d.H,range(8),facecolors='none' if k!='joint' else col,edgecolors=col,marker=sym,label=label,s=23)
c.set(yticks=range(8),yticklabels=tags,title='B   Evaluation records',xlabel='Worst new-error rate',xlim=(-.012,.51));c.invert_yaxis()
c.grid(axis='x',alpha=.15);c.xaxis.set_major_formatter(PercentFormatter(1,decimals=0));c.legend(frameon=False,loc='center right')
fig.savefig(out/'comparison.pdf',metadata={'CreationDate':None})

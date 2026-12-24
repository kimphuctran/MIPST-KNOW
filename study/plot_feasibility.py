"""Generate the manuscript figure on sampling and disclosure from aggregate CSVs."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
root=Path(__file__).resolve().parent
result=root/'results'
out=root.parent/'paper'
out.mkdir(exist_ok=True)
sim=pd.read_csv(result/'planning_simulation.csv')
knit=pd.read_csv(result/'textile_check.csv')
knit=knit.loc[(knit.cap==1.)&(knit.tau==.05)].set_index(['menu','method'])
plt.rcParams.update({'font.size':8.7,'axes.spines.right':False,'axes.spines.top':False,
                     'axes.titlelocation':'left','axes.titleweight':'bold',
                     'axes.titlesize':9.4,'axes.titlepad':9,'pdf.fonttype':42,
                     'axes.spines.left':False,'axes.spines.bottom':False,
                     'xtick.major.size':0,'ytick.major.size':0})
fig,(a,b)=plt.subplots(1,2,figsize=(7.1,2.88),gridspec_kw={'width_ratios':[1.1,1.]})
fig.subplots_adjust(left=.097,right=.982,top=.858,bottom=.269,wspace=.31)
navy,teal,orange='#1c374f','#007b71','#65599b'
for ax in [a,b]:
    ax.set_axisbelow(True)
    ax.grid(axis='y',linewidth=.5,color='#dfe3e6')
    ax.axhline(0,color='#3b4751',linewidth=.85)
    ax.tick_params(pad=4)
a.set_title('A   Planning sample size')
g=sim.groupby('N')
for offset,kind,col,mark in [(-.075,'point',navy,'o'),(.075,'band',orange,'s')]:
    v=g[kind].quantile([.05,.5,.95]).unstack()
    x=np.arange(len(v))+offset
    a.errorbar(x,v[.5],yerr=[v[.5]-v[.05],v[.95]-v[.5]],color=col,fmt=mark,ms=4,capsize=2,lw=1.1)
    a.plot(x,v[.5],c=col,lw=.8,alpha=.7)
a.set(xticks=range(4),xticklabels=['64','256','1,024','4,096'],ylabel=r'Worst violation $\Psi_B$',
      yticks=[-.05,0,.05,.1,.15,.2,.25],ylim=(-.064,.275),xlim=(-.28,3.28),xlabel='Records per class')
b.set_title('B   Ordered knitting panels')
groups=['single','pairs','full']
for i,grp in enumerate(groups):
    v=knit.loc[(grp,'point'),'psi']
    b.plot(i,v,'o',color=navy,ms=5,zorder=3)
    b.annotate(f'{v:+.3f}',(i,v),textcoords='offset points',xytext=(0,-12),ha='center',color=navy,fontsize=8)
    if i<2:
        u=knit.loc[(grp,'common_band' if i==0 else 'band'),'psi']
        b.plot([i,i],[v,u],color='#9aa8b2',lw=1,zorder=1)
        b.plot(i,u,'s',color=orange,ms=4.5,zorder=3)
        b.annotate(f'{u:+.3f}',(i,u),textcoords='offset points',xytext=(0,6),ha='center',color=orange,fontsize=8)
b.set(xticks=range(3),xticklabels=['Single','Pairs','Full joint'],yticks=[-.02,0,.02,.04,.06],
      ylim=(-.037,.071),xlim=(-.48,2.48),xlabel='July planning information')
fig.legend(handles=[Line2D([0],[0],ls='none',marker=mk,color=c,ms=5,label=t) for c,mk,t in
                    [(navy,'o','Empirical equalities'),(orange,'s','Simultaneous intervals')]],
           loc='lower center',bbox_to_anchor=(.52,-.003),frameon=False,ncol=2,handletextpad=.1,columnspacing=2)
fig.savefig(out/'feasibility.pdf',metadata={'CreationDate':None})

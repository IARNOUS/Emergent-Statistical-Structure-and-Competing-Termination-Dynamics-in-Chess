"""Rebuild the platform diagnostics from the verified public aggregate replay."""
import csv
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
def read(k):
    with open('audit-'+k+'.csv') as f:return list(csv.DictReader(f))
reserves=read('reserves')
profiles=read('profiles')
fits=read('contrasts')
assert abs(float(next(r['estimate'] for r in fits if r['spec']=='both' and r['term']=='H'))-.00301977125673)<1e-10
def share(c,s):
    counts=[sum(int(r['n']) for r in reserves if int(r['stage'])==s and int(r['bin'])==k and (c==6 or int(r['control'])==c)) for k in range(5)]
    assert not counts[0]
    if c==6: assert (sum(counts),counts[4])==[(1098372,590929),(3727866,26573)][s]
    return counts[4]*100/sum(counts)
plt.rcParams.update({'font.size':9,'font.family':'DejaVu Sans','pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'text.color':'#18354A','axes.labelcolor':'#18354A','xtick.color':'#18354A','ytick.color':'#18354A'})
fig,(a,b)=plt.subplots(1,2,figsize=(7.05,2.92))
fig.subplots_adjust(left=.085,right=.97,wspace=.34,bottom=.19,top=.78)
blue,red,green='#176992','#bc4817','#007569'
for ax in [a,b]:
    ax.tick_params(length=0,pad=4)
    ax.set_axisbelow(True)
a.set_title('A   Over half the base time left',loc='left',fontsize=10,weight='bold',pad=26)
a.grid(axis='x',color='#dbe2e5')
a.set_yticks(range(6),['1+0','3+0','3+2','5+0','10+0','10+5'])
a.invert_yaxis()
for s,label,color,mark in [(0,'Early',red,'o'),(1,'Late',blue,'s')]:
    a.scatter([share(c,s) for c in range(6)],range(6),s=24,label=label,color=color,marker=mark)
a.set(xlim=(-3,101),xticks=range(0,101,20),xlabel='Share of time forfeits (%)')
b.set_title('B   Rating response by prior play',loc='left',fontsize=10,weight='bold',pad=26)
b.grid(axis='y',color='#dbe2e5')
xs=np.arange(900,2101,200)
for spec,label,color,mark in [('0','All',blue,'o'),('5','5+',red,'s'),('10','10+',green,'^')]:
    ys=[]
    for x in xs:
        values=[float(r['slope'])*100 for r in profiles if r['spec']=='profile_'+spec and int(r['band'])==x]
        assert len(values)==6
        ys.append(np.mean(values))
    b.plot(xs,ys,label=label,marker=mark,ms=4,lw=1.3,color=color)
b.set(xticks=xs[::2],xlabel='Mean rating midpoint',ylabel='Score response (pp)')
for ax in [a,b]:ax.legend(loc='lower left',bbox_to_anchor=(0,1.01),borderaxespad=0,ncol=3,frameon=False,fontsize=8,columnspacing=.85,handletextpad=.3)
fig.savefig('figures/platform.pdf')

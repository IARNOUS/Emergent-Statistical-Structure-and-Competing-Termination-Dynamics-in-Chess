"""Matched-margin diagnostics on all five archives. Exploratory after inspection."""
import pandas as pd,numpy as np,sys
from scipy.special import expit,logit
from pathlib import Path
out=Path('report');out.mkdir(exist_ok=True)
ctl=['60+0','180+0','180+2','300+0','600+0','600+5']
base=Path(sys.argv[1])
d=pd.read_csv(base/'results/provenance/extended_hist.csv.gz')
d=d[d.control.isin(ctl)&d.rating.between(800,2199)&d.gap.between(-100,99)&d.cause.isin(['checkmate','normal_decisive_nonmate','clock'])&d.result.isin(['1-0','0-1'])].copy()
t=(d.plies+1)//2
d['j']=np.select([t.between(11,20),t.between(41,50)],[1,4],-1)
d['out']=2*(d.cause=='clock').astype(int)+(d.result=='0-1').astype(int)
d['r']=d.rating//200*200
d=d[d.j!=-1]
grad=pd.read_csv(base/'figures/gradient_archive_comparison.csv')
g=np.arange(-.875,1,.25)
x=np.arange(-6,7,2)
def assess(q):
    # q c,r,g,s
    a=np.einsum('crgs,g,r->cs',q,g,x)/((g@g)*(x@x))
    return a[:,1]-a[:,0],-a[:,0].mean(),a[:,1].mean()
def match(odds):
    # bisection for board logit, keeping marginal white wins and channel shares fixed
    a=np.full_like(p,-55.);b=-a
    for i in range(60):
        z=(a+b)/2
        errs=(1-u)*expit(z)+u*expit(z+odds)-p
        a=np.where(errs<0,z,a);b=np.where(errs<0,b,z)
    assert abs(errs).max()<1e-10
    return expit(z+odds)-expit(z)
rows=[]
for m in ['jan','sep','oct','nov','holdout']:
    df=d if m=='holdout' else pd.read_csv('estimates/s-'+m+'/all.csv')
    df=df[df.j.isin([1,4])&(df.out<4)]
    v=np.zeros((6,7,8,2,4))
    np.add.at(v,(df.control.map(dict(zip(ctl,range(6)))),(df.r-800)//200,(df.gap+100)//25,(df.j==4).astype(int),df.out),df['count'])
    B,W,C,K=np.moveaxis(v,-1,0)
    assert (v>0).all(),(m,v.min())
    p=(B+C)/v.sum(axis=-1);u=(C+K)/v.sum(axis=-1)
    qb=B/(B+W);qc=C/(C+K)
    ell=logit(qc)-logit(qb)
    assert np.max(abs(match(ell)-(qc-qb)))<1e-10
    h,early,late=assess(qc-qb)
    tab=grad[(grad.month==m)&grad.control.isin(ctl)].pivot(index='control',columns='cause',values='gradient').loc[ctl]
    assert np.max(abs(h-(tab.clock_win-tab.board_decisive).values))<1e-10
    row=dict(month=m,N=int(v.sum()),H=h.mean(),early=early,late=late)
    for dim,k in [(2,'gap'),(3,'stage'),(1,'band')]:
        row[k]=assess(match(ell.mean(axis=dim,keepdims=True)))[0].mean()
    # x1000 contributions for controls saved separately in the heatmap inputs
    rows.append(row)
pd.DataFrame(rows).to_csv(out/'margins.csv',index=False)
print(pd.DataFrame(rows).to_string(index=False))

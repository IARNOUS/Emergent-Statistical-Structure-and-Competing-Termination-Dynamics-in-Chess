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
from scipy.optimize import minimize
samples=[]
rows=[]
for m in ['jan','sep','oct','nov','holdout']:
    df=d if m=='holdout' else pd.read_csv('estimates/s-'+m+'/all.csv')
    df=df[df.j.isin([1,4])&(df.out<4)]
    v=np.zeros((6,7,8,2,4))
    np.add.at(v,(df.control.map(dict(zip(ctl,range(6)))),(df.r-800)//200,(df.gap+100)//25,(df.j==4).astype(int),df.out),df['count'])
    samples.append(v)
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

# Conditional winner model given the channel and stage. Full archive counts.
# Common control x band x stage x channel intercept, control x stage x channel gap slope.
# Compare shared band effects with fully control-specific slopes.
def design(kind):
    t,r,k,s,c=np.indices((6,7,8,2,2)).reshape(5,-1)
    a=(t*7+r)*4+s*2+c
    b=t*4+s*2+c
    cols=[np.eye(168)[a],np.eye(24)[b]*g[k,None]]
    l=(g[k]*x[r]/6)[:,None]
    if kind=='shared':cols.append(l)
    if kind=='additive':cols.append(l*np.column_stack([np.ones(len(t)),s,c]))
    if kind=='stage_channel':cols.append(l*np.eye(4)[s*2+c])
    if kind=='control_bands':return np.column_stack([np.eye(168)[a],np.eye(168)[a]*g[k,None]])
    if kind=='bands':cols.append(np.eye(28)[r*4+s*2+c]*g[k,None])
    return np.column_stack(cols)
def score(q):
    h,e,l=assess(q[...,1]-q[...,0])
    return h.mean(),e,l
rows=[]
for i,m in enumerate(['jan','sep','oct','nov','holdout']):
    train=sum(a for j,a in enumerate(samples[:4]) if j!=i).reshape(-1,2)
    test=samples[i].reshape(-1,2)
    q=test[:,0]/test.sum(1)
    shape=(6,7,8,2,2)
    ref=score(q.reshape(shape))
    for kind in ['base','shared','additive','stage_channel','bands','control_bands']:
        X=design(kind)
        def f(w):
            z=X@w
            return (train.sum(1)@np.logaddexp(0,z)-train[:,0]@z)/train.sum(),X.T@(train.sum(1)*expit(z)-train[:,0])/train.sum()
        fit=minimize(f,np.zeros(X.shape[1]),jac=True,method='L-BFGS-B',options=dict(ftol=1e-15,gtol=1e-10,maxiter=5000))
        assert fit.success and np.max(abs(fit.jac))<1e-7
        z=X@fit.x
        loss=(test.sum(1)@np.logaddexp(0,z)-test[:,0]@z)/test.sum()
        pred=expit(z).reshape(shape)
        h,e,l=score(pred)
        rmse=np.sqrt(np.mean((np.einsum('crgsk,g->crsk',pred-q.reshape(shape),g)/(g@g))**2))
        rows.append([m,kind,*ref,h,e,l,loss,rmse,*((fit.x[-4:]/6).tolist() if kind=='stage_channel' else [np.nan]*4)])
df=pd.DataFrame(rows,columns='month model H early late pred predEarly predLate loss rmse EB EC LB LC'.split())
df.to_csv(out/'conditional.csv',index=False)
print(df.to_string(index=False))

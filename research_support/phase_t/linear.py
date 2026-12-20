"""Phase S: conditional prediction and forward integration over training landmark states."""
import numpy as np,pandas as pd,sys,json
from scipy import sparse
from scipy.optimize import minimize
from scipy.special import softmax
from pathlib import Path
out=Path('report');out.mkdir(exist_ok=True)
root=Path(sys.argv[1]); months=['jan','sep','oct','nov']
ct=['60+0','180+0','180+2','300+0','600+0','600+5']
D=(6,7,8);x=np.arange(-3.,4);z=x*x-4;g=np.arange(-.875,1,.25)
def response(p):
    return np.einsum('crg...,g->cr...',p,g)/(g@g)
def target(h):
    v=h[:,:,:,[1,4],:4].reshape(D+(2,2,2))
    assert v.sum(axis=-1).min()>=25
    return response(v[...,0]/v.sum(axis=-1))
def summarize(A):
    # c,r,stage,channel
    G=np.einsum('crk,r->ck',A[:,:,1]-A[:,:,0],x)/56
    Q=np.einsum('crsk,r->csk',A,z)/84
    b,c=G.mean(axis=0)
    return dict(board=b,clock=c,H=c-b,positive=int((G[:,1]>G[:,0]).sum()),q=Q.mean(axis=0).tolist(),curved=int((Q[:,:,0]>0).sum()),control=G.tolist(),profiles=A.mean(axis=0).tolist())
def pre(h):
    # White expected score including half credit for draws
    v=h.sum(axis=3)
    return (v[...,0]+v[...,2]+.5*v[...,4])/v.sum(axis=-1)
def logit(p):
    return np.log(p/(1-p))
def logistic(x):
    return 1/(1+np.exp(-x))


def get(m,name):
    return pd.read_csv(root/('s-'+m)/(name+'.csv'))
def hist(m):
    h=np.zeros(D+(5,5))
    for t,r,d,j,k,n in pd.read_csv('estimates/s-'+m+'/all.csv').itertuples(index=False,name=None):
        h[ct.index(t),(r-800)//200,(d+100)//25,j,k]+=n
    return h
def load(m):
    a=pd.read_csv('position_counts/s-'+m+'/landmarks.csv');u=pd.read_csv('position_counts/s-'+m+'/quality.csv');s=pd.read_csv('position_counts/s-'+m+'/sample.csv').iloc[0].to_dict()
    risk=pd.read_csv('position_counts/s-'+m+'/risk.csv');assert risk.n.sum()==s['eligible']
    a['month']=m
    a['t']=a.tc.map(dict(zip(ct,range(6))))
    a.r=(a.r-800)//200;a.g=(a.g+100)//25
    s['reject']=risk.groupby('flag').n.sum().to_dict()
    s['landmarks']=[]
    for j in [10,40]:
        b=a[a.j==j];v=u[u.j==j]
        assert b.n.sum()==risk.loc[(risk.flag=='ok')&(risk['at'+str(j)]==1),'n'].sum()
        N=b.n.sum();check=v.n.sum()
        q=lambda f: (v.n*f).sum()/check
        s['landmarks'].append(dict(j=j,N=N,exit=b.groupby('y').n.sum().to_dict(),deeper=check,
            position_same=q(v.p==v.P),side_same=q(np.sign(v.p-2)==np.sign(v.P-2)),
            move_same=.5*(q(v.w==v.W)+q(v.b==v.B)),
            pos_agree=(v.n*(v.w*v.W+v.b*v.B)).sum(),shallow=(v.n*(v.w+v.b)).sum(),deep=(v.n*(v.W+v.B)).sum(),
            shock=(b.n*(b.w+b.b)).sum()/(2*N),forcing=(b.n*(b.tac==2)).sum()/N))
    return a,s
def hot(index,N):
    return sparse.csr_matrix((np.ones(len(index)),(np.arange(len(index)),index)),shape=(len(index),N))
# No explicit rating x gap feature apart from the pregame calibrated gap.
def design(a,mode,slopes):
    t,r,l,c,p,b,w,h=[a[k].to_numpy(int) for k in ['t','r','g','clk','p','b','w','tac']]
    X=hot(t,6);R=hot(r,7)
    effective=g[l]*slopes[t,r]/slopes.mean(axis=1)[t]
    if mode in ['plain','linearonly']: effective=g[l]
    parts=[X,R,hot(t*7+r,42),effective[:,None],X.multiply(effective[:,None])]
    if mode not in ['rating','plain','linearonly']:
        parts.extend([hot(c,6),hot(t*6+c,36)])
    if mode not in ['rating','clocks','plain','linearonly']:
        parts.extend([hot(p,5),hot(p*6+c,30),hot(p*6+t,30)])
    if mode in ['tactics','full','band','time','state','local','linear','curve']:
        parts.extend([hot(h,3),hot(h*5+p,15)])
    if mode in ['quality','full','band','time','state','local','linear','curve']:
        loss=w+2*b
        parts.extend([hot(loss,4),hot(loss*5+p,20)])
    gap=g[l,None]
    if mode in ['band','time','state','local']:
        parts.append(R.multiply(gap))
    if mode in ['time','state','local']:
        parts.extend([hot(c,6).multiply(gap),hot(r*6+c,42).multiply(gap)])
    if mode in ['state','local']:
        parts.extend([hot(p,5).multiply(gap),hot(r*5+p,35).multiply(gap)])
    if mode=='local':
        parts.append(hot(t*7+r,42).multiply(gap))
    if mode in ['linear','curve','linearonly']:
        dr=(r-3)/3
        parts.append((g[l]*dr)[:,None])
        if mode=='curve': parts.append((g[l]*(dr**2-4/9))[:,None])
    return sparse.hstack(parts,format='csr')
def fit(X,counts):
    N=counts.sum(axis=1,keepdims=True)
    # Fixed L2 coefficient 5 on sum of record log losses.
    def fun(flat):
        w=flat.reshape(-1,6);Z=X@w;Z-=Z.max(axis=1,keepdims=True);e=np.exp(Z);den=e.sum(axis=1,keepdims=True)
        ll=(N*np.log(den)).sum()-(counts*Z).sum()+2.5*(flat@flat)
        return ll,(X.T@(N*(e/den)-counts)+5*w).ravel()
    res=minimize(fun,np.zeros(X.shape[1]*6),jac=True,method='L-BFGS-B',options=dict(maxiter=600,ftol=1e-10))
    if not res.success:raise ValueError(res.message)
    return res.x.reshape(-1,6)
def integrate(a,n,probs,prior,neutral=False):
    # p(state | control, rating, gap, landmark) from training only.
    # Back off within control and rating to all gaps.
    r=a.r.to_numpy();t=a.t.to_numpy();l=a.g.to_numpy()
    denom=np.bincount(t*7+r,weights=n,minlength=42)
    assert denom.min()>0
    pred=np.zeros(D+(6,))
    for j in range(8):
        weight=n*((l==j)+prior/denom[t*7+r])
        if neutral:weight=n
        np.add.at(pred[:,:,j],(t,r),probs[j]*weight[:,None])
    assert pred.sum(axis=-1).min()>0
    pred/=pred.sum(axis=-1,keepdims=True)
    assert np.allclose(pred.sum(axis=-1),1)
    v=pred[...,:4].reshape(D+(2,2))
    return response(v[...,0]/v.sum(axis=-1))
# Keep Phase S predictors, feature bands, search budgets, penalty and integration rule.
# Distinguish substituting better state frequencies from refitting the winner model.
def expanded(m):
    d=get(m,'design')
    a=get(m,'landmarks')
    assert len(d)==336 and (d.drawn==np.minimum(d.population,110)).all()
    assert (a.j==40).all()
    sample=get(m,'sample').iloc[0]
    assert sample.eligible==d.population.sum()
    risk=get(m,'risk')
    assert risk.n.sum()==d.drawn.sum()
    assert a.n.sum()==risk.loc[risk.flag=='ok','n'].sum()
    a=a.merge(d,on=['tc','r','g'],validate='many_to_one')
    a['month']=m;a['t']=a.tc.map(dict(zip(ct,range(6))))
    a.r=(a.r-800)//200;a.g=(a.g+100)//25
    a['wt']=a.population/a.drawn
    return a,dict(raw=int(sample.raw),population=int(d.population.sum()),drawn=int(d.drawn.sum()),usable=int(a.n.sum()),mincell=int(a.groupby(['t','r','g']).n.sum().reindex(pd.MultiIndex.from_product([range(6),range(7),range(8)]),fill_value=0).min()))
def default(v):
    if isinstance(v,np.generic):return v.item()
    raise TypeError(type(v))
O=pd.concat([load(m)[0] for m in months],ignore_index=True)
O['wt']=1.
A,C=zip(*(expanded(m) for m in months))
E=pd.concat(A,ignore_index=True)
H=np.stack([hist(m) for m in months])
keys=['t','r','g','clk','p','tac','w','b']
labels=['rating','clocks','position','tactics','quality','full']
def counts(a,cur,apply=True):
    d=cur.merge(a.reset_index(),on=keys,how='left',sort=False)
    w=d.n*(d.wt if apply else 1)
    n=np.zeros((len(a),6))
    np.add.at(n,(d['index'].to_numpy(),d.y.to_numpy()),w)
    assert np.isclose(n.sum(),w.sum())
    return n*(d.n.sum()/n.sum())
# Four independent held-month fits per specification. Each stage has its own coefficients.
# Neutralize state mix or explicit gap while holding the other path fixed.
rows=[]
for i,m in enumerate(months):
    slopes=response(logit(pre(H.sum(axis=0)-H[i])))
    Y=target(H[i])
    for mode,pen in [('full',5),('linear',5),('curve',5),('plain',5),('linearonly',5)]:
        row=dict(month=m,model=mode,penalty=pen,observed=summarize(Y)['H'])
        estimates=[]
        for j,cur in [(10,O[O.j==10]),(40,E)]:
            a=cur[keys].drop_duplicates().reset_index(drop=True)
            n=counts(a,cur[cur.month!=m]);v=counts(a,cur[cur.month==m])
            X=design(a,mode,slopes)
            base=n.sum(axis=1)>0
            w=fit(X[base],n[base]*5/pen)
            probs=softmax(X@w,axis=1)
            row['loss'+str(j)]=-(v*np.log(np.maximum(probs,1e-15))).sum()/v.sum()
            ab=a.loc[base].reset_index(drop=True)
            weights=n.sum(axis=1)[base]
            pp=[softmax(design(ab.assign(g=l),mode,slopes)@w,axis=1) for l in range(8)]
            fixed=[(pp[3]+pp[4])/2]*8
            estimates.append([integrate(ab,weights,u,50,b) for u,b in [(pp,False),(pp,True),(fixed,False),(fixed,True)]])
        for k,key in enumerate(['total','gap','mix','zero']):
            A0=np.stack([e[k] for e in estimates],axis=2)
            row[key]=summarize(A0)['H']
            if not k:
                row['rmse']=np.sqrt(((A0-Y)**2).mean())
                row['early']=summarize(np.stack([A0[:,:,0],A0[:,:,0]*0],axis=2))['H']
                row['late']=row['total']-row['early']
                row['obsEarly']=summarize(np.stack([Y[:,:,0],Y[:,:,0]*0],axis=2))['H']
                row['obsLate']=row['observed']-row['obsEarly']
        assert abs(row['zero'])<1e-10
        row['joint']=row['total']-row['gap']-row['mix']
        rows.append(row)
        print(m,mode,pen,row['total'],flush=True)
df=pd.DataFrame(rows)
df.to_csv(out/'fits.csv',index=False)
df.groupby(['model','penalty']).mean(numeric_only=True).to_csv(out/'means.csv')
assert abs(df[df.model=='full'].total.mean()+.000255)<.000002

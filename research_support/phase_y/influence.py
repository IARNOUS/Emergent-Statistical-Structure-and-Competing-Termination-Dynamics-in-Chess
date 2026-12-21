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
    parts=[X,R,hot(t*7+r,42),effective[:,None],X.multiply(effective[:,None])]
    if mode!='rating':
        parts.extend([hot(c,6),hot(t*6+c,36)])
    if mode not in ['rating','clocks']:
        parts.extend([hot(p,5),hot(p*6+c,30),hot(p*6+t,30)])
    if mode in ['tactics','full','band','time','state','local']:
        parts.extend([hot(h,3),hot(h*5+p,15)])
    if mode in ['quality','full','band','time','state','local']:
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

from scipy.linalg import solve
def differential(a,n,w,mode,slopes,sign):
    # Derivative of the ratio of integrated color probabilities.
    # Columns are total and state-frequency-only reconstructions.
    i=a.t.to_numpy()*7+a.r.to_numpy()
    l=a.g.to_numpy()
    N=np.bincount(i,n,minlength=42)
    Z=[design(a.assign(g=j),mode,slopes) for j in range(8)]
    P=[softmax(z@w,axis=1) for z in Z]
    grad=np.zeros((len(a),2)); vals=np.zeros(2)
    adj=np.zeros((8,len(a),6,2))
    for j in range(8):
        u=(l==j)+50/N[i]
        coeff=sign*np.tile(x,6)*g[j]/(6*56*(g@g))
        for k in [0,1]:
            targets=[j] if k==0 else [3,4]
            p=P[j] if not k else (P[3]+P[4])/2
            for h in [0,2]:
                dens=p[:,h]+p[:,h+1]
                den=np.bincount(i,n*u*dens,minlength=42)
                q=np.bincount(i,n*u*p[:,h],minlength=42)/den
                c=coeff*(1 if h else -1)
                vals[k]+=c@q
                b=c[i]/den[i]
                r=b*(p[:,h]-q[i]*dens)
                grad[:,k]+=u*r-50*np.bincount(i,n*r,minlength=42)[i]/N[i]**2
                for j0 in targets:
                    y=n*u*b/len(targets)
                    adj[j0,:,h,k]+=y*(1-q[i])
                    adj[j0,:,h+1,k]-=y*q[i]
    dw=np.zeros((w.size,2))
    for j in range(8):
        prob=P[j][:,:,None]
        delta=prob*(adj[j]-(adj[j]*prob).sum(axis=1,keepdims=True))
        dw+=(Z[j].T@delta.reshape(len(a),12)).reshape(-1,2)
    return vals,grad,dw
def adjoint(X,n,w,dw):
    prob=softmax(X@w,axis=1)
    L=w.size
    h=np.eye(L)*5
    for j in range(6):
        for k in range(j+1):
            vec=n*prob[:,j]*((j==k)-prob[:,k])
            m=(X.T@X.multiply(vec[:,None])).toarray()
            h[j::6,k::6]+=m
            if j!=k:h[k::6,j::6]+=m.T
    sol=solve(h,dw,assume_a='pos')
    assert np.max(np.abs(h@sol-dw))<1e-8
    return sol,prob
def read(j):
    blocks=[]
    for m in months:
        f=Path(sys.argv[2])/str(j)/m
        a=pd.read_csv(f/'private.csv',keep_default_na=False,dtype={'who':str,'other':str})
        a=a[a.j==j].copy()
        if j==40:
            d=pd.read_csv(f/'design.csv')
            a=a.merge(d,on=['tc','r','g'],validate='many_to_one')
            a['wt']=a.population/a.drawn
        else:a['wt']=1.
        a['month']=m;a['t']=a.tc.map(dict(zip(ct,range(6))))
        a.r=(a.r-800)//200;a.g=(a.g+100)//25
        blocks.append(a)
    return pd.concat(blocks,ignore_index=True)
stages=[read(10),read(40)]
assert [len(a) for a in stages]==[100208,144483]
ref=pd.read_csv('original.csv')
modes=['full','band']
effects=[]; fold=[]
for j,(cur,orig) in enumerate(zip(stages,[O[O.j==10],E])):
    a=orig[keys].drop_duplicates().reset_index(drop=True)
    summed=np.zeros((len(cur),4))
    for i,m in enumerate(months):
        slopes=response(logit(pre(H.sum(axis=0)-H[i])))
        d=cur[cur.month!=m].copy()
        d['rownum']=d.index
        d=d.merge(a.reset_index(),on=keys,validate='many_to_one')
        assert len(d)==sum(cur.month!=m)
        counts0=counts(a,orig[orig.month!=m])
        totals=np.zeros_like(counts0)
        ii=d['index'].to_numpy(); yy=d.y.to_numpy()
        wt=d.wt.to_numpy()*len(d)/d.wt.sum()
        np.add.at(totals,(ii,yy),wt)
        # Reconstruct the actual attached sample. Engine builds may vary.
        print('absolute histogram drift',j,m,abs(totals-counts0).sum()/len(d),flush=True)
        assert abs(totals-counts0).sum()/len(d)<0.10
        base=totals.sum(1)>0
        ix=(np.cumsum(base)-1)[ii]
        ab=a[base].reset_index(drop=True)
        n=totals[base].sum(1)
        for z,mode in enumerate(modes):
            X=design(ab,mode,slopes)
            w=fit(X,totals[base])
            value,grad,dw=differential(ab,n,w,mode,slopes,2*j-1)
            U,prob=adjoint(X,n,w,dw)
            Z=(X@U.reshape(w.shape[0],12)).reshape(len(ab),6,2)
            infl=(grad-(prob[:,:,None]*Z).sum(1))[ix]+Z[ix,yy]
            infl=wt[:,None]*(infl-np.average(infl,axis=0,weights=wt))
            summed[d.rownum.to_numpy(),2*z:2*z+2]+=infl/4
            t=ref[(ref.month==m)&(ref.model==mode)&(ref.penalty==5)].iloc[0]
            old=t.early if j==0 else t.late
            fold.append([m,mode,j,*value,old])
            print(fold[-1],flush=True)
    effects.append(summed)
fold=pd.DataFrame(fold,columns='month model stage total mix archived'.split())
fold.to_csv(out/'fold-check.csv',index=False)
allgames=pd.concat(stages,ignore_index=True)
idx=pd.factorize(pd.concat([allgames.who,allgames.other]))[0]
a,b=np.split(idx,2)
key=np.minimum(a,b).astype('int64')*(idx.max()+1)+np.maximum(a,b)
d=pd.factorize(key)[0]
rows=[]
for stage in [0,1,2]:
    val=fold if stage==2 else fold[fold.stage==stage]
    v=val.groupby('model')[['total','mix']].sum().loc[modes].to_numpy().ravel()/4
    S=np.vstack([x if stage==k or stage==2 else np.zeros_like(x) for k,x in enumerate(effects)])
    for tag,r in zip(['full','full_mix','band','band_mix','band_minus_full'],np.vstack([np.eye(4),[-1,0,1,0]])):
        score=S@r
        player=np.bincount(a,score,minlength=idx.max()+1)+np.bincount(b,score,minlength=idx.max()+1)
        dyad=np.bincount(d,score)
        var=player@player-dyad@dyad
        se=np.sqrt(var) if var>0 else np.nan
        est=v@r
        rows.append([stage,tag,est,se,est-1.959964*se,est+1.959964*se])
pd.DataFrame(rows,columns='stage model estimate se lower upper'.split()).to_csv(out/'dyadic.csv',index=False)
print(rows)

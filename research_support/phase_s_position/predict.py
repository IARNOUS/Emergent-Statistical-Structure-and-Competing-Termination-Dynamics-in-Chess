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
    a=get(m,'landmarks');u=get(m,'quality');s=get(m,'sample').iloc[0].to_dict()
    risk=get(m,'risk');assert risk.n.sum()==s['eligible']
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
    if mode in ['tactics','full']:
        parts.extend([hot(h,3),hot(h*5+p,15)])
    if mode in ['quality','full']:
        loss=w+2*b
        parts.extend([hot(loss,4),hot(loss*5+p,20)])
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
def integrate(a,n,probs,prior):
    # p(state | control, rating, gap, landmark) from training only.
    # Back off within control and rating to all gaps.
    r=a.r.to_numpy();t=a.t.to_numpy();l=a.g.to_numpy()
    denom=np.bincount(t*7+r,weights=n,minlength=42)
    assert denom.min()>0
    pred=np.zeros(D+(6,))
    for j in range(8):
        weight=n*((l==j)+prior/denom[t*7+r])
        np.add.at(pred[:,:,j],(t,r),probs[j]*weight[:,None])
    assert pred.sum(axis=-1).min()>0
    pred/=pred.sum(axis=-1,keepdims=True)
    assert np.allclose(pred.sum(axis=-1),1)
    v=pred[...,:4].reshape(D+(2,2))
    return response(v[...,0]/v.sum(axis=-1))
def fold(df,H,i):
    train=H.sum(axis=0)-H[i]
    slopes=response(logit(pre(train)))
    assert slopes.min()>0
    Y=target(H[i]);obs=summarize(Y)
    models={};preds={};audit={}
    labels=['rating','clocks','position','tactics','quality','full']
    for j in [10,40]:
        cur=df[df.j==j]
        # Collapse repeated rows before likelihood evaluation. Test weights never enter fitting.
        keys=['t','r','g','clk','p','tac','w','b']
        a=cur[keys].drop_duplicates().reset_index(drop=True)
        idx=cur.merge(a.reset_index(),on=keys,how='left',sort=False)
        n=np.zeros((len(a),6));v=np.zeros_like(n)
        for matrix,group in [(n,idx[idx.month!=months[i]]),(v,idx[idx.month==months[i]])]:
            np.add.at(matrix,(group['index'].to_numpy(),group.y.to_numpy()),group.n)
        assert n.sum()+v.sum()==cur.n.sum()
        weights=n.sum(axis=-1)
        base=weights>0
        cellcounts=np.bincount((a.t*56+a.r*8+a.g),weights=weights,minlength=336)
        audit[j]=dict(empty=int((cellcounts==0).sum()),below25=int((cellcounts<25).sum()),test=int(v.sum()),train=int(n.sum()),smallest_training_cell=int(np.bincount(a.t*56+a.r*8+a.g,weights=weights,minlength=336).min()))
        for key in labels:
            X=design(a,key,slopes)
            w=fit(X[base],n[base])
            probs=softmax(X@w,axis=1)
            loss=-(v*np.log(np.maximum(probs,1e-15))).sum()
            brier=(v.sum(axis=1)*(probs**2).sum(axis=1)).sum()-2*(v*probs).sum()+v.sum()
            models.setdefault(key,[]).append(dict(loss=loss,N=v.sum(),brier=brier))
            # Evaluate on the training states under each candidate signed gap.
            ab=a.loc[base].reset_index(drop=True)
            p=[softmax(design(ab.assign(g=l),key,slopes)@w,axis=1) for l in range(8)]
            for prior in ([50,5,200] if key in ('clocks','full') else [50]):
                tag=key if prior==50 else key+str(prior)
                preds.setdefault(tag,[]).append(integrate(ab,weights[base],p,prior))
    preds={k:np.stack(v,axis=2) for k,v in preds.items()}
    preds['calendar']=target(train)
    result={'observed':obs,'check':audit}
    for key,A in preds.items():
        d=summarize(A)
        d['rmse']=np.sqrt(((A-Y)**2).mean(axis=(0,1,2))).tolist()
        if key in models:d['scores']=models[key]
        result[key]=d
    return result
def default(v):
    if isinstance(v,np.generic):return v.item()
    raise TypeError(type(v))
A,C=zip(*(load(m) for m in months))
df=pd.concat(A,ignore_index=True)
H=np.stack([hist(m) for m in months])
results={}
for i,m in enumerate(months):
    print('Scoring',m,flush=True)
    results[m]=fold(df,H,i)
    results[m]['sample']=C[i]
    print(m,results[m]['full']['H'],flush=True)
assert sum(h[:,:,:,[1,4],:4].sum() for h in H)==67251306
(out/'results.json').write_text(json.dumps(results,default=default,allow_nan=False))
with (out/'comparison.csv').open('w') as f:
    f.write('month,model,board_G,clock_G,H,board_RMSE,clock_RMSE,log_loss,brier\n')
    for m in months:
        for k,d in results[m].items():
            if k in ['check','sample']:continue
            scores=d.get('scores',[])
            score=lambda q:sum(v[q] for v in scores)/sum(v['N'] for v in scores) if scores else ''
            print(m,k,d['board'],d['clock'],d['H'],*d.get('rmse',['','']),score('loss'),score('brier'),file=f,sep=',')

"""Exploratory development-only transfer. No read of September 2025."""
import numpy as np
import json, csv, sys
from pathlib import Path
root=Path(sys.argv[1]);out=Path('report');out.mkdir(exist_ok=True)
ct=['60+0','180+0','180+2','300+0','600+0','600+5']
months=['jan','sep','oct','nov']
x=np.arange(-3.,4);z=x*x-4;g=np.arange(-.875,1,.25)
D=(6,7,8)
def read(m,name):
    with open(root/('s-'+m)/(name+'.csv')) as f:
        r=csv.reader(f);next(r);yield from r

def data(m):
    h=np.zeros(D+(5,5));tr=np.zeros(D+(5,6,11));u=np.zeros((6,7,5,2,5))
    for t,r,d,j,k,n in read(m,'all'):
        h[ct.index(t),(int(r)-800)//200,(int(d)+100)//25,int(j),int(k)]+=int(n)
    for t,r,d,j,s,k,n in read(m,'transitions'):
        tr[ct.index(t),(int(r)-800)//200,(int(d)+100)//25,int(j),int(s),int(k)]+=int(n)
    for t,r,j,l,*v in read(m,'pace'):
        u[ct.index(t),(int(r)-800)//200,int(j),int(l)]=list(map(int,v))
    raw,eligible,complete,invalid=map(int,next(read(m,'coverage')))
    assert tr[:,:,:,0].sum()==complete
    for j in range(4):
        assert np.array_equal(tr[:,:,:,j,:,:6].sum(axis=-2),tr[:,:,:,j+1].sum(axis=-1))
    assert h.sum()>1000000 and u[...,0].sum()>0
    print(m,raw,eligible,complete,int(h.sum()),flush=True)
    return h,tr,u,dict(raw=raw,eligible=eligible,complete=complete,invalid=invalid,full=int(h.sum()),selected=int(h[:,:,:,[1,4],:4].sum()),moves=int(u[...,0].sum()))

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

def reconstruct(train,tr,states=True,cal=True,strength=200):
    # Group exits as board, flag or draw. Outcome of a decisive exit is
    # deliberately pooled over mean ratings, with a separate optional logit offset.
    if not states:
        q=tr.sum(axis=4,keepdims=True)
        tr=np.concatenate([q[...,:6].sum(axis=-1,keepdims=True),q[...,6:]],axis=-1)
    S=tr.shape[-2]
    v=tr[...,S:S+4].reshape(tr.shape[:-1]+(2,2))
    exitcounts=v.sum(axis=-1)
    counts=np.concatenate([tr[...,:S],exitcounts,tr[...,-1:]],axis=-1)
    # Regularize toward same band, step and state pooled over signed gaps.
    base=counts.sum(axis=2,keepdims=True)
    base=(base+.01)/(base.sum(axis=-1,keepdims=True)+.01*(S+3))
    P=(counts+strength*base)/(counts.sum(axis=-1,keepdims=True)+strength)
    assert np.max(abs(P.sum(axis=-1)-1))<1e-10
    # Winner kernel conditional on control, gap, stage, state and channel.
    # Shrink toward stage/channel/control/gap mean.
    a=v.sum(axis=1,keepdims=True)
    d=a.sum(axis=4,keepdims=True)
    pool=(d[...,0]+.5)/(d.sum(axis=-1)+1)
    win=(a[...,0]+strength*pool)/(a.sum(axis=-1)+strength)
    if cal:
        lp=logit(pre(train))
        # Only add the difference in pregame GAP slope. No stage or channel fitting.
        slope=response(lp)
        offset=(slope-slope.mean(axis=1,keepdims=True))[...,None]*g
        win=logistic(logit(win)+offset[...,None,None,None])
    risk=np.zeros(D+(S,));risk[...,int(states)]=1
    ans=[];accum=np.zeros(D)
    for j in range(5):
        mat=P[:,:,:,j]
        ex=risk[...,None]*mat[...,S:S+2]
        if j in [1,4]:
            prob=(ex*win[:,:,:,j]).sum(axis=-2)/ex.sum(axis=-2)
            ans.append(response(prob))
        accum+=(risk*mat[...,S:].sum(axis=-1)).sum(axis=-1)
        risk=np.einsum('...s,...st->...t',risk,mat[...,:S])
        assert np.max(abs(risk.sum(axis=-1)+accum-1))<1e-9
    return np.stack(ans,axis=2)
def pace(u):
    # Per-move measurements and equal-weight paired higher-minus-other contrasts.
    n=u[...,0];assert n.min()>0
    secs=u[...,1]/n;low=u[...,3]/n
    return dict(secondsByStage=(u[...,1].sum(axis=(1,3))/n.sum(axis=(1,3))).tolist(),
                lowByStage=(u[...,3].sum(axis=(1,3))/n.sum(axis=(1,3))).tolist(),
                pairedSeconds=(secs[...,1]-secs[...,0]).mean(axis=1).tolist(),
                pairedLow=(low[...,1]-low[...,0]).mean(axis=1).tolist(),
                rounding=int(u[...,4].sum()))
def evaluate(m,h,tr,u,coverage):
    test=h[m];train=h.sum(axis=0)-test;prefix=tr.sum(axis=0)-tr[m]
    Y=target(test); info=summarize(Y)
    preA=response(pre(test))
    info.update(coverage=coverage[m],pre=preA.tolist(),preQ=(preA@z/84).tolist(),pace=pace(u[m]))
    models={'calendar':target(train)}
    for states,cal,name in [(False,False,'flat'),(False,True,'scale'),(True,False,'clock'),(True,True,'both')]:
        models[name]=reconstruct(train,prefix,states,cal)
    for l in [25,800]:
        models['both'+str(l)]=reconstruct(train,prefix,True,True,l)
    # Alternative nonparametric proxy: scale board/clock response by the
    # training pregame response at each rating, separately by control.
    mult=response(pre(train));mult/=mult.mean(axis=1,keepdims=True)
    models['proportional']=mult[...,None,None]*target(train).mean(axis=1,keepdims=True)
    for name,A in models.items():
        d=summarize(A)
        d['rmse']=np.sqrt(((A-Y)**2).mean(axis=(0,1,2))).tolist()
        d['errorH']=abs(d['H']-info['H'])
        info[name]=d
    return info
h,t,u,c=zip(*(data(m) for m in months))
r={m:evaluate(i,np.stack(h),np.stack(t),np.stack(u),c) for i,m in enumerate(months)}
r['pooledPace']=pace(np.stack(u).sum(axis=0))
r['controls']=ct
print('coverage',sum(z['selected'] for z in c))
assert sum(z['selected'] for z in c)==67251306
(out/'results.json').write_text(json.dumps(r,allow_nan=False))
with (out/'summary.csv').open('w') as f:
 w=csv.writer(f)
 w.writerow(['month','model','B','C','H','earlyBoardQ','lateBoardQ','boardRMSE','clockRMSE'])
 for m in months:
  for name in ['observed','calendar','flat','scale','clock','both','both25','both800','proportional']:
   d=r[m] if name=='observed' else r[m][name]
   w.writerow([m,name,d['board'],d['clock'],d['H'],d['q'][0][0],d['q'][1][0],*d.get('rmse',['',''])])

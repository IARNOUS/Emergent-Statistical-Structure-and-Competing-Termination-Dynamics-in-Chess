"""September 2025 exploratory comparisons. Never save endpoints."""
import numpy as np, pandas as pd, sys
from pathlib import Path
root=Path(sys.argv[1])
data=[np.memmap(root/f'control-{i}.bin',mode='r',dtype='u4,u4,u2,u1,u1,u1,u1,u2') for i in range(6)]
rows=[]; profiles=[]; counts=[]
def activity(a,minimum):
    return (a['f5']>=16)&(a['f6']>=minimum)
selected=[x[x['f2']<224] for x in data]
a,b=[np.concatenate([x[k] for x in selected]) for k in ['f0','f1']]
key=(np.minimum(a,b).astype('uint64')<<32)+np.maximum(a,b)
order=np.argsort(key,kind='stable')
k=key[order]
start=np.r_[0,np.flatnonzero(k[1:]!=k[:-1])+1]
mx=int(max(a.max(),b.max()))+1
del k,key
results=[]; support=[]
def emit(name,bins,controls,n,term,point,s):
    p=np.bincount(a,s,minlength=mx)+np.bincount(b,s,minlength=mx)
    d=np.add.reduceat(s[order],start)
    v=p@p-d@d
    se=np.sqrt(v) if v>0 else np.nan
    results.append([name,bins,controls,n,term,point,se,point-1.959964*se,point+1.959964*se])
    if name=='full' and bins==8 and term=='H':
        assert n==15620421 and abs(point-.00596094695156)<1e-10 and abs(se-.00088540605)<1e-9
def estimate(bins,cap,history):
    parts=[]
    for i,x in enumerate(selected):
        keep=np.ones(len(x),bool)
        if history is not None:keep &= activity(x,history)
        if cap:keep &= (x['f2']%2==0)|((x['f4']>0)&(x['f4']<=cap))
        j=x['f2'][keep].astype(int)
        j=(j//32*bins+j//4%8//(8//bins))*4+j%4
        n=np.bincount(j,minlength=28*bins)
        y=x['f3'][keep]*.5
        q=np.bincount(j,y,minlength=len(n))/np.maximum(n,1)
        idx=np.arange(len(n))
        g=(2*np.arange(bins)+1-bins)/bins
        w=(idx//(4*bins)*2-6)/112*g[idx//4%bins]/(g@g)*(2*(idx//2%2)-1)
        sc=np.zeros(len(x))
        sc[keep]=w[j]*(y-q[j])/n[j]
        parts.append((int(n.min()),len(j),(w*q).reshape(-1,2).sum(0),sc))
    return parts
clock=np.concatenate([x['f2']%2==1 for x in selected])
for bins in (8,4,2):
    for date,configs in [(None,[('full',None,None),('cap50',3,None),('cap25',2,None),('cap10',1,None)]),
                         (0,[('late_dates',None,0),('prior5',None,5),('prior10',None,10),('joint5',3,5),('joint10',3,10)])]:
        ref=estimate(bins,None,date)
        for name,cap,hist in configs:
            parts=ref if cap is None and hist==date else estimate(bins,cap,hist)
            support.append([name,bins]+[r[0] for r in parts])
            use=[i for i,r in enumerate(parts) if r[0]>=25]
            if not use:continue
            ctrl=''.join(map(str,use))
            n=sum(parts[i][1] for i in use)
            def combine(z):
                P=np.mean([z[i][2] for i in use],axis=0)
                S=np.concatenate([r[3] if i in use else np.zeros_like(r[3]) for i,r in enumerate(z)])/len(use)
                return P,S
            p,s=combine(parts)
            H=p[1]-p[0]
            score=s*np.where(clock,1.,-1.)
            emit(name,bins,ctrl,n,'board',p[0],s*(~clock))
            emit(name,bins,ctrl,n,'clock',p[1],s*clock)
            emit(name,bins,ctrl,n,'H',H,score)
            if parts is not ref:
                q,t=combine(ref)
                emit(name,bins,ctrl,n,'change',H-(q[1]-q[0]),score-t*np.where(clock,1.,-1.))
            print(name,bins,ctrl,n,H,flush=True)
            del parts
pd.DataFrame(results,columns='spec bins controls n term estimate se lower upper'.split()).to_csv('review-estimates.csv',index=False)
pd.DataFrame(support,columns='spec bins bullet blitz3 blitz32 blitz5 rapid10 rapid105'.split()).to_csv('review-support.csv',index=False)

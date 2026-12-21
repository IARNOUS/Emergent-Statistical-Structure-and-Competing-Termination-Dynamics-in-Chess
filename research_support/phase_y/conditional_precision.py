"""Dyadic influence for the conditional reconstructions, using shared training players."""
import numpy as np,pandas as pd,sys
from pathlib import Path
from scipy.special import expit
from scipy.linalg import solve
root=Path(sys.argv[1])
original=pd.read_csv('conditional.csv')
test=pd.read_csv('audit-contrasts.csv')
cal=['jan','sep','oct','nov']
ctl=['60+0','180+0','180+2','300+0','600+0','600+5']
counts=np.zeros((6,7,8,2,4))
for m in cal:
    df=pd.read_csv('estimates/s-'+m+'/all.csv')
    df=df[df.j.isin([1,4])&(df.out<4)]
    np.add.at(counts,(df.control.map(dict(zip(ctl,range(6)))),(df.r-800)//200,(df.gap+100)//25,(df.j==4).astype(int),df.out),df['count'])
a=np.concatenate([np.memmap(root/f'control-{i}.bin',mode='r',dtype='u4,u4,u2,u1,u1') for i in range(6)])
assert len(a)==67251306
j=a['f2'].astype('uint16')
offset=0
for i in range(6):
    n=int(counts[i].sum())
    j[offset:offset+n]+=224*i
    offset+=n
lookup=j*2+(1-a['f3'])
obs=np.bincount(lookup,minlength=2688).reshape(-1,2)
assert np.array_equal(obs,counts.reshape(-1,2))
left=a['f0'].copy();right=a['f1'].copy()
del a
key=(np.minimum(left,right).astype('uint64')<<32)+np.maximum(left,right)
order=np.argsort(key,kind='quicksort')
key=key[order]
starts=np.r_[0,np.flatnonzero(key[1:]!=key[:-1])+1]
del key
mx=int(max(left.max(),right.max()))+1
def dyad(score):
    p=np.bincount(left,score,minlength=mx)+np.bincount(right,score,minlength=mx)
    d=np.add.reduceat(score[order],starts)
    return np.sqrt(p@p-d@d)
t,r,k,s,c=np.indices((6,7,8,2,2)).reshape(5,-1)
g=(k-3.5)/4
grp=(t*7+r)*4+s*2+c
intercept=np.eye(168)[grp]
weights=(2*r-6)/112*g/2.625*(2*s-1)*(2*c-1)/6
n=obs.sum(1)
rows=[]; effects={}
for model in ['bands','control_bands']:
    if model=='bands':
        # Reference rating band has no extra slope.
        extra=np.eye(28)[r*4+s*2+c][:,4:]
        slope=np.column_stack([np.eye(24)[t*4+s*2+c],extra])
    else:slope=intercept
    X=np.column_stack([intercept,g[:,None]*slope])
    w=np.zeros(X.shape[1])
    for step in range(30):
        p=expit(X@w)
        info=X.T@((n*p*(1-p))[:,None]*X)
        grad=X.T@(obs[:,0]-n*p)
        if abs(grad).max()<1e-6:break
        w+=solve(info,grad,assume_a='pos')
    assert abs(grad).max()<1e-5
    f=original[(original.month=='holdout')&(original.model==model)].iloc[0]
    for term,col,mask in [('early','predEarly',s==0),('late','predLate',s==1),('H','pred',s>=0)]:
        pred=(weights*mask)@p
        assert abs(pred-f[col])<2e-6,(pred,f[col])
        u=solve(info,X.T@(weights*mask*p*(1-p)),assume_a='pos')
        influence=(X@u)[:,None]*(np.array([1.,0.])[None,:]-p[:,None])
        effects[model,term]=influence.ravel()
        se=dyad(influence.ravel()[lookup])
        q=test[(test.spec=='primary')&(test.term==term)].iloc[0]
        resid=q.estimate-pred
        radius=1.959964*(se+q.se)
        rows.append([model,term,pred,se,resid,resid-radius,resid+radius])
        print(rows[-1],flush=True)
for term in ['early','late','H']:
    diff=effects['control_bands',term]-effects['bands',term]
    est=next(r[2] for r in rows if r[:2]==['control_bands',term])-next(r[2] for r in rows if r[:2]==['bands',term])
    se=dyad(diff[lookup])
    rows.append(['paired_change',term,est,se,np.nan,est-1.959964*se,est+1.959964*se])
pd.DataFrame(rows,columns='model term prediction train_se residual lower upper'.split()).to_csv('conditional-precision.csv',index=False)

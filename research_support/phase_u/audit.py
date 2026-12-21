"""September 2025 exploratory comparisons. Never save endpoints."""
import numpy as np, pandas as pd, sys
from pathlib import Path
root=Path(sys.argv[1])
data=[np.memmap(root/f'control-{i}.bin',mode='r',dtype='u4,u4,u2,u1,u1,u1,u1,u2') for i in range(6)]
rows=[]; profiles=[]; counts=[]
def report(name,a,b,terms):
    key=(np.minimum(a,b).astype('uint64')<<32)+np.maximum(a,b)
    order=np.argsort(key,kind='stable')
    k=key[order]
    start=np.r_[0,np.flatnonzero(k[1:]!=k[:-1])+1]
    mx=int(max(a.max(),b.max()))+1
    for tag,point,s in terms:
        p=np.bincount(a,s,minlength=mx)+np.bincount(b,s,minlength=mx)
        d=np.add.reduceat(s[order],start)
        v=p@p-d@d
        se=np.sqrt(v) if v>0 else np.nan
        rows.append([name,tag,len(a),point,se,point-1.959964*se,point+1.959964*se])
        print(rows[-1],flush=True)
        if name=='primary' and tag=='H':
            assert len(a)==15620421 and abs(point-.00596094695156)<1e-10 and abs(se-.00088540605)<1e-9
def activity(a,minimum):
    return (a['f5']>=16)&(a['f6']>=minimum)
def profile(name,minimum):
    parts=[]
    for i,x in enumerate(data):
        a=x if minimum is None else x[activity(x,minimum)]
        j=a['f2'].astype(int)
        j=np.where(j<224,j//4,j-224)
        n=np.bincount(j,minlength=56)
        assert n.min()>=25
        y=a['f3']*.5
        q=np.bincount(j,y,minlength=56)/n
        w=np.tile((np.arange(8)-3.5)/4/2.625,7)
        z=(q*w).reshape(7,8).sum(1)
        for r,v in enumerate(z):profiles.append([name,i,900+200*r,v,n.reshape(7,8)[r].sum()])
        # Local trough at 1500 relative to the two adjacent bands
        wt=w*np.repeat([0,0,.5,-1,.5,0,0],8)/6
        parts.append((a['f0'].copy(),a['f1'].copy(),wt[j]*(y-q[j])/n[j],wt@q))
    a,b,s=[np.concatenate(v) for v in list(zip(*parts))[:3]]
    point=sum(v[3] for v in parts)
    del parts
    report(name,a,b,[('local_trough',point,s)])
selected=[x[x['f2']<224] for x in data]
for i,x in enumerate(selected):
    j=x['f2']
    t=np.bincount((j//32*2+j//2%2)*5+x['f4'],weights=j%2,minlength=70)
    for k,n in enumerate(t):counts.append([i,900+200*(k//10),k//5%2,k%5,int(n)])
assert sum(r[-1] for r in counts if r[3])>0
def calc(name,low=0,omit=False,pools=False,cap=None,minimum=None):
    parts=[]
    for i,x in enumerate(selected):
        if omit and i==0:continue
        keep=x['f2']>=low*32
        if minimum is not None:keep &= activity(x,minimum)
        if cap is not None:keep &= (x['f2']%2==0)|((x['f4']>0)&(x['f4']<=cap))
        a=x[keep];j=a['f2'].astype(int)
        n=np.bincount(j,minlength=224)
        if n[low*32:].min()<25:
            rows.append([name,'unsupported_control_'+str(i),len(a),np.nan,np.nan,np.nan,np.nan])
            print(name,'unsupported',i,n[low*32:].min(),flush=True)
            return
        y=a['f3']*.5
        q=np.bincount(j,y,minlength=224)/np.maximum(1,n)
        idx=np.arange(224)
        r=np.arange(low,7)*2
        dr=idx//32*2-r.mean()
        cw=([1/3,1/9,1/9,1/9,1/6,1/6][i] if pools else 1/(6-omit))
        w=cw*dr/np.sum((r-r.mean())**2)*((idx//4)%8-3.5)/4/2.625*(2*(idx//2%2)-1)
        score=w[j]*(y-q[j])/n[j]
        parts.append((a['f0'].copy(),a['f1'].copy(),score,j%2==1,j//2%2==0,(w*q).reshape(-1,2,2).sum(0)))
    a,b,s,c,e=[np.concatenate(v) for v in list(zip(*parts))[:5]]
    q=sum(v[5] for v in parts)
    del parts
    h=s*np.where(c,1.,-1.)
    report(name,a,b,[('board',q[:,0].sum(),s*(~c)),('clock',q[:,1].sum(),s*c),
                     ('H',q[:,1].sum()-q[:,0].sum(),h),('early',q[0,1]-q[0,0],h*e),('late',q[1,1]-q[1,0],h*(~e))])
calc('primary')
calc('no_low',low=1)
calc('no_bullet',omit=True)
calc('both',low=1,omit=True)
calc('equal_pools',pools=True)
for cap in [4,3,2,1]:
    calc('reserve_'+str(cap),cap=cap)
for m in [0,5,10]:
    calc('history_'+str(m),minimum=m)
    calc('joint_'+str(m),minimum=m,cap=3)
for m in [None,0,5,10]:profile('profile_'+str(m),m)
for f,v,cols in [('contrasts',rows,'spec term n estimate se lower upper'),('profiles',profiles,'spec control band slope n'),('reserves',counts,'control band stage bin n')]:
    pd.DataFrame(v,columns=cols.split()).to_csv('audit-'+f+'.csv',index=False)

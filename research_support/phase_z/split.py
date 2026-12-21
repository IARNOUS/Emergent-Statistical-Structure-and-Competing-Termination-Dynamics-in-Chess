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

# Flatten (control, band, gap, stage, subgroup, outcome). Never export player keys.
import csv
def cat(k):return np.concatenate([x['f'+str(k)] for x in selected])
cell=cat(2).astype(int)
tc=np.repeat(np.arange(6,dtype=np.int32),[len(x) for x in selected])
out=cat(3)//2
base=cat(4)
adj=cat(7)
assert np.all(base[cell%2==1]>0) and np.all(adj[cell%2==1]>0)
assert (adj[(cell%2==1)&~np.isin(tc,[2,5])]==base[(cell%2==1)&~np.isin(tc,[2,5])]).all()
support=[]
names=['1+0','3+0','3+2','5+0','10+0','10+5']
f=open('split-grid.csv','w')
writer=csv.writer(f)
writer.writerow(['mode','control','band','gap_index','stage','subgroup','black','white'])
for mode in ['board','base50','budget50','base10','budget10']:
    board=mode=='board'
    loc=np.where(cell%2==int(not board))[0]
    j=cell[loc]//2
    hi=(adj[loc]==1) if board else ((base if mode.startswith('base') else adj)[loc]>(1 if mode.endswith('10') else 3))
    if mode=='base50':
        assert sum(hi&(j%2==0))==590929 and sum(hi&(j%2==1))==26573
    for bins in [8,4,2]:
        idx=((tc[loc]*7*bins+j//16*bins+j//2%8//(8//bins))*2+j%2)*4+hi*2+out[loc]
        z=np.bincount(idx,minlength=6*7*bins*8).reshape(6,7,bins,2,2,2)
        if bins==8:
            for c,r,g,t,h in np.ndindex(z.shape[:-1]):
                writer.writerow([mode,names[c],900+200*r,g,'late' if t else 'early',int(h),*z[c,r,g,t,h]])
        for pool in [False,True]:
            if pool and board:continue
            A=z.sum(0,keepdims=True) if pool else z
            mn=A.sum(-1).min(axis=(1,2,3))
            for c in range(len(A)):support.append([mode,bins,'pooled' if pool else names[c],*mn[c]])
            gaps=(2*np.arange(bins)+1-bins)/bins
            w=np.outer((2*np.arange(7)-6)/112,gaps/(gaps@gaps))
            def components(x):
                n=x.sum(-1)
                p=n/n.sum(-1,keepdims=True)
                q=x[...,1]/np.where(n==0,1,n)
                total=(p*q).sum(-1)
                def diff(t):return t[...,1]-t[...,0]
                d={'total':diff(total)}
                for h,label in enumerate(['low','high']):
                    d[label+'_weighted']=diff(p[...,h]*(q[...,h]-.5))
                    d[label+'_direct']=diff(q[...,h])
                    for t,stage in enumerate(['early','late']):
                        d[label+'_'+stage]=q[...,t,h]
                d['mix']=diff(p[...,1])*(q[...,1]-q[...,0]).mean(-1)
                d['within']=((q[...,1,:]-q[...,0,:])*p.mean(-2)).sum(-1)
                return {k:v*w for k,v in d.items()}
            d=components(A)
            assert np.allclose(d['total'],d['low_weighted']+d['high_weighted'])
            assert np.allclose(d['total'],d['mix']+d['within'])
            deriv={k:np.empty(A.shape) for k in d}
            for t,h,y in np.ndindex((2,2,2)):
                tmp=A.astype(complex)
                tmp[...,t,h,y]+=1e-18j
                for k,v in components(tmp).items():deriv[k][...,t,h,y]=v.imag/1e-18
            for term,v in d.items():
                if term in ('mix','within'):ok=(mn>=25).all(1)
                elif term.endswith('_direct'):ok=mn[:,int(term.startswith('high'))]>=25
                elif term.endswith(('early','late')):
                    ok=A.sum(-1)[...,int(term.endswith('late')),int(term.startswith('high'))].min((1,2))>=25
                else:ok=np.ones(len(A),bool)
                if not ok.any():continue
                if pool and not term.endswith('_direct'):continue
                if not pool and bins!=8 and not term.endswith('_direct') and term not in ['mix','within']:continue
                if not pool and bins==8 and term in ('total','low_weighted','high_weighted','mix','within','low_direct','high_direct'):
                    for c in np.where(ok)[0]:results.append([mode,bins,str(c),int(A[c].sum()),term,v[c].sum(),None,None,None])
                s=np.zeros(len(a))
                grad=deriv[term]*ok[:,None,None,None,None,None]/ok.sum()
                assert abs((grad*A).sum())<1e-9
                s[loc]=grad.ravel()[idx%A.size]
                ctrl='pooled' if pool else 'mean'+''.join(map(str,np.where(ok)[0]))
                emit(mode,bins,ctrl,int(A[ok].sum()),term,v[ok].sum()/ok.sum(),s)
                if board and bins==8 and term=='total':assert abs(results[-1][5]+.0033081766524164454)<1e-10
                if mode=='base50' and bins==8 and term=='total' and not pool:assert abs(results[-1][5]-.002652770299139087)<1e-10
                del s
        print(mode,bins,flush=True)
f.close()
pd.DataFrame(results,columns='spec bins controls parent_n term estimate se lower upper'.split()).to_csv('split-results.csv',index=False)
pd.DataFrame(support,columns='spec bins controls low_min high_min'.split()).to_csv('split-support.csv',index=False)

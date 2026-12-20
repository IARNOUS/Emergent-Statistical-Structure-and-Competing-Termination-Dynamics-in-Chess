"""Exploratory September 2025 dyadic sensitivity, ephemeral binary inputs only."""
import sys, numpy as np, pandas as pd
from pathlib import Path
root=Path(sys.argv[1])
out=[]
def calc(label,rset,lo,pair):
    # Each game belongs to at most one stage in a specification.
    nmax=0
    parts=[]
    for i in range(6):
        a=np.memmap(root/f'control-{i}.bin',mode='r',dtype='u4,u4,u2,u1,u1')
        t=(a['f4'].astype(int)+pair)//2
        r=a['f2']//16
        ix=((t>=lo)&(t<lo+10)|(t>=lo+30)&(t<lo+40))&np.isin(r,rset)
        u=a[ix]
        cell=u['f2'].astype(int)*2+(t[ix]>=lo+30)
        n=np.bincount(cell,minlength=224)
        assert n.reshape(7,32)[rset].min()>=25
        q=np.bincount(cell,weights=u['f3'],minlength=224)/np.maximum(n,1)
        idx=np.arange(224)
        dr=2*(idx//32-np.mean(rset))
        g=((idx//4)%8-3.5)/4
        w=dr/np.sum((2*(rset-rset.mean()))**2)*g/2.625*(2*(idx%2)-1)*(2*((idx//2)%2)-1)
        score=w[cell]*(u['f3']-q[cell])/n[cell]
        parts.append((u['f0'],u['f1'],score,w@q))
        nmax=max(nmax,int(max(u['f0'].max(),u['f1'].max()))+1)
    def variance(a,b,s):
        player=np.bincount(a,weights=s,minlength=nmax)+np.bincount(b,weights=s,minlength=nmax)
        key=(np.minimum(a,b).astype('uint64')<<32)+np.maximum(a,b)
        order=np.argsort(key,kind='stable')
        k=key[order]
        dyad=np.add.reduceat(s[order],np.r_[0,np.where(k[1:]!=k[:-1])[0]+1])
        return player,dyad@dyad
    def report(tag,h,v):
        assert v>0
        se=np.sqrt(v)
        out.append([label,tag,h,se,h-1.959964*se,h+1.959964*se])
    a,b,s,h=[np.concatenate(v) if i<3 else np.array(v) for i,v in enumerate(zip(*parts))]
    p,d=variance(a,b,s)
    report('all',h.mean(),(p@p-d)/36)
    if label=='primary':
        assert len(s)==15620421 and abs(out[-1][2]-.00596094695156)<1e-10 and abs(out[-1][3]-.00088540605)<1e-9
        for i,(aa,bb,ss,hh) in enumerate(parts):
            pc,dc=variance(aa,bb,ss)
            report(str(i),hh,pc@pc-dc)
            # Dyads can cross controls, so regroup the remaining records.
            ac,bc,sc=[np.concatenate([v[k] for l,v in enumerate(parts) if l!=i]) for k in range(3)]
            pp,dd=variance(ac,bc,sc)
            report('omit'+str(i),(h.sum()-hh)/5,(pp@pp-dd)/25)
    print(out[-1],flush=True)
for pair in [1,0]:
    for lo,label in [(11,'primary'),(6,'earlier'),(16,'later')]:
        calc(label+('' if pair else '_floor'),np.arange(7),lo,pair)
for name,rr in [('no_low',np.arange(1,7)),('no_high',np.arange(6)),('interior',np.arange(1,6))]:
    calc(name,rr,11,1)
pd.DataFrame(out,columns=['spec','controls','H','SE','lower','upper']).to_csv('robust.csv',index=False)

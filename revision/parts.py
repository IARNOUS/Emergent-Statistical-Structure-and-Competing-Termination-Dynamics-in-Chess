"""Third review. Only archived aggregates, no new game selection or fitting."""
import csv
from collections import defaultdict
from math import isclose
def read(p):
    with open(p) as f: return list(csv.DictReader(f))
rows=read('split-grid.csv')
cells={(r['mode'],r['control'],int(r['band']),int(r['gap_index']),r['stage'],int(r['subgroup'])):(int(r['black']),int(r['white'])) for r in rows}
assert len(cells)==len(rows)==6720
C=['1+0','3+0','3+2','5+0','10+0','10+5']
def check(x,y):assert abs(x-y)<1e-11,(x,y)
def q(a):return a[1]/sum(a)
def components(c,board):
    v=defaultdict(float)
    for r in range(900,2101,200):
        for g in range(8):
            w=(r-1500)/11200*(2*g-7)/21
            a=[]
            for stage,d in [('early',-1),('late',1)]:
                def get(m,h):return cells[m,c,r,g,stage,h]
                if board:
                    b,m=get('board',0),get('board',1)
                    assert min(sum(b),sum(m))>=25
                    n=sum(b)+sum(m)
                    a.append((sum(m)/n,q(m),q(b)))
                    v['total']+=w*d*(m[1]+b[1])/n
                else:
                    low,high=get('base10',0),get('base50',1)
                    mid=tuple(x-y for x,y in zip(get('base50',0),low))
                    assert min(mid)>=0 and sum(low)>=25
                    assert tuple(x+y for x,y in zip(mid,high))==get('base10',1)
                    n=sum(low)+sum(mid)+sum(high)
                    v['total']+=w*d*(low[1]+mid[1]+high[1])/n
                    v['retained']+=w*d*q(low)
                    for label,z in zip(['low','mid','high'],[low,mid,high]):
                        v[label]+=w*d*(z[1]-.5*sum(z))/n
                        v[label+'_loss']+=w*d*(z[1]-q(low)*sum(z))/n
            if board:
                (p,m,b),(t,u,f)=a
                v['mix']+=w*(t-p)*(m+u-b-f)/2
                v['mate']+=w*(t+p)/2*(u-m)
                v['other']+=w*(1-(t+p)/2)*(f-b)
    if board:check(v['total'],v['mix']+v['mate']+v['other'])
    else:
        check(v['total'],v['low']+v['mid']+v['high'])
        check(v['total']-v['retained'],v['mid_loss']+v['high_loss'])
    return v
arch=read('split-results.csv')
def old(spec,ctrl,term):
    a=[float(x['estimate']) for x in arch if x['spec']==spec and x['controls']==ctrl and x['term']==term and x['bins']=='8']
    assert len(a)==1
    return a[0]
for board,controls in [(True,C[1:]),(False,[C[0],C[2]])]:
    data={c:components(c,board) for c in controls}
    for c,v in data.items():
        i=str(C.index(c))
        check(v['total'],old('board' if board else 'base50',i,'total'))
        if board:
            check(v['mix'],old('board',i,'mix'))
            check(v['mate']+v['other'],old('board',i,'within'))
        else:
            check(v['mid'],old('base50',i,'low_weighted')-old('base10',i,'low_weighted'))
            check(v['retained'],old('base10',i,'low_direct'))
    avg={k:sum(v[k] for v in data.values())/len(data) for k in next(iter(data.values()))}
    data['mean']=avg
    if not board:check(avg['total']-avg['retained'],.0035394521456351222)
    else:print('BOARD SHARES',avg['mate']/avg['total'],avg['mate']/(avg['mate']+avg['other']))
    with open(('board' if board else 'clock')+'-parts.csv','w') as f:
        out=csv.writer(f)
        out.writerow(['control']+list(avg))
        for c,row in data.items():
            out.writerow([c]+list(row.values()))
            print('PARTS',c,{k:round(100*v,6) for k,v in row.items()})

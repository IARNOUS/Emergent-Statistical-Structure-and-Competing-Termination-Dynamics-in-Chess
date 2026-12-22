"""Final requested standardization. Reuse the five supported controls and eight gaps."""
from parts import cells, C, q, check, components, csv
from statistics import mean
bands=range(900,2101,200)
gaps=range(8)
def calc(c):
    def at(r,g,t):
        b,m=[cells['board',c,r,g,t,h] for h in (0,1)]
        assert min(sum(b),sum(m))>=25
        return sum(m)/(sum(b)+sum(m)),q(m),q(b)
    def pair(r,g):
        p,m,b=at(r,g,'early')
        t,u,f=at(r,g,'late')
        return (t+p)/2,u-m,f-b
    ref={g:mean(pair(r,g)[0] for r in bands) for g in gaps}
    d=components(c,True)
    mate=other=composition=0.
    for g in gaps:
        for r in bands:
            p,dm,do=pair(r,g)
            w=(r-1500)/11200*(2*g-7)/21
            mate+=w*ref[g]*dm
            other+=w*(1-ref[g])*do
            composition+=w*(p-ref[g])*(dm-do)
    check(mate+other+composition,d['mate']+d['other'])
    check(mate+other+composition+d['mix'],d['total'])
    return dict(board=d['total'],stage_mix=d['mix'],rating_mix=composition,mate=mate,other=other,fixed=mate+other)
results={c:calc(c) for c in C[1:]}
a={k:mean(row[k] for row in results.values()) for k in results[C[1]]}
results['mean']=a
check(a['board'],-.0032076200942324548)
with open('fixed-shares.csv','w') as f:
    out=csv.DictWriter(f,fieldnames=['control']+list(a))
    out.writeheader()
    for c,row in results.items():
        out.writerow(dict(control=c,**row))
        print('FIXED ',c,{k:round(v*100,7) for k,v in row.items()})
print('CHECK shares',{k:round(v/a['board']*100,4) for k,v in a.items()})

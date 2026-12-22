"""Conditional independent-game interval for the existing five-control estimate only."""
from fixed_shares import cells, C, a, check, q, bands, gaps, csv
from math import fsum, sqrt
from statistics import NormalDist
points, variances, score_variances = [], [], []
stages = ('early','late')
x = [r/100-15 for r in bands]
z = [(2*g-7)/8 for g in gaps]
for c in C[1:]:
    for g in gaps:
        def counts(r,t,h):
            return cells['board',c,r,g,t,h]
        # Equal weight for each of the 14 band-stage cells in this control and gap.
        p = fsum(sum(counts(r,t,1))/(sum(counts(r,t,0))+sum(counts(r,t,1)))
                 for r in bands for t in stages)/(len(bands)*len(stages))
        for r,u in zip(bands,x):
            w = (u/sum(i*i for i in x))*(z[g]/sum(i*i for i in z))/len(C[1:])
            for t,sign in zip(stages,(-1,1)):
                for h,share in enumerate((1-p,p)):
                    b,y = counts(r,t,h)
                    n = b+y
                    assert n>=25
                    prob = y/n
                    coef = sign*w*share
                    points.append(coef*prob)
                    variances.append(coef**2*prob*(1-prob)/n)
                    score_variances.append((coef/n)**2*(b*prob**2+y*(1-prob)**2))
assert len(points)==1120
check(fsum(points),a['fixed'])
assert abs(fsum(variances)-fsum(score_variances))<1e-19
point=100*fsum(points)
se=100*sqrt(fsum(variances))
half=NormalDist().inv_cdf(.975)*se
row=[point,se,point-half,point+half]
print('CONDITIONAL INTERVAL',row)
with open('fixed-interval.csv','w') as f:
    w=csv.writer(f)
    w.writerow(['estimate_pp','independent_se_pp','lower95_pp','upper95_pp'])
    w.writerow(row)

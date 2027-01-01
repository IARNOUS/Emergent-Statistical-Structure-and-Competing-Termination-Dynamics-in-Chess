"""Independently audit the original decisions, then check supplemental outcomes.
Usage: python audit.py <published repository> <extracted build> <new output>
Historical rehearsals only: add --rehearsal YYYY-MM using an existing score folder.
"""
import argparse, csv, hashlib, json, math, shutil, subprocess, sys
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser(description=__doc__)
for key in ['repo','build','output']:p.add_argument(key,type=Path)
p.add_argument('--rehearsal',choices=['2025-09','2026-01','2026-09','2026-10'])
args=p.parse_args()
R,A,O=[x.resolve() for x in [args.repo,args.build,args.output]]
M=args.rehearsal or '2026-12'
F=A/('score-'+M)
assert __debug__
def read(path):
    with path.open() as f:return list(csv.DictReader(f))
def check(a,b):assert math.isfinite(float(a)) and abs(float(a)-float(b))<1e-9,(a,b)
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
D=json.loads((F/'score.json').read_text())
assert D['month']==M and D['input_sha256']==digest(F/(M+'.npz'))
if args.rehearsal:
    assert D['input_sha256']==digest(R/'data'/(M+'.npz'))
else:
    expected=(A/'expected.sha256').read_text().strip()
    assert len(expected)==64 and (A/'december-archive.sha256').read_text().strip()==expected
    assert int(read(A/'counts.csv')[0]['count'])>0
    decisions=json.loads((A/'decisions.json').read_text())
    assert decisions['original']==D
assert digest(R/'data/2026-11.npz')=='60239d915f38c62bb71f0aaad8022299cc3310064842f3a954beb063165c658d'
sys.path.insert(0,str(R/'analysis'))
import timing as t
C=t.CONTROLS
assert tuple(r['control'] for r in D['controls'])==C
train={(r['control'],int(r['band'])):r for r in read(R/'results/bands.csv') if r['month']=='2026-11'}
def index(name,keys):
    rows=read(F/(name+'.csv'))
    out={(r['control'],)+tuple(int(r[k]) for k in keys):r for r in rows if 800<=int(r['band'])<2200}
    assert len(out)==sum(800<=int(r['band'])<2200 for r in rows)
    return out
groups=index('bands',['band'])
cells=index('bins',['band','bin'])
assert len(groups)==42
nov=np.load(R/'data/2026-11.npz')
test=np.load(F/(M+'.npz'))
slopes=[]; deltas=[]; smaller=0; lower=0; nbin=0
for i,c in enumerate(C):
    row=D['controls'][i]
    new=test['b'+str(i)]; old=nov['b'+str(i)]
    total=count=skew=coef=0
    joint=flat=0.
    ups=[]
    for b in t.BANDS:
        g=groups[c,b]; h=train[c,b]
        coef+=int(float(g['length'])<float(g['win']))
        a=old[old[:,0]==b]
        pooled=math.sqrt(np.average(a[:,3]**2,weights=a[:,4])-np.average(a[:,3],weights=a[:,4])**2)
        bb=new[new[:,0]==b]
        gaps=np.unique(bb[:,1])
        assert len(gaps)>=8 and set(gaps)&{-50,-25,0,25} and len(gaps)==int(g['bins'])
        diffs={1:[],-1:[]}
        for gap in gaps:
            r=cells[c,b,gap]
            x=bb[bb[:,1]==gap]
            color,ply,n,gs=x[:,2:].T
            k=int(n.sum()); assert k>=2400 and k==int(r['n'])
            mu=n@ply/k; sd=math.sqrt(n@((ply-mu)**2)/k)
            m3=n@((ply-mu)**3)/k/sd**3
            check(sd,r['sd']); check(m3,r['skew'])
            skew+=int(m3<float(r['skew_pred']))
            dx=gs.sum()/k; check(dx,r['gap'])
            z=abs(float(h['win'])*(dx+float(h['edge']))/1000)
            f=2/3-8*z*z/15+34*z**4/105 if z<.01 else (math.tanh(z)-z/math.cosh(z)**2)/z**3
            joint+=k*abs(float(h['tau_joint'])*math.sqrt(f)-sd)
            flat+=k*abs(pooled-sd)
            total+=k;count+=1
            adj=dx+float(g['edge'])
            if abs(adj)<=50:continue
            means=[]; variance=0.
            for win in [0,1]:
                xx=(ply[color==win]+1)//2; nn=n[color==win]; N=int(nn.sum())
                mean=nn@xx/N
                means.append(mean); variance+=nn@((xx-mean)**2)/(N*(N-1))
            sign=1 if adj>0 else -1
            diffs[sign].append((sign*(means[0]-means[1]),1/variance))
        u=0.
        for data in diffs.values():
            v,w=zip(*data); u+=np.average(v,weights=w)/2
        check(u,g['upset']); ups.append(u)
    slope=sum(v*j for v,j in zip(ups,range(-6,7,2)))/112
    check(slope,row['upset_slope']);slopes.append(slope)
    assert (total,count,skew,coef)==tuple(row[k] for k in ['games','bins','lower_skew','lower_coefficient'])
    check(joint/total,row['joint_mae']); check(flat/total,row['pooled_mae'])
    delta=(joint-flat)/total
    check(delta,row['difference']);deltas.append(delta)
    smaller+=coef;lower+=skew;nbin+=count
assert nbin==len(cells)
assert [min(deltas)>0,lower==nbin,smaller>=22,min(slopes)>0]==[D[k] for k in ('primary','shape','coefficients','upset')]
mean=math.fsum(slopes)/6
if not args.rehearsal:
    check(mean,decisions['mean_upset_slope'])
    assert decisions['threshold']==.05 and decisions['magnitude_passed']==(mean>=.05)
print(M,'historical rehearsal' if args.rehearsal else 'final audit',len(groups),'groups',nbin,'bins',lower,'lower skew',smaller,'lower coefficient','mean slope',mean)
O.mkdir(parents=True,exist_ok=False)
# Apply the November parameters as published. No training or selection on the target.
fits={(r['control'],int(r['band']),r['model']):r for r in read(R/'results/timing_fits.csv')}
assert len(fits)==210
out=[]
for i,c in enumerate(C):
    data=test['b'+str(i)]
    for b in t.BANDS:
        fit=[fits[c,b,m] for m in t.MODELS]
        n,y,x=t.extract(data,b)
        def get(k):return np.array([float(r[k]) for r in fit])
        pars=t.basis(np.arange(1,81),30.,get('s'),get('q'))
        starts=range(1,81,10)
        alphas=np.array([get('alpha_'+str(j)) for j in starts]).T
        betas=np.array([[float(r['beta_'+str(j)] or r['beta_1']) for j in starts] for r in fit])
        eta=alphas.repeat(10,axis=1)[:,:,None]+t.odds(betas.repeat(10,axis=1)[:,:,None],x,pars)[0]
        loss=(n*np.logaddexp(0,eta)-y*eta).sum(axis=(1,2))
        assert np.isfinite(loss).all()
        out.append(dict(month=M,control=c,band=b,games=int(n.sum()),**dict(zip(t.MODELS,loss))))
if args.rehearsal:
    ref={(r['control'],int(r['band'])):r for r in read(R/'results/timing_test.csv') if r['month']==M}
    for r in out:
        for k in ['games',*t.MODELS]:check(r[k],ref[r['control'],r['band']][k])
with (O/'model_transfer.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
for c in (*C,'overall'):
    subset=[r for r in out if c in ('overall',r['control'])]
    N=sum(r['games'] for r in subset)
    print(c,N,{m:sum(r[m] for r in subset)/N for m in t.MODELS},flush=True)
for d in ('analysis','data/endings','data/landmarks'):(O/d).mkdir(parents=True)
for k in ('bands.csv','bins.csv'):shutil.copy(F/k,O/k)
shutil.copy(F/(M+'.npz'),O/'data')
source=R/'data' if args.rehearsal else A
shutil.copy(source/'endings'/(M+'.npz'),O/'data/endings')
shutil.copy(source/('landmarks' if args.rehearsal else 'risk')/(M+'.csv'),O/'data/landmarks')
for script in ['endings.py','mate_clock.py','landmarks.py']:
    shutil.copy(R/'analysis'/script,O/'analysis')
    subprocess.run([sys.executable,'analysis/'+script],cwd=O,check=True)
for name in ['ending_slopes','mate_clock','landmark_gradients']:
    rows=read(O/(name+'.csv'))
    if args.rehearsal:
        hist=[r for r in read(R/'results'/(name+'.csv')) if r['month']==M]
        assert len(hist)==len(rows)
        for a,b in zip(rows,hist):
            for key in b:
                if a[key]!=b[key]:check(a[key],b[key])
    else:
        for r in rows:
            if r.get('ending','board') in ('board','mate') and r.get('horizon','50')=='50':print(r)
print(M,'audit and diagnostics complete')

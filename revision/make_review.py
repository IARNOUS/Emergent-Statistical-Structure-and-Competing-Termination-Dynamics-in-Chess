"""Create the review supplement tables from archived aggregate estimates."""
from pathlib import Path
import numpy as np,pandas as pd
def table(cols,caption,header,body,fontsize='small'):
    return '\n'.join([r'\begin{table}[H]\centering'+'\\'+fontsize,r'\caption{'+caption+'}',r'\setlength{\tabcolsep}{4pt}\begin{tabular}{'+cols+r'}\toprule',header+r'\\\midrule',*[' & '.join(r)+r'\\' for r in body],r'\bottomrule\end{tabular}\end{table}'])
def f(x):
    return '$%.3f$'%(100*x)
def ci(a,b):
    return '$[%.3f,%.3f]$'%(100*a,100*b)
r=pd.read_csv('review-estimates.csv',dtype={'controls':str})
s=pd.read_csv('review-support.csv')
assert len(s)==27
names=dict(full='Full',cap50='Up to 50\\%',cap25='Up to 25\\%',cap10='Up to 10\\%',late_dates='Second half',prior5='Prior 5+',prior10='Prior 10+',joint5='Joint 5+',joint10='Joint 10+')
out=[]
for n in (8,4,2):
    rows=[]
    for key,label in names.items():
        q=r[(r.spec==key)&(r.bins==n)].set_index('term')
        a=s[(s.spec==key)&(s.bins==n)].iloc[0].values[2:]
        mask=''.join(str(i) for i,v in enumerate(a) if v>=25)
        if q.empty:
            assert mask==''
            rows.append([label,'None','--','--','--','--'])
            continue
        assert q.loc['H','controls']==mask
        h=q.loc['H']
        ch=q.loc['change'] if 'change' in q.index else None
        rows.append([label,mask,f(h.estimate),ci(h.lower,h.upper),f(ch.estimate) if ch is not None else '--',ci(ch.lower,ch.upper) if ch is not None else '--'])
    out.append(table('llrrrr',str(n)+' signed-gap bins. Each interval is marginal. A paired change uses the same controls, dates and bins in both samples.','Sample & Controls & $H$ & 95\\% interval & Change & 95\\% interval',rows,'footnotesize'))
Path('gaps.tex').write_text('\n'.join(out))
folds=[]
for stage in [10,40]:
    d=pd.read_csv(f'stage{stage}.csv')
    assert d.shape[0]==201*4*2
    folds.append(d.groupby(['rep','model'])[['reconstruction','state_only']].mean())
df=folds[0]+folds[1]
p=pd.read_csv('dyadic.csv')
rows=[]
for k,model,col,label in [('full','full','reconstruction','Original'),('band','band','reconstruction','Flexible'),('band_mix','band','state_only','Flexible, states only'),('band_minus_full','band','reconstruction','Flexible minus original')]:
    q=p[(p.stage==2)&(p.model==k)].iloc[0]
    a=df.xs(model,level='model')[col]
    if k=='band_minus_full':a=a-df.xs('full',level='model')[col]
    assert abs(q.estimate-a.iloc[0])<0.00005
    b=a.iloc[1:]
    rows.append([label,f(q.estimate),f(q.se),ci(q.lower,q.upper),ci(*np.quantile(b,[.025,.975]))])
    print('landmark',k,q.estimate,q.se,q.lower,q.upper,'sampling',b.std(),np.quantile(b,[.025,.975]))
archive=pd.read_csv('archive-gradients.csv')
q=archive[(archive.control=='pooled_equal_control')&(archive.month!='holdout')]
bound=q.dyadic_se.sum()/4
obs=(q[q.cause=='clock_win'].gradient.sum()-q[q.cause=='board_decisive'].gradient.sum())/4
for model in ['full','band','band_mix']:
    z=p[(p.stage==2)&(p.model==model)].iloc[0]
    print('reconstruction residual',model,obs-z.estimate,ci(obs-z.estimate-1.959964*(z.se+bound),obs-z.estimate+1.959964*(z.se+bound)))
Path('refits.tex').write_text(table('lrrrr','Mean reconstructed separation across the four development folds, in percentage points. Player-based intervals include shared players across both landmarks. The last column describes the central 95\\% of resampled fits.','Specification & Estimate & Dyadic SE & Dyadic 95\\% & Resampled range',rows,'footnotesize'))
p=pd.read_csv('conditional-precision.csv')
rows=[]
for model,label in [('bands','Shared'),('control_bands','Control-specific')]:
    for term in ['early','late','H']:
        q=p[(p.model==model)&(p.term==term)].iloc[0]
        rows.append([label,term.capitalize(),f(q.prediction),f(q.train_se),f(q.residual),ci(q.lower,q.upper)])
Path('residuals.tex').write_text(table('llrrrr','Conditional fit on four development months and evaluation on September 2025. Residuals are observed minus fitted. Intervals allow worst-case correlation between the training and test estimates.','Band slopes & Term & Fit & Fit SE & Residual & 95\\% interval',rows,'footnotesize'))

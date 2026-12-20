"""Rebuild vector figures for the review draft. No target parameters are refitted."""
import csv,json,sys
from pathlib import Path
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter
p=Path(sys.argv[1])
d=json.load(open(sys.argv[2]))
s=json.load(open(sys.argv[3]))
months=['jan','sep','oct','nov']
controls=['60+0','180+0','180+2','300+0','600+0','600+5']
clabel=['1+0','3+0','3+2','5+0','10+0','10+5']
labels=['Jan 26','Sep 26','Oct 26','Nov 26','Sep 25']
kinds=['board_decisive','clock_win']
ink,blue,red,grey,green,grid='#19344b','#17679f','#bc4e18','#647485','#007566','#dbe3e8'
mpl.rcParams.update({'font.size':9,'axes.titlesize':10,'axes.titleweight':'bold','axes.titlelocation':'left',
 'axes.labelcolor':ink,'text.color':ink,'xtick.color':ink,'ytick.color':ink,'axes.edgecolor':grid,
 'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'xtick.major.size':0,
 'ytick.major.size':0,'axes.axisbelow':True,'legend.frameon':False,'pdf.fonttype':42,
 'axes.labelsize':9,'xtick.labelsize':8,'ytick.labelsize':8,'lines.linewidth':1.7})
def get(f):
 with open(p/f,newline='') as inp:return list(csv.DictReader(inp))
def save(f,fig):
 fig.savefig('figures/'+f+'.pdf',bbox_inches='tight',pad_inches=.035)
 fig.savefig('figures/'+f+'.png',bbox_inches='tight',pad_inches=.035,dpi=150)
 plt.close(fig)
def style(ax,title,axis='y'):
 ax.grid(axis=axis,color=grid,lw=.55);ax.set_title(title,pad=8)
def line(c,m,l,ls='-'):
 return Line2D([0],[0],color=c,marker=m,ms=4,label=l,ls=ls)
def legend(fig,L,y):
 fig.legend(handles=L,ncol=len(L),loc='center',bbox_to_anchor=(.51,y),fontsize=8.5,handlelength=2.2,columnspacing=1.7)
# Exact constant-drift first-exit density with a=sigma=1. Compute through t=20 to check areas.
t=np.linspace(.004,20,20000);mu=.5*np.log(3)
f0=np.zeros_like(t)
for n in range(90):
 k=(n+.5)*np.pi
 f0+=(-1)**n*k/2*np.exp(-k*k*t/2)
plus,minus=[f0*np.exp(sign*mu-mu**2*t/2) for sign in [1,-1]]
for f,prob in [(plus,.75),(minus,.25)]:
 assert abs(np.trapezoid(f,t)-prob)<1e-5
assert np.allclose(plus/.75,minus/.25)
fig,aa=plt.subplots(1,2,figsize=(6.65,2.13));fig.subplots_adjust(wspace=.26)
for i,ax in enumerate(aa):
 style(ax,['A   Unequal chances of winning','B   Same timing among winners'][i])
 ax.set(xlim=(0,3),ylim=(0,1.18),xlabel='Model time',xticks=[0,1,2,3],yticks=[0,.5,1])
 ax.plot(t,plus/(.75 if i else 1),color=blue,lw=2.6 if i else 1.8)
 ax.plot(t,minus/(.25 if i else 1),color=red,lw=1.55,ls=(0,(3,2)))
aa[0].set_ylabel('Exit density');aa[1].set_ylabel('Conditional density')
aa[0].text(1.13,.81,'White wins  75%',color=blue,weight='bold',fontsize=8.3)
aa[0].text(1.13,.33,'Black wins  25%',color=red,weight='bold',fontsize=8.3)
aa[1].annotate('Both curves\ncoincide',xy=(.75,np.interp(.75,t,plus/.75)),xytext=(1.44,.74),arrowprops=dict(arrowstyle='->',color=grey),fontsize=9)
save('benchmark',fig)
# Predictions versus tolerances
bd=get('figures/board_archive_comparison.csv')
assert [a['month'] for a in bd]==months+['holdout']
fig,aa=plt.subplots(1,2,figsize=(6.75,2.42),gridspec_kw={'width_ratios':[1.4,1]});fig.subplots_adjust(wspace=.32)
for i,ax in enumerate(aa):
 style(ax,['A   Prediction error','B   Cost of sharing a slope'][i],'x')
 ax.set(yticks=range(5),yticklabels=labels,ylim=(4.5,-.6))
 ax.axhspan(3.5,4.5,color='#edf3f6',zorder=-2)
 ax.axvline([.04,.01][i],ls='--',color=grey,lw=1)
 ax.set_xlabel(['Mean total variation','Shared − local error'][i])
for j,(key,col,mark) in enumerate([('anchor_only',grey,'x'),('scalar_linear',blue,'o'),('local_scalar_linear',red,'s'),('nov_lookup',green,'^')]):
 aa[0].scatter([float(v[key]) for v in bd],np.arange(5)+(.095*(j-1.5)),c=col,s=18,marker=mark)
aa[0].set(xlim=(-.006,.155),xticks=[0,.04,.08,.12])
aa[1].scatter([float(v['sharing_cost']) for v in bd],np.arange(5),s=22,c=blue)
aa[1].set(xlim=(0,.011),xticks=[0,.005,.010])
legend(fig,[line(c,m,l,'') for c,m,l in [(grey,'x','Anchor only'),(blue,'o','Shared slope'),(red,'s','Local slope'),(green,'^','Lookup')]],1.04)
save('board_transfer',fig)
# September 2025 holdout
rows=get('results/sensitivity/response_sensitivity_groups.csv')
X=np.arange(900,2200,200)
def read(tc,k):
 a=sorted([v for v in rows if v['spec']=='primary' and v['pairing']=='ceil' and v['cause']==k and v['control']==tc],key=lambda v:int(v['band']))
 assert len(a)==7 and all(int(v['band'])+100==x for v,x in zip(a,X))
 return np.array([[float(v[c]) for v in a] for c in ('early','late','delta')])*100
Y=np.array([[read(tc,k) for tc in controls] for k in kinds])
assert np.allclose(Y[:,:,1]-Y[:,:,0],Y[:,:,2])
D=Y.mean(axis=1)
fig,aa=plt.subplots(1,2,figsize=(6.75,2.48),sharey=True);fig.subplots_adjust(wspace=.13)
for i,ax in enumerate(aa):
 col=[blue,red][i];y=D[i,2];u=(X-1500)/100;b=y@u/(u@u)
 assert abs(b/100-[-.0033081766524164454,.002652770299139087][i])<1e-10
 style(ax,['A   Board endings','B   Clock endings'][i])
 ax.axhline(0,color=grey,lw=.9)
 ax.vlines(X,0,y,color=col,lw=1,alpha=.45)
 ax.scatter(X,y,c=col,s=26,zorder=3,marker=['o','s'][i])
 ax.plot(X,y.mean()+b*u,c=col,lw=1.7,ls='--')
 ax.set(xlim=(810,2190),ylim=(-3.25,4.05),xticks=X[::2],yticks=[-3,-2,-1,0,1,2,3],xlabel='Mean rating midpoint')
 ax.text(.04,.91,'Slope  '+format(b,'+.3f')+' pp per 100',transform=ax.transAxes,color=col,weight='bold',fontsize=8.5)
aa[0].set_ylabel('Late − early response (pp)')
save('gradient_readout',fig)
fig,aa=plt.subplots(2,3,figsize=(6.7,3.8),sharex=True,sharey=True);fig.subplots_adjust(wspace=.16,hspace=.43)
for j,ax in enumerate(aa.flat):
 style(ax,clabel[j]);ax.axhline(0,color=grey,lw=.8)
 for k,col,m in [(0,blue,'o'),(1,red,'s')]:ax.plot(X,Y[k,j,2],color=col,marker=m,ms=3.2,lw=1.3)
 ax.set(xticks=[900,1500,2100],yticks=[-10,-5,0,5],ylim=(-11.9,8.5),xlim=(810,2190))
legend(fig,[line(blue,'o','Board'),line(red,'s','Clock')],1.03)
fig.text(.51,-.025,'Mean rating midpoint',ha='center');fig.text(.016,.5,'Late − early response (pp)',rotation=90,va='center')
save('holdout_rating_response',fig)
# Interval display. Identical scales in both panels.
grad=get('figures/gradient_archive_comparison.csv')
fig,aa=plt.subplots(1,2,figsize=(6.7,2.8));fig.subplots_adjust(wspace=.32)
for j,ax in enumerate(aa):
 style(ax,['A   Monthly estimates','B   Holdout by control'][j],'x')
 ids=controls if j else months+['holdout']
 ax.axvline(0,c=grey,lw=1)
 if j==0:
  ax.axhspan(3.5,4.5,color='#edf3f6',zorder=-1)
  for xx in [-1,1]:ax.axvline(xx,ls=':',c=grey,lw=.8)
 for y,key in enumerate(ids):
  for i,(k,col,m) in enumerate(zip(kinds,[blue,red],['o','s'])):
   a,=[r for r in grad if r['control']==(key if j else 'pooled_equal_control') and r['month']==('holdout' if j else key) and r['cause']==k]
   v,lo,hi=np.array([float(a[b]) for b in ['gradient','lower_97_5','upper_97_5']])*1000
   assert -13<lo<=v<=hi<14
   ax.errorbar(v,y+(i-.5)*.34,xerr=[[v-lo],[hi-v]],color=col,marker=m,ms=4,capsize=2,lw=1.1)
 ax.set(yticks=range(len(ids)),yticklabels=clabel if j else labels,ylim=(len(ids)-.45,-.6),xlim=(-13,14),xticks=[-10,-5,0,5,10],xlabel='Gradient × 1,000')
legend(fig,[line(blue,'o','Board'),line(red,'s','Clock')],1.01)
save('intervals',fig)
# Full development histograms. Check against reported values before drawing.
A=np.mean([d[m]['observed']['profiles'] for m in months],axis=0)*100
pre=np.mean([s[m]['pre'] for m in months],axis=(0,1))*100
assert np.allclose(pre,[9.55,7.89,7.29,6.98,7.97,9.21,10.65],atol=.005)
assert np.allclose(A[0],[[9.28,9.50],[11.81,7.37]],atol=.005)
fig,aa=plt.subplots(1,2,figsize=(6.75,2.57),sharey=True);fig.subplots_adjust(wspace=.13)
for k,ax in enumerate(aa):
 style(ax,['A   Board endings','B   Clock endings'][k])
 ax.plot(X,pre,'--',color=grey,lw=1.45)
 for i,col,m in [(0,green,'o'),(1,'#814782','D')]:
  ax.plot(X,A[:,i,k],color=col,marker=m,ms=4.3,mec='white',mew=.45)
 ax.set(xlim=(820,2180),ylim=(3,13.6),xticks=X[::2],yticks=[4,6,8,10,12],xlabel='Mean rating midpoint')
aa[0].set_ylabel('Rating-gap response (pp)')
legend(fig,[line(grey,'','Pregame score','--'),line(green,'o','Early wins'),line('#814782','D','Late wins')],1.08)
save('profiles',fig)
# Two forecasts and their observation windows
fig,ax=plt.subplots(figsize=(6.65,1.6));ax.set(xlim=(-1,52),ylim=(-.36,2.3));ax.axis('off')
for j,(x0,N,color) in enumerate([(10,'100,208',green),(40,'144,483','#814782')]):
 y=1.55-j*1.05
 ax.plot([0,x0],[y,y],color=ink,lw=3,solid_capstyle='butt')
 ax.plot([x0,x0+10],[y,y],color=color,lw=11,solid_capstyle='butt')
 ax.scatter([x0],[y],s=40,color='white',edgecolor=ink,zorder=4,lw=1.5)
 ax.text(x0+5.35,y,f'{x0+1}–{x0+10}',ha='center',va='center',color='white',fontsize=8,weight='bold')
 ax.text(x0,y+.22,'After move '+str(x0),ha='center',fontsize=9,weight='bold')
 ax.text(x0,y-.35,N+' positions',ha='center',fontsize=8.5)
ax.text(23,1.56,'Forecast the next ten moves',va='center',weight='bold',color=green)
ax.text(0,.75,'Earlier moves observed',color=ink,fontsize=8.6)
save('windows',fig)
fig,aa=plt.subplots(1,2,figsize=(6.75,2.6),gridspec_kw={'width_ratios':[1,1.15]});fig.subplots_adjust(wspace=.51)
style(aa[0],'A   Next ten moves','x')
models=['rating','clocks','position','full']
v=np.array([sum(d[m][k]['scores'][1]['loss'] for m in months)/sum(d[m][k]['scores'][1]['N'] for m in months) for k in models])
assert np.allclose(v,[1.407105,1.276262,1.130239,1.118800],atol=.000001)
aa[0].set(yticks=range(4),yticklabels=['Ratings','+ Clocks','+ Position','Full model'],ylim=(3.5,-.5),xticks=[1.1,1.2,1.3,1.4],xlim=(1.05,1.51),xlabel='Late log loss  (lower is better)')
for i,u in enumerate(v):
 aa[0].scatter(u,i,c=green,s=29)
 aa[0].text(u+.018,i,f'{u:.3f}',va='center',fontsize=8.2)
style(aa[1],'B   Population contrast','x')
aa[1].axvline(0,c=grey,lw=1)
for i,m in enumerate(months):
 a,b=[d[m][k]['H']*1000 for k in ['full','observed']]
 aa[1].plot([a,b],[i,i],lw=1.3,color='#a7b6bf')
 aa[1].scatter([a],[i],color=green,s=30,zorder=3)
 aa[1].scatter([b],[i],color=ink,s=29,marker='D',zorder=3)
aa[1].set(yticks=range(4),yticklabels=labels[:4],ylim=(3.5,-.5),xticks=[-2,0,2,4,6],xlim=(-2.2,7.5),xlabel='Clock − board gradient (H × 1,000)')
aa[1].legend(handles=[line(green,'o','Model',''),line(ink,'D','Observed','')],loc='upper center',bbox_to_anchor=(.5,-.23),ncol=2,columnspacing=.8,handlelength=1,fontsize=8.5)
save('forecasts',fig)

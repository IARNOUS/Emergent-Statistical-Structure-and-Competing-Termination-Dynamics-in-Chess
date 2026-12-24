"""Run in folder with tact- and path- anonymous aggregates. Set LINK=1 only inside the temporary identifier linkage job."""
import numpy as np, os, csv, gzip,collections
linked=os.getenv('LINK')=='1'
def read(prefix):
 d={}
 for mo in [1,9,10,11]:
  with gzip.open('%s-%02d.csv.gz'%(prefix,mo),'rt') as f:
   for line in csv.reader(f):
    row=list(map(int,line));key=(mo,*row[:23])
    assert key not in d and row[-1]==1
    d[key]=row[23:-1]
 return d
T=read('tact');P=read('path')
assert T.keys()==P.keys()
keys=sorted(T)
M=np.array(keys,float)
m,b,c,s,g,clk,h,u,a,x,y,X,Y,Z,mat,l,cap,chk,pc,p,q,mm,res,board=M.T
D,Q,same,acted,post,w15,k15,left,lo,ls,hi,hs,agree,force,_,al,als,ah,ahs,aa,af,picked=np.array([T[k] for k in keys],float).T
path=np.array([P[k] for k in keys],float)
assert np.all(path[:,2]==w15) and np.all(path[:,3]==k15)
assert np.array_equal(q!=99999,Q!=99999)
live=Q!=99999;prev=X>=150;N=len(m)
assert N==20657 and sum(live)==18214 and np.all(acted[live])
base=np.choose(c.astype(int),[60,180,210,300,600,675])
z=clk/base;v=-Z/100
cols=[np.ones(N),v,v**2,g,z,z**2,s]
for w in [m,b,c,v//.5,b*10+c]:cols.extend(w==j for j in np.unique(w)[1:])
cols.extend([mat,mat**2,l,cap,chk,pc,mat>0,mat<0,g*s,z*s,Y/100])
orig=np.column_stack(cols)
d=-D/100
deeper=np.column_stack([orig,d,d**2,D-Z>50,D-Z< -50])
clock=np.column_stack([deeper,*[k for tm in [w15,k15,path[:,0],path[:,1]] for k in [tm/base,(tm/base)**2,tm<15,tm<30]]])
def narrow(t,second):return (t>=150)&(second<100)&(t-second>=100)
def hard(t,second):return (t-second>=100)&(t>=150)
def attributes(a,b,t,r,i,j):
 gap=np.clip(t-r,0,600)/100;g2=np.clip(a-b,0,600)/100
 return np.column_stack([t/100,a/100,gap,gap**2,g2,i,j,r==99999,narrow(t,r),hard(t,r),hard(a,b),narrow(a,b),gap*j,gap*i,gap*s])
fixed=attributes(lo,ls,hi,hs,agree,force)
real=attributes(al,als,ah,ahs,aa,af)
F=np.column_stack([clock,fixed]);A=np.column_stack([F,real,same])
po=np.clip(post,-1500,1500)/100
after=np.column_stack([A,po,po**2,picked,po<1,po<0,po<-.5,po<1.5,po>3])
narr=narrow(hi,hs);honest=narr&narrow(lo,ls)&(agree==1)
actn=narrow(ah,ahs)
miss=actn&(picked==0)&(post<100)
actag=actn&narrow(al,als)&(aa==1)
earlyrobust=miss&actag
deepstable=(D<=-150)&(abs(Z-D)<=50)&(abs(Z-Y)<=50)&(Y<=-150)
out=(Q>50)&live
end=np.where(live,out,res==1)
uu=np.arange(N)
if linked:
 ids={}
 for j in [1,9,10,11]:
  with open('/tmp/run-%02d/private.csv'%j) as f:
   for r in csv.reader(f):ids[(j,*map(int,r[:-2]))]=tuple(sorted(r[-2:]))
 pairs=[ids[k] for k in keys]
 pl1,pl2=np.unique(np.array(pairs).reshape(-1),return_inverse=True)[1].reshape(-1,2).T
 dy=np.unique(pairs,axis=0,return_inverse=True)[1].ravel()
def err(psi):
 if not linked:return np.linalg.norm(psi)
 player=np.bincount(np.r_[pl1,pl2],np.tile(psi,2))
 pair=np.bincount(dy,psi)
 return max(0.,player@player-pair@pair)**.5
# Each move from the point of view of the current decision maker.
arr=path[:,4:].reshape(N,10,6)
top,sec,hit,forcing,material,seconds=arr.transpose(2,0,1)
leading=np.where((s==1)[:,None],np.arange(10)%2==1,np.arange(10)%2==0)
# Next mover's assessment, or the deeper terminal checkpoint.
following=np.column_stack([-top[:,1:],Q*(-s)])
lost=(hit==0)&(following<100)&(top-following>=100)
bad=leading&lost
narrow_all=narrow(top,sec)
fragile=hard(top,sec)
# Only reaching positions with an edge of at least 1.5 before an outright return.
focal=np.where(leading,-top,top)
before=(np.maximum.accumulate(focal,axis=1)<=50)
def anyevent(e):return np.any(e&before,axis=1)&live
exposure=anyevent(leading&narrow_all)
broad=anyevent(leading&fragile)
missed=anyevent(bad&narrow_all)
bmiss=anyevent(bad&fragile)
collapse=anyevent(bad&(top>=150))
strictmiss=anyevent(bad&narrow_all&((top-sec)>=150)&(following<50))
quietmiss=anyevent(bad&narrow_all&(forcing==0))
# Disjoint attribution to the first observed loss of a clear lead, if any.
events=bad&(top>=150)&before
j0=np.argmax(events,axis=1)
first=collapse&narrow_all[uu,j0]
firstb=collapse&fragile[uu,j0]
other=collapse&~firstb
firstn=collapse&(j0<2)
# A missing position at or before 20 is excluded from path analyses.
assert (top[live]!=99999).all()
table=[]
def result(group,label,mask,yy,est,psi):
 se=err(psi)
 table.append([group,label,mask.sum(),sum(mask&prev),100*yy[mask&prev].mean(),100*yy[mask&~prev].mean(),est,se,est-1.96*se,est+1.96*se])
def fit(group,mask,B,outcomes):
 F=np.column_stack([prev[mask],B[mask]])
 inv=np.linalg.pinv(F,rcond=1e-9)
 outdict={}
 for label,yy in outcomes.items():
  Y0=yy[mask].astype(float)
  beta=inv@Y0
  psi=np.zeros(N);psi[mask]=100*(Y0-F@beta)*inv[0]
  est=100*beta[0]
  result(group,label,mask,yy,est,psi)
  outdict[label]=(est,psi)
 return outdict
def sweep(group,mask):
 base=fit(group,mask,orig,{'original':q>50,'return':out,'both':out&(q>50),'material':mm>0,
  'fixed':narr,'fixed_agree':honest,'fixed_broad':hard(hi,hs),'actual':actn,'first_miss':miss,
  'lost_after_first':post<100,'path':exposure,'broad':broad,'missed':missed,'bmiss':bmiss,
  'return_miss':out&missed,'return_other':out&~missed,'return_bmiss':out&bmiss,'return_no_bmiss':out&~bmiss,
  'return_strict':out&strictmiss,'return_quiet':out&quietmiss,'return_fixed':out&narr,
  'return_first':out&first,'return_gap_only':out&firstb&~first,'return_easy':out&other,'return_no_collapse':out&~collapse,
  'return_early':out&firstn,'return_late':out&collapse&~firstn,
  'return_first_miss':out&miss,'win_miss':(res==1)&missed,'win_other':(res==1)&~missed,
  'return_no_exposure':out&~exposure,'return_no_broad':out&~broad,
  'return_fixed_agree':out&honest,'return_actual':out&actn,
  'return_increase':out.astype(float)-(q>50),'drift50':D-Z>=50,
  'narrow_ever':(narrow_all&leading).any(1),'missed_ever':(bad&narrow_all).any(1),
  'return_agmiss':out&earlyrobust,'early_agmiss':earlyrobust,'act_agree':actag,
  'return_late_after_early':out&missed&~miss,'return_path_no_miss':out&exposure&~missed,
  'return_agree_both':out&missed&(q>50),'return_confirmed_other':out&~missed&(q>50),
  'mm_miss':(mm>0)&missed,'mm_other':(mm>0)&~missed,'return_both_early':out&missed&miss,
  'first_narrow':first,'first_easy':other,'first_gap':firstb,'fail_after_real':(picked==0)&actn})
 assert abs(sum(base[j][0] for j in ['return_first','return_gap_only','return_easy','return_no_collapse'])-base['return'][0])<1e-7
 last=base['return']
 for name,B in [('depth',deeper),('clock',clock),('fixed_controls',F),('actual_controls',A),('post',after)]:
  this=fit(group,mask,B,{name:out})[name]
  result(group,name+'_reduction',mask,out,last[0]-this[0],last[1]-this[1])
  last=this
for group,mask in [('full',live),('random',live&(u==1)),('stable',live&deepstable),('direct',live&(s<0)),('reply',live&(s>0)),('low',live&(b<1500)),('high',live&(b>1500)),('noBullet',live&(c!=0))]:
 sweep(group,mask)
for group,mask in [('all',np.ones(N,bool)),('allRandom',u==1),('allStable',deepstable)]:
 fit(group,mask,orig,{'fixed':narr,'fixed_agree':honest,'fixed_broad':hard(hi,hs),'win':res==1,'end':end,'early':~live,'failed':miss,'actual':actn,'with_move':acted,'no_lead_deep':D> -150})
 fit(group,mask,F,{'fixed_end':end,'fixed_win':res==1})
for group,mask in [('narrow_only',actn),('verified',actag),('wide_only',~actn&(ah>=150)),('fixed_only',narr),('safe',~narr),('nofragile',~broad)]:
 fit(group,mask&live,orig,{'return':out,'deviation':picked==0,'post_under_1':post<100})
with open('dyadic.csv' if linked else 'independent.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('group label N leaders raw_lead raw_control estimate se lower upper'.split());w.writerows(table)


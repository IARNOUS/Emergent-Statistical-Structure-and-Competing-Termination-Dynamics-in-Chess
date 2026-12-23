import numpy as np, csv,collections,sys,glob,os
from math import sqrt
raw=[];pairs=[]
for m in [1,9,10,11]:
 with open('/tmp/run-%02d/private.csv'%m) as f:
  for r in csv.reader(f):
   raw.append([m]+list(map(int,r[:-2])));pairs.append(tuple(sorted(r[-2:])))
M=np.array(raw,dtype=float)
def one(label,sub,depth='deep',adjust=True):
 d=M[sub];idx=np.flatnonzero(sub)
 if len(idx)<200:return
 m,b,c,s,g,clk,h,u,a,x,y,X,Y,Z,mat,l,cap,chk,pc,p,q,mm,res,board,e1,f1,ma1,e2,f2,ma2,H=d.T
 lead=(x if depth=='shallow' else X)>=150
 if min(sum(lead),sum(~lead))<50:return
 score=-dict(deep=Z,mid=Y,shallow=y)[depth]/100
 z=clk/np.choose(c.astype(int),[60,180,210,300,600,675])
 A=[np.ones(len(d)),score,score**2,g,z,z**2,s]
 for w in [m,b,c,score//.5,b*10+c]:
  A.extend([w==v for v in np.unique(w)[1:]])
 if adjust:A.extend([mat,mat**2,l,cap,chk,pc,(mat>0),(mat<0),g*s,z*s,Y/100 if depth=='deep' else score])
 A=np.array(A).T
 live=q!=99999
 always=np.ones(len(d),bool)
 sim=.5*((f1>50).astype(float)+(f2>50))
 human=q>50
 if label=='withBot':
  A=np.column_stack([A,*[v/100 for v in (e1,f1,e2,f2)],*[v>50 for v in (e1,f1,e2,f2)],ma1,ma2])
 for end,v,keep in [('human',human,live),('blind100',f1>50,always),('blind400',f2>50,always),('blind',sim,always),('blindLive',sim,live),('diff',human-sim,live),('botMat',.5*((ma1>0).astype(float)+(ma2>0)),always),('humanEarly',H>50,H!=99999),('blindEarly',.5*((e1>50).astype(float)+(e2>50)),always),('humanWorse',q<Z-300,live),('botWorse',.5*((f1<Z-300).astype(float)+(f2<Z-300)),always),('win',res==1,always)]:
  F=np.column_stack([lead[keep],A[keep]])
  inv=np.linalg.pinv(F,rcond=1e-9)
  beta=inv@v[keep]
  psi=(v[keep]-F@beta)*inv[0]
  pl=collections.Counter();dy=collections.Counter()
  for i,w in zip(idx[keep],psi):
   a1,a2=pairs[i];pl[a1]+=w;pl[a2]+=w;dy[a1,a2]+=w
  V=sum(w*w for w in pl.values())-sum(w*w for w in dy.values())
  se=100*sqrt(max(V,0));est=100*beta[0]
  out.writerow([label,end,sum(lead&keep),sum((~lead)&keep),len(pl),est,se,est-1.96*se,est+1.96*se,np.linalg.matrix_rank(F),np.max(abs(inv[0]))])
with open('blind-results/inference.csv','w',newline='') as f:
 out=csv.writer(f);out.writerow('spec outcome leading comparison players estimate se lo hi rank maxweight'.split())
 m,b,c,s,g,clk,h,u,a,x,y,X,Y,Z,mat,l,cap,chk,pc,p,q,mm,res,board,e1,f1,ma1,e2,f2,ma2,H=M.T
 main=(Z<=-150)&(Z>-700)&(abs(X)<1000)&(abs(x)<1000)&((X>=150)==(x>=150))
 assert main.all()
 for name,mask in [('main',main),('withBot',main),('low',b<1500),('high',b>1500),('random',u==1),('stable',(Y<=-150)&(abs(Z-Y)<=50)&(abs(Z-y)<=75)),('noBullet',c!=0),('neutral',(X>=150)|(abs(X)<100)),('near',Z>=-300)]:
  one(name,mask)
 for k in (1,9,10,11):one('month'+str(k),m==k)
print(len(raw))

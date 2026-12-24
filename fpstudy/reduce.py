import pandas as pd,numpy as np,sys,os,hashlib,gzip,glob,json
mo=sys.argv[1]
base='input/'+mo
files=sorted(glob.glob(base+'/*.gz'))
assert files,base
cols='control rating gap equal cause result plies'.split()
tables=[]
for f in files:
 df=pd.read_csv(f)
 assert list(df)==cols+['count','gap_sum'],df.columns
 tables.append(df)
 if len(tables)>=6:tables=[pd.concat(tables).groupby(cols,as_index=False,sort=False).sum()]
h=tables[0] if len(tables)==1 else pd.concat(tables).groupby(cols,as_index=False).sum()
sha=hashlib.sha256(gzip.open(files[0]).read()).hexdigest() if len(files)==1 else 'parts'
print(mo,sha,len(h),h['count'].sum(),flush=True)
out={}
def put(key,d):
 out[key]=d.to_numpy(dtype=np.int64)
controls=['60+0','180+0','180+2','300+0','600+0','600+5']
assert set(h.control)==set(controls)
for i,tc in enumerate(controls):
 z=h[h.control==tc]; w=z[(z.gap>=-400)&(z.gap<400)]
 d=w[w.cause.isin(['checkmate','normal_decisive_nonmate'])].copy()
 assert set(d.result)=={'1-0','0-1'}
 d['band']=d.rating//200*200
 d['white']=(d.result=='1-0').astype(int)
 count=lambda a:int(a['count'].sum())
 qual=d.groupby(['rating','gap'])['count'].sum()
 out['n'+str(i)]=np.array([count(z),count(w),count(d),qual[qual>=2400].sum(),count(w[w.cause=='clock']),count(w[w.cause=='board_draw']),count(d[d.equal==1])])
 small=d[d.equal==1].groupby(['rating','plies'],as_index=False)['count'].sum()
 put('e'+str(i),small)
 big=d.groupby(['band','gap','white','plies'],as_index=False)[['count','gap_sum']].sum()
 totals=big.groupby(['band','gap'])['count'].transform('sum')
 put('b'+str(i),big[totals>=2400])
 # Independent reconciliation and clock/draw sensitivity under the same near-equal screen
 for tag,subset in [('all',w),('normal',w[w.cause!='clock'])]:
  put(tag+str(i),subset[subset.equal==1].groupby(['rating','plies'],as_index=False)['count'].sum())
 print(tc,out['n'+str(i)],flush=True)
np.savez_compressed('packed/'+mo+'.npz',**out)

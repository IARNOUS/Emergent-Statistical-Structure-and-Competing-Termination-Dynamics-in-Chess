"""Exploratory development sample. Aggregate counters only."""
import re,sys,collections,hashlib,subprocess,zstandard,io,gzip,csv
m=sys.argv[1]
url=f'https://database.lichess.org/standard/lichess_db_standard_rated_2026-{m}.pgn.zst'
size=512*1024**2
subprocess.run(['curl','--fail','--silent','--show-error','-L','-r',f'0-{size-1}','--max-filesize',str(size),'-D','headers','-o','block',url],check=True)
import os
assert os.path.getsize('block')==size and f'bytes 0-{size-1}/' in open('headers').read().lower()
print(m,hashlib.sha256(open('block','rb').read()).hexdigest(),flush=True)
cs=['60+0','180+0','180+2','300+0','600+0','600+5']
counts=collections.Counter(); au=collections.Counter()
ev=re.compile(rb'\[%eval ([^]]+)\]'); token=re.compile(rb'\{[^}]*\}|\d+\.+|\S+')
def score(x):
 if x.startswith(b'#'):return -100 if b'-' in x else 100
 return float(x)
def run(h,line):
 au['records']+=1
 if h.get('TimeControl') not in cs or 'Tournament' in h or 'tournament' in h['Event'].lower() or 'BOT' in (h.get('WhiteTitle'),h.get('BlackTitle')) or h.get('Termination') not in ('Normal','Time forfeit'):return
 try:w,b=int(h['WhiteElo']),int(h['BlackElo'])
 except: return
 if not (-100<=w-b<100 and 1600<=w+b<4400):return
 c=cs.index(h['TimeControl']); band=((w+b)//400)*200+100; gap=(w-b+100)//25
 outcome={'1-0':1,'0-1':-1,'1/2-1/2':0}.get(h.get('Result'))
 if outcome is None:return
 board=h['Termination']=='Normal' and outcome!=0
 tag=b'[%eval ' in line
 au['eligible']+=1
 n=line.count(b'[%clk ')
 if not n:return
 length=(n+1)//2
 stage=1 if 11<=length<=20 else 2 if 41<=length<=50 else 0
 counts['base',c,band,gap,stage,int(board),int(tag),outcome]+=1
 if not tag:return
 au['tagged']+=1
 # One evaluation after each move through the penultimate ply. Ignore final ply.
 E=[]
 for a in re.findall(rb'\{[^}]*\}',line):
  if b'[%clk ' in a:E.append(ev.search(a))
 if len(E)!=n or n<3 or not all(E[:-1]):return
 z=[score(x.group(1)) for x in E[:-1]]
 au['aligned']+=1
 for threshold,reset in [(1.5,.5),(1,.3),(2,.75)]:
  s=0;beg=0;num=0
  def log(end,reason):
   x=abs(z[beg]);strength=0 if x<2 else 1 if x<3 else 2 if x<5 else 3
   counts['spell',threshold,c,band,num==1,strength,int(s==(1 if beg%2 else -1)),min(beg//20,3),reason]+=1
  for i,v in enumerate(z):
   if s and v*s<=reset:
    log(i,'flip' if v*s<=-threshold else 'lost');s=0
   if not s and abs(v)>=threshold:
    s=1 if v>0 else -1;beg=i;num+=1
  if s:log(len(z),('win' if outcome==s else 'loss') if board else 'other')
  if board:
   L=len(z)-beg if s else 0
   cat=0 if not s else 1 if L<=5 else 2 if L<=15 else 3 if L<=30 else 4
   counts['end',threshold,c,band,gap,stage,cat,s*outcome,outcome]+=1
  # Fixed evaluation at move ten, then track uninterrupted lead.
  if len(z)>20 and abs(z[19])>=threshold:
   sign=1 if z[19]>0 else -1
   strength=sum(abs(z[19])>=x for x in [2,3,5])
   loss=next((k for k,x in enumerate(z[20:],1) if sign*x<=reset),0)
   event='lost' if loss else ('win' if outcome==sign else 'loss') if board else 'other'
   counts['ten',threshold,c,band,strength,sign,event]+=1
h={}
with open('block','rb') as f, zstandard.ZstdDecompressor().stream_reader(f) as stream:
 for line in io.BufferedReader(stream,buffer_size=1048576):
  if line.startswith(b'[Event '):h={}
  if line.startswith(b'['):
   key,_,v=line.partition(b' "')
   if key[1:] in (b'Event',b'WhiteTitle',b'BlackTitle',b'TimeControl',b'WhiteElo',b'BlackElo',b'Termination',b'Result',b'Tournament'):h[key[1:].decode()]=v.split(b'"')[0].decode(errors='replace')
  elif line.startswith(b'1.') and line.endswith(b'\n'):run(h,line)
print(m,au,flush=True)
assert au['aligned']>1000
with gzip.open('pilot-'+m+'.csv.gz','wt') as f:
 for key,value in sorted(counts.items()):csv.writer(f).writerow([*key,value])

"""Exploratory development sample. Aggregate counters only."""
import random,os,chess,math,re,sys,collections,hashlib,subprocess,zstandard,io,gzip,csv
m=sys.argv[1]
url=f'https://database.lichess.org/standard/lichess_db_standard_rated_2026-{m}.pgn.zst'
size=48*1024**2
if not os.path.exists('block'):
 subprocess.run(['curl','--fail','--silent','--show-error','-L','-r',f'0-{size-1}','--max-filesize',str(size),'-D','headers','-o','block',url],check=True)
import os
assert os.path.getsize('block')==size and f'bytes 0-{size-1}/' in open('headers').read().lower()
print(m,hashlib.sha256(open('block','rb').read()).hexdigest(),flush=True)
cs=['60+0','180+0','180+2','300+0','600+0','600+5']
counts=collections.Counter(); au=collections.Counter()

engine=subprocess.Popen(['/usr/games/stockfish'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
def send(x):
 print(x,file=engine.stdin,flush=True)
def until(x):
 for l in engine.stdout:
  if l.startswith(x):return
 raise RuntimeError('engine closed')
print(engine.stdout.readline(),flush=True)
send('uci');until('uciok')
send('setoption name Hash value 4')
def evaluate(b,nodes):
 send('setoption name Clear Hash')
 send('isready');until('readyok')
 send('position fen '+b.fen())
 send('go nodes '+str(nodes))
 score=None
 for l in engine.stdout:
  if l.startswith('bestmove'):break
  if ' score ' in l and 'bound' not in l:
   ty,v=l.split(' score ')[1].split()[:2]
   score=int(v) if ty=='cp' else (20000 if int(v)>0 else -20000)
 assert score is not None
 return score
def bucket(x):
 return (1 if x>=0 else -1)*sum(abs(x)>=z for z in [50,100,150,200,250,300,400,500,700,1000])
stripper=re.compile(rb'\{[^}]*\}|\d+\.+|\$\d+')
rng=random.Random(int(m)+897123)
def material(pos):
 return sum(w*(len(pos.pieces(i,True))-len(pos.pieces(i,False))) for i,w in enumerate([0,1,3,3,5,9]) if i)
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

 if n<=30 or band not in [900,1100,1900,2100]:return
 au['target']+=1
 moves=[v.rstrip(b'!?') for v in stripper.sub(b' ',line).split()[:-1]]
 if len(moves)!=n:
  au['count_error']+=1;return
 pos=chess.Board()
 try:
  for mv in moves[:40]:pos.push_san(mv.decode())
  while pos.ply()>30:pos.pop()
 except ValueError:
  au['parse_error']+=1;return
 y=evaluate(pos,800)
 if abs(y)<150:return
 au['screen']+=1
 sign=1 if y<0 else -1 # perspective of the player behind at 15
 z=pos.copy()
 while z.ply()>20:z.pop()
 x=evaluate(z,800)*sign
 rev=150<=x<1000
 draw=rng.randrange(4)
 if not rev and draw!=0:return
 au['sample']+=1
 # Deep readouts at three checkpoints for all sampled games
 X=evaluate(z,6400)*sign
 Y=evaluate(pos,6400)*sign
 yy=evaluate(pos,25600)*sign
 mat=material(pos)*sign
 legal=pos.legal_moves.count()
 cap=sum(1 for _ in pos.generate_legal_captures())
 check=int(pos.is_check())
 pieces=len(pos.piece_map())
 clock=re.findall(rb'\[%clk (\d+):(\d+):(\d+)',line)
 def seconds(j):
  if len(clock)<30:return -1
  H,M,S=map(int,clock[j]);return H*3600+M*60+S
 diff=(seconds(28)-seconds(29))*sign
 p=q=mm=99999
 if n>40:
  for mv in moves[30:40]:pos.push_san(mv.decode())
  p=evaluate(pos,800)*sign
  q=evaluate(pos,6400)*sign
  mm=material(pos)*sign
 def clip(x):return max(-1500,min(1500,x)) if x!=99999 else x
 result=outcome*sign
 key=(band,c,sign,(w-b)*sign,diff,int(rev),int(draw==0),int(tag),clip(x),clip(y*sign),clip(X),clip(Y),clip(yy),mat,legal,cap,check,pieces,clip(p),clip(q),mm,result,int(h['Termination']=='Normal'))
 counts[key]+=1
 local.writerow([*key,h['White'],h['Black']])
 if au['sample']%2000==0:print(m,au,flush=True)
private=open('private.csv','w')
local=csv.writer(private)
h={}
with open('block','rb') as f, zstandard.ZstdDecompressor().stream_reader(f) as stream:
 for line in io.BufferedReader(stream,buffer_size=1048576):
  if line.startswith(b'[Event '):h={}
  if line.startswith(b'['):
   key,_,v=line.partition(b' "')
   if key[1:] in (b'Event',b'White',b'Black',b'WhiteTitle',b'BlackTitle',b'TimeControl',b'WhiteElo',b'BlackElo',b'Termination',b'Result',b'Tournament'):h[key[1:].decode()]=v.split(b'"')[0].decode(errors='replace')
  elif line.startswith(b'1.') and line.endswith(b'\n'):run(h,line)
private.close()
print(m,au,flush=True)
send('quit');engine.wait()
assert au['target']>1000 and au['count_error']+au['parse_error']<.01*au['target']
with gzip.open('mem-'+m+'.csv.gz','wt') as f:
 for key,value in sorted(counts.items()):csv.writer(f).writerow([*key,value])


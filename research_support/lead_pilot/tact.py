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

# Match previous aggregate from cheap features then verify shallow evaluations.
keys=collections.defaultdict(list)
with gzip.open('mem-'+m+'.csv.gz','rt') as f:
 for r in csv.reader(f):
  k=tuple(map(int,r[:-1]))
  keys[k[:5]+k[7:8]+k[13:18]+k[21:23]].append((k,int(r[-1])))
part=int(sys.argv[2])
def search(b,budget,multi=False):
 # Scores from side to move. Keep last complete iteration for two lines.
 if b.is_checkmate():return (-1500,None,99999)
 if b.is_stalemate() or b.is_insufficient_material():return (0,None,99999)
 two=multi and b.legal_moves.count()>1
 send('setoption name MultiPV value '+str(2 if two else 1))
 send('ucinewgame');send('isready');until('readyok')
 send('position fen '+b.fen());send('go nodes '+str(budget))
 dct={};ans=None
 for line in engine.stdout:
  if line.startswith('bestmove'):break
  if ' score ' not in line or ' pv ' not in line or 'bound' in line:continue
  z=line.split();i=z.index('score');v=int(z[i+2]);v=v if z[i+1]=='cp' else (1500 if v>0 else -1500)
  depth=int(z[z.index('depth')+1]);idx=int(z[z.index('multipv')+1])
  dct[depth,idx]=(clip(v),z[z.index('pv')+1])
  if (depth,1) in dct and (not two or (depth,2) in dct):
   ans=(*dct[depth,1],dct[depth,2][0] if two else 99999)
 send('setoption name MultiPV value 1')
 assert ans
 return ans
def profile(b,played=None):
 lo,u,v=search(b,8000,True);hi,w,t=search(b,32000,True)
 move=chess.Move.from_uci(w) if w else None
 return (lo,v,hi,t,int(u==w),int(move is not None and (b.is_capture(move) or b.gives_check(move))),int(played==w and w is not None))
def clip(v):return max(-1500,min(1500,v))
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
 if au['records']%4!=part:return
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
 clock=re.findall(rb'\[%clk (\d+):(\d+):(\d+)',line)
 def seconds(j):
  if len(clock)<30:return -1
  H,M,S=map(int,clock[j]);return H*3600+M*60+S

 cand=[]
 for sign in (-1,1):
  key=(band,c,sign,(w-b)*sign,(seconds(28)-seconds(29))*sign,int(tag),material(pos)*sign,pos.legal_moves.count(),sum(1 for _ in pos.generate_legal_captures()),int(pos.is_check()),len(pos.piece_map()),outcome*sign,int(h['Termination']=='Normal'))
  if key in keys:cand.extend(keys[key])
 if not cand:return
 y=evaluate(pos,800)
 if abs(y)<150:return
 sign=1 if y<0 else -1
 z=pos.copy()
 while z.ply()>20:z.pop()
 x=evaluate(z,800)*sign
 cand=[k for k,num in cand if k[2]==sign and k[8:10]==(clip(x),clip(y*sign)) and ((n>40)==(k[18]!=99999))]
 if not cand:return
 # Extra check for collisions.
 if len(cand)>1 or not (150<=x<1000):
  Y=evaluate(pos,6400)*sign
  cand=[k for k in cand if k[11]==clip(Y)]
 if len(cand)!=1:au['ambiguous']+=1;return
 k=cand[0]
 if abs(k[10])>=1000 or abs(k[8])>=1000 or not(-700<k[12]<=-150) or (k[8]>=150)!=(k[10]>=150):return
 if seen[k]:au['duplicates']+=1;return
 seen[k]+=1
 # Fixed baseline. The leading player faces either the original board
 # or the engine's best first move by the trailing player.
 z15,best,_=search(pos,64000)
 fixed=pos.copy()
 if sign==1:fixed.push_uci(best)
 act=pos.copy()
 if sign==1:act.push_san(moves[30].decode())
 j=30+int(sign==1)
 played=act.parse_san(moves[j].decode()).uci() if n>j else None
 baseline=profile(fixed,played if act.fen()==fixed.fen() else None)
 actual=baseline if act.fen()==fixed.fen() else profile(act,played)
 post=99999
 if played:
  act.push_uci(played)
  post=-search(act,16000)[0]
 e=pos.copy()
 for mv in moves[30:40]:e.push_san(mv.decode())
 end=search(e,32000)[0]*sign if n>40 else 99999
 row=k+(z15*sign,end,int((sign<0 or pos.parse_san(moves[30].decode()).uci()==best)),int(played is not None),post,seconds(28),seconds(29),seconds(j) if n>j and j<len(clock) else -1)+baseline+actual
 counts[row]+=1
 au['complete']+=1
 if au['complete']%1000==0:print(m,au,flush=True)
seen=collections.Counter()
h={}
with open('block','rb') as f, zstandard.ZstdDecompressor().stream_reader(f) as stream:
 for line in io.BufferedReader(stream,buffer_size=1048576):
  if line.startswith(b'[Event '):h={}
  if line.startswith(b'['):
   key,_,v=line.partition(b' "')
   if key[1:] in (b'Event',b'White',b'Black',b'WhiteTitle',b'BlackTitle',b'TimeControl',b'WhiteElo',b'BlackElo',b'Termination',b'Result',b'Tournament'):h[key[1:].decode()]=v.split(b'"')[0].decode(errors='replace')
  elif line.startswith(b'1.') and line.endswith(b'\n'):run(h,line)

print(m,au,flush=True)
send('quit');engine.wait()
assert au['complete']>700 and au['count_error']+au['parse_error']<.01*au['target']
with gzip.open('tact-'+m+'-'+str(part)+'.csv.gz','wt') as f:
 for key,value in sorted(counts.items()):csv.writer(f).writerow([*key,value])


"""Aggregate only. No game identifiers, PGN, positions or individual records exported."""
import sys,re,csv,os,subprocess,collections,multiprocessing as mp,atexit
import chess
from pathlib import Path
from multiprocessing.util import Finalize
def start():
    global engine
    engine=subprocess.Popen(['/usr/games/stockfish'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
    Finalize(None,engine.terminate,exitpriority=10)
    send('uci')
    while not line().startswith('uciok'):pass
    send('setoption name Threads value 1')
    send('setoption name Hash value 1')
    send('isready')
    while not line().startswith('readyok'):pass
def send(cmd):
    engine.stdin.write(cmd+'\n');engine.stdin.flush()
def line():
    s=engine.stdout.readline()
    if not s:raise RuntimeError('Stockfish unavailable')
    return s.strip()
def score(fen,nodes):
    send('setoption name Clear Hash')
    send('position fen '+fen)
    send('go nodes '+str(nodes))
    v=None
    while True:
        s=line()
        if s.startswith('bestmove'):break
        if ' score ' in s and 'bound' not in s:
            k,d=s.split(' score ')[1].split()[:2]
            v=int(d) if k=='cp' else (1200 if int(d)>0 else -1200)
    if v is None:return None
    return min(1200,max(-1200,v))*(1 if fen.split()[1]=='w' else -1)
def bins(scores):
    a,b,c=scores
    # Positive loss is a deterioration in evaluation for the mover.
    w=max(0,a-b);d=max(0,c-b)
    return (sum(c>=t for t in (-250,-60,60,250)),int(w>=100),int(d>=100))
def evaluate(pair):
    idx,row=pair
    tc,r,g,n,y,moves=row.rstrip().split('\t',5)
    r,g,n,y=map(int,(r,g,n,y))
    base,inc=map(int,tc.split('+'))
    rec=[];qa=[]
    if n<=20:return (tc,r,g,n,y,rec,qa,'short')
    # Require one mainline clock per ply and exact matching SAN count.
    clocks=[h*3600+m*60+s for h,m,s in (map(int,z) for z in re.findall(r'\[%clk (\d+):(\d+):(\d+)',moves))]
    plain=re.sub(r'\{[^}]*\}',' ',moves)
    sans=[re.sub(r'[!?]+$','',s) for s in re.sub(r'\d+\.+',' ',plain).split() if s not in ('1-0','0-1','1/2-1/2','*') and not s.startswith('$')]
    if len(clocks)!=n or len(sans)!=n:return (tc,r,g,n,y,rec,qa,'alignment')
    board=chess.Board()
    recent=[]
    for i in range(80 if n>80 else 20):
        if clocks[i]>(clocks[i-2] if i>=2 else base)+inc+1:return (tc,r,g,n,y,rec,qa,'clock')
        try:board.push_san(sans[i])
        except ValueError:return (tc,r,g,n,y,rec,qa,'san')
        if i in (17,18,19,77,78,79):recent.append(board.fen())
        if i not in (19,79):continue
        assert board.turn==chess.WHITE
        if board.is_checkmate() or board.is_stalemate():return (tc,r,g,n,y,rec,qa,'terminal')
        val=[score(f,600) for f in recent]
        if None in val:return (tc,r,g,n,y,rec,qa,'no_score')
        p,w,b=bins(val)
        # Count legal forcing options at the landmark, before any subsequent play.
        forcing=sum(board.is_capture(m) or board.gives_check(m) or bool(m.promotion) for m in board.legal_moves)
        tac=0 if forcing==0 else 1 if forcing<4 else 2
        total=base+inc*((i+1)//2)
        W,B=clocks[i-1:i+1]
        clk=3*int(min(W,B)*4<total)+(1 if abs(W-B)*10<total else (2 if W>B else 0))
        j=(i+1)//2
        rec.append((j,clk,p,tac,w,b,y if n<=i+21 else 5))
        if idx%25==0:
            deep=[score(f,3600) for f in recent]
            if None not in deep:qa.append((j,p,w,b,*bins(deep)))
        recent=[]
    return (tc,r,g,n,y,rec,qa,'ok')
if __name__=='__main__':
    hist=collections.Counter();qc=collections.Counter();checks=collections.Counter();pre=collections.Counter()
    with open(sys.argv[1]) as src,mp.Pool(min(4,len(os.sched_getaffinity(0))),initializer=start) as pool:
        for idx,(t,r,g,n,y,rec,qa,flag) in enumerate(pool.imap(evaluate,enumerate(src),chunksize=24)):
            qc[flag]+=1
            pre[t,r,g,int(n>20),int(n>80),flag]+=1
            if flag=='ok':
                for row in rec:hist[(t,r,g)+row]+=1
                checks.update(qa)
            if idx%5000==0:print(idx,dict(qc),flush=True)
    print(dict(qc),flush=True)
    assert qc['ok']>5000 and sum(checks.values())>100
    for name,h,d in [('landmarks','tc,r,g,j,clk,p,tac,w,b,y',hist),('quality','j,p,w,b,P,W,B',checks),('risk','tc,r,g,at10,at40,flag',pre)]:
        with open('reduced/'+name+'.csv','w') as f:
            out=csv.writer(f);out.writerow(h.split(',')+['n'])
            for k,v in sorted(d.items()):out.writerow([*k,v])
    Path('reduced/engine.txt').write_text(subprocess.check_output(['dpkg-query','-W','stockfish'],text=True))

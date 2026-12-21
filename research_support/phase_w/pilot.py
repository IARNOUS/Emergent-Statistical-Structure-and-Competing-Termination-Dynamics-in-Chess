"""Exploratory four-piece pilot. Only aggregate statistics leave runner."""
from pathlib import Path
from collections import Counter
from functools import lru_cache
import os, sys, hashlib, io, re, json, statistics
import chess, chess.syzygy, zstandard as zstd
import pandas as pd
import numpy as np
import range_archive as ra
root=Path(os.environ['RUNNER_TEMP'])
out=Path('phase-w-report');out.mkdir(exist_ok=True)
tb=chess.syzygy.open_tablebase(str(root/'pc/data/syzygy/regular'))
stats=Counter()
rows=[]
players={}
controls=['60+0','180+0','180+2','300+0','600+0','600+5']
def canonical(b):
    x=b if b.turn else b.mirror()
    left=' '.join(x.fen().split()[:4])
    right=' '.join(x.transform(chess.flip_horizontal).fen().split()[:4])
    return min(left,right)
@lru_cache(maxsize=150000)
def burden(fen):
    b=chess.Board(fen)
    moves=list(b.legal_moves)
    if not moves or b.is_insufficient_material():return None
    errors=0
    for m in moves:
        b.push(m)
        errors+=int(tb.probe_wdl(b)==2)
        b.pop()
    return errors/len(moves)
def choices(b):
    result={}
    for m in list(b.legal_moves):
        b.push(m)
        if tb.probe_wdl(b)==0:
            result[m]=burden(canonical(b))
        b.pop()
    return result
def clock(t):
    h,m,s=map(int,t.split(':'))
    return h*3600+m*60+s
def parse(tags,line):
    stats['complete_games']+=1
    tc=tags.get('TimeControl')
    if tc not in controls or tags.get('Termination') not in ('Normal','Time forfeit'):return
    if any(x in tags.get('Event','').lower() for x in ['arena','swiss','tournament']):return
    if any(tags.get(c+'Title')=='BOT' for c in ('White','Black')) or 'FEN' in tags:return
    rr=[tags.get(c+'Elo','') for c in ('White','Black')]
    if not all(x.isdigit() for x in rr):return
    rr=list(map(int,rr))
    stats['eligible_games']+=1
    if line.count('x')<28:return
    stats['capture_candidates']+=1
    san=[x for x in re.sub(r'\{[^}]*\}',' ',line).split() if x[0].isalpha() or x[0]=='O']
    times=re.findall(r'\[%clk (\d+:\d+:\d+)\]',line)
    if len(times)!=len(san):
        stats['clock_mismatch']+=1;return
    t=list(map(clock,times))
    b=chess.Board()
    seen=set()
    for i,token in enumerate(san):
        try:m=b.parse_san(token.rstrip('!?'))
        except ValueError:
            stats['san_error']+=1;return
        if (chess.popcount(b.occupied)<=4 and not b.castling_rights and b.halfmove_clock<70
            and not b.is_insufficient_material() and not b.is_repetition(2) and tb.probe_wdl(b)==0):
            key=canonical(b)
            if key not in seen:
                seen.add(key)
                stats['drawn_positions']+=1
                opts=choices(b)
                if len(opts)>=2 and None not in opts.values() and max(opts.values())>min(opts.values()):
                    stats['informative_choices']+=1
                    if m in opts:
                        stats['preserved']+=1
                        d=opts[m]
                        err=dt=np.nan
                        if i+1<len(san):
                            b.push(m)
                            b.push_san(san[i+1].rstrip('!?'))
                            err=int(tb.probe_wdl(b)==2)
                            b.pop();b.pop()
                            dt=t[i-1]+int(tc.split('+')[1])-t[i+1]
                            if dt<0:dt=np.nan
                        rows.append((stats['complete_games'],tc,key,rr[i%2],rr[1-i%2],t[i-2],t[i-1],
                            d,d-statistics.mean(opts.values()),err,dt,i+1,len(opts),b.halfmove_clock,players.setdefault(tags['White' if i%2==0 else 'Black'].lower(),len(players)),players.setdefault(tags['Black' if i%2==0 else 'White'].lower(),len(players))))
        b.push(m)
url='https://database.lichess.org/standard/lichess_db_standard_rated_2026-11.pgn.zst'
size=128*1024**2
plan=ra.probe(url,size)
import time
for attempt in range(4):
    try:
        ra.download(plan,0,root/'sample');break
    except OSError:
        if attempt==3:raise
        time.sleep(5)
path=ra.verify(plan,0,root/'sample')
with path.open('rb') as f, zstd.ZstdDecompressor().stream_reader(f,read_across_frames=True) as stream:
    tags={}; moves=[]
    for line in io.TextIOWrapper(stream,encoding='utf8',errors='replace'):
        if line.startswith('[Event '):
            if moves:parse(tags,' '.join(moves))
            tags={};moves=[]
        if line.startswith('['):
            k,_,v=line[1:].partition(' "')
            tags[k]=v.rsplit('"',1)[0]
        elif line.strip():moves.append(line.strip())
# The last partial game is deliberately discarded.
df=pd.DataFrame(rows,columns='game control board rating other own opp difficulty excess error seconds ply nchoices halfmove mover rival'.split())
print(stats,flush=True)
assert stats['complete_games']>0 and stats['san_error']<max(2,.01*stats['capture_candidates'])
report=dict(url=url,bytes=size,sha256=ra.digest(path),counts=dict(stats),games=int(df.game.nunique()))
def support(keys):
    groups=df.groupby(keys)
    n=groups.game.nunique()
    diff=groups.rating.max()-groups.rating.min()
    varied=groups.difficulty.nunique()>1
    return dict(positions=len(n),repeated=int((n>=2).sum()),five_games=int((n>=5).sum()),
        rating_span_200=int(((n>=2)&(diff>=200)).sum()),span_and_different_choice=int(((diff>=200)&varied).sum()),
        matched_rows=int(groups.size()[(diff>=200)&varied].sum()))
def compare(x,keys):
    # Include all qualifying pairs, including ties. Never select on the contrast.
    totals=[]
    for _,a in x.groupby(keys):
        if len(a)<2 or a.rating.max()-a.rating.min()<200:continue
        b=a.merge(a,how='cross',suffixes=('_h','_l'))
        b=b[(b.rating_h-b.rating_l>=200)&(b.game_h!=b.game_l)&(b.mover_h!=b.mover_l)&(b.rival_h!=b.rival_l)&(b.mover_h!=b.rival_l)&(b.mover_l!=b.rival_h)]
        if not len(b):continue
        v=b.difficulty_h-b.difficulty_l
        totals.append((len(b),float(v.mean()),int((v==0).sum()),int((v>0).sum()),int((v<0).sum()),set(b.game_h)|set(b.game_l)))
    if not totals:return dict(groups=0)
    return dict(groups=len(totals),pairs=sum(z[0] for z in totals),games=len(set.union(*(z[-1] for z in totals))),
        group_mean_difference=statistics.mean(z[1] for z in totals),ties=sum(z[2] for z in totals),higher=sum(z[3] for z in totals),lower=sum(z[4] for z in totals))
if len(df):
    for cols in [['board'],['board','control'],['board','control','halfmove']]:
        report['_'.join(cols)]=support(cols)
    for name,x in [('all',df),('first',df.drop_duplicates('game'))]:
        for spec in [['board','control'],['board','control','halfmove']]:
            report[name+'_'+'_'.join(spec)+'_pairs']=compare(x,spec)
    df['band']=df.rating//400*400
    df['bin']=np.minimum((df.difficulty*4).astype(int),3)
    df['reserve']=pd.cut(df.opp,[-1,5,30,1e6],labels=['0-5','6-30','31+'])
    for name,x in [('first',df.drop_duplicates('game')),('all',df)]:
        x.groupby(['bin','reserve'],observed=True).agg(games=('game','nunique'),decisions=('game','size'),replies=('error','count'),errors=('error','sum'),mean_seconds=('seconds','mean')).to_csv(out/(name+'-reserve.csv'))
        x.groupby('bin').agg(games=('game','nunique'),decisions=('game','size'),replies=('error','count'),errors=('error','sum'),mean_seconds=('seconds','mean')).to_csv(out/(name+'-bins.csv'))
    for field in ['band','bin','control']:
        df.groupby(field).agg(decisions=('game','size'),games=('game','nunique'),mean_excess=('excess','mean'),observed_replies=('error','count'),error_rate=('error','mean'),mean_seconds=('seconds','mean')).to_csv(out/(field+'.csv'))
print(report,flush=True)
(out/'summary.json').write_text(json.dumps(report,indent=2))

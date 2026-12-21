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
out=Path('phase-x-report');out.mkdir(exist_ok=True)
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
                        b.push(m)
                        legal=b.legal_moves.count()
                        check=int(b.is_check())
                        b.pop()
                        rows.append((legal,check,stats['complete_games'],tc,key,rr[i%2],rr[1-i%2],t[i-2],t[i-1],
                            d,d-statistics.mean(opts.values()),err,dt,i+1,len(opts),b.halfmove_clock,players.setdefault(tags['White' if i%2==0 else 'Black'].lower(),len(players)),players.setdefault(tags['Black' if i%2==0 else 'White'].lower(),len(players))))
        b.push(m)
month=os.environ['MONTH']
url=f'https://database.lichess.org/standard/lichess_db_standard_rated_2026-{month}.pgn.zst'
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
df=pd.DataFrame(rows,columns='legal check game control board rating other own opp difficulty excess error seconds ply nchoices halfmove mover rival'.split())
print(stats,flush=True)
assert stats['complete_games']>0 and stats['san_error']<max(2,.01*stats['capture_candidates'])
report=dict(url=url,bytes=size,sha256=ra.digest(path),counts=dict(stats),games=int(df.game.nunique()))
from itertools import combinations
from collections import defaultdict
from math import sqrt
def material(fen):
    pieces=fen.split()[0]
    return ''.join(sorted(i for i in pieces if i.isupper()))+'v'+''.join(sorted(i.upper() for i in pieces if i.islower()))
df['mat']=df.board.map(material)
df['safe']=np.rint(df.legal*(1-df.difficulty))
df['lost']=df.legal-df.safe
def match(x,keys):
    records=[]
    for _,a in x.groupby(keys):
        if len(a)<2 or a.rating.max()-a.rating.min()<200:continue
        for l,h in combinations(a.sort_values('rating').itertuples(),2):
            if h.rating-l.rating<200:continue
            ids=tuple(sorted([l.mover,l.rival,h.mover,h.rival]))
            if len(set(ids))<4 or h.game==l.game:continue
            records.append((ids,h.game,l.game,h.board,h.control,h.mat,h.halfmove,h.difficulty-l.difficulty,
                h.legal-l.legal,h.safe-l.safe,h.lost-l.lost,h.check-l.check,
                h.other-l.other,abs(np.log((h.own+1)/(l.own+1))),abs(np.log((h.opp+1)/(l.opp+1))),h.check+l.check))
    return pd.DataFrame(records,columns='ids gh gl board control mat halfmove d legal safe lost check rival_gap own_log opp_log checks'.split())
def summarize(label,b,keys):
    if not len(b):return
    w=1/b.groupby(keys).d.transform('size').to_numpy()
    groups=round(w.sum())
    w/=groups
    def avg(k):return float(w@b[k].to_numpy())
    h=avg('d')
    # Sum score products once if pairs share a player or a normalized board,
    # including cross-control board recurrence. Inclusion-exclusion on five keys.
    clusters=defaultdict(float)
    for players,position,score in zip(b.ids,b.board,w*(b.d-h)):
        ids=players+(position,)
        for k in range(1,6):
            for sub in combinations(ids,k):clusters[sub]+=score
    v=sum((1 if len(k)%2 else -1)*s*s for k,s in clusters.items())
    se=sqrt(v) if v>0 and groups>=30 else np.nan
    result.append(dict(spec=label,groups=groups,boards=b.board.nunique(),pairs=len(b),games=len(set(b.gh)|set(b.gl)),
        players=len(set().union(*b.ids)),difference=h,se=se,lower=h-1.96*se,upper=h+1.96*se,
        ties=int((b.d==0).sum()),larger=int((b.d>0).sum()),smaller=int((b.d<0).sum()),
        legal=avg('legal'),safe=avg('safe'),losing=avg('lost'),checks=avg('check'),opponent_gap=avg('rival_gap')))
result=[]
base=['board','control']
b=match(df,base)
summarize('primary',b,base)
if month=='11':
    assert len(b)==2389 and abs(result[0]['difference']+.023435445508566796)<1e-10
summarize('first',match(df.drop_duplicates('game'),base),base)
strict=base+['halfmove']
summarize('halfmove',match(df,strict),strict)
summarize('clock_factor2',b[(b.own_log<=np.log(2))&(b.opp_log<=np.log(2))],base)
summarize('opponent_within100',b[b.rival_gap.abs()<=100],base)
summarize('neither_checks',b[b.checks==0],base)
summarize('equal_legal_count',b[b.legal==0],base)
for key in ['mat','control']:
    for val,a in b.groupby(key):
        if a.board.nunique()>=5:
            summarize(key+'_'+val,a,base)
            summarize('omit_'+key+'_'+val,b[b[key]!=val],base)
pd.DataFrame(result).to_csv(out/'contrasts.csv',index=False)
print(result[0])
report['month']=month
(out/'summary.json').write_text(json.dumps(report,indent=2))

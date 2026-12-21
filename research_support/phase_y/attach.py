"""Attach temporary participant keys to the two existing sample designs."""
from pathlib import Path
for name in ['phase_s_position','phase_s_expanded']:
    d=Path('research_support')/name
    p=d/'sample.cpp'
    a=p.read_text().replace('string line,moves;', 'string line,moves,white,black;').replace('moves.clear();','moves.clear();white.clear();black.clear();')
    a=a.replace('g.tag(line);continue;',"""g.tag(line);
    if(line.rfind("[White ",0)==0) white=lower(line.substr(8,line.rfind('"')-8));
    if(line.rfind("[Black ",0)==0) black=lower(line.substr(8,line.rfind('"')-8));
    continue;""")
    a=a.replace("<<outcome<<'\\t'<<moves","<<outcome<<'\\t'<<white<<'\\t'<<black<<'\\t'<<moves")
    assert '<<white' in a
    p.write_text(a)
    p=d/'evaluate.py'
    a=p.read_text().replace("tc,r,g,n,y,moves=row.rstrip().split('\\t',5)","tc,r,g,n,y,who,other,moves=row.rstrip().split('\\t',7)")
    a=a.replace('    hist=collections.Counter()',"""    dest=open(os.environ['DEST']+'/private.csv','w')
    writer=csv.writer(dest)
    writer.writerow('tc,r,g,j,clk,p,tac,w,b,y,who,other'.split(','))
    with open(sys.argv[1]) as f:
        ids=[row.split('\\t',7)[5:7] for row in f]
    hist=collections.Counter()""")
    a=a.replace('for row in rec:hist[(t,r,g)+row]+=1',"""for row in rec:
                    hist[(t,r,g)+row]+=1
                    assert all(ids[idx]) and ids[idx][0]!=ids[idx][1]
                    writer.writerow([t,r,g,*row,*ids[idx]])""")
    p.write_text(a)
    p=d/'collect.sh'
    a=p.read_text().replace('work=$(mktemp -d)',"""work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir -p "$DEST" """)
    p.write_text(a)

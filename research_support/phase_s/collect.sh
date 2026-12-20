#!/usr/bin/env bash
set -euo pipefail
m=$1
work=$(mktemp -d)
mkdir -p reduced "$work/plan" "$work/original"
P=research_support/phase_s
case "$m" in
  nov) run=49701536198; date=2026.11; histsha=b30548367b9d3d663d811fab41374769b7bde2051ebb61d756d6b6fd93fe8bd6; digest=6e38c29d29932374257debcf3cf8aab1c19d4aa4f5cccb798a370b9771530774; raw=95146393;;
  oct) run=49744959442; date=2026.10; histsha=92f18ffbd83493c5c619f3ceef8e5d610578de41526141d6a2b65a52cea47442; digest=043906ebfade1bfeb7c00087590fac505370936c028525e4722e2dbd4986ae86; raw=95395628;;
  sep) run=49868527002; date=2026.09; histsha=3a4cc3410f67d19f6e3ec7f8ec0cbd5821535a014d41a0a2cc56244d9de37bf2; digest=1de8eb64fed443f4be310c779e8d60a13bcfc6e3b104bcb39a018eb056edec89; raw=89616462;;
  jan) run=50111522806; date=2026.01; histsha=87537935e348a11d657c87d3c119e302ffe18debed4e8b81fee5618769826183; digest=53388f5c5be7eb2c3ce4d5071d7453a35ada6cea4f965bc6118cf1edb05e40e5; raw=94604722;;
  *) exit 2;;
esac
gh run download "$run" --repo "$GITHUB_REPOSITORY" --name archive-plan --dir "$work/plan"
if [[ "$m" == jan ]]; then
 gh run download "$run" --repo "$GITHUB_REPOSITORY" --name phase-j-jan-50111522806-1 --dir "$work/original"
 gzip -dc "$work/original/provenance/extended_hist.csv.gz" > "$work/original/extended_hist.csv"
else
 gh run download "$run" --repo "$GITHUB_REPOSITORY" --name "replication-$run" --dir "$work/original"
fi
hist="$work/original/extended_hist.csv"
[[ "$(sha256sum "$hist" | cut -d' ' -f1)" == "$histsha" ]]

python - "$hist" <<'PY'
import sys,pandas as pd
d=pd.read_csv(sys.argv[1])
d=d[d.rating.between(800,2199)&d.gap.between(-100,99)&(d.plies>0)].copy()
d['r']=d.rating//200*200
t=(d.plies+1)//2
d['j']=0
d.loc[t.between(11,20),'j']=1
d.loc[t.between(41,50),'j']=4
d['out']=d.result.map({'1-0':0,'0-1':1,'1/2-1/2':2})
assert d.out.notna().all()
d['out']+=2*((d.cause=='clock')&(d.out!=2))
d.loc[d.result=='1/2-1/2','out']=4
d.groupby(['control','r','gap','j','out'])['count'].sum().to_csv('reduced/all.csv')
print('Pregame records',d['count'].sum())
PY
g++ -O3 -std=c++17 "$P/clock.cpp" -o "$work/clock"
export PYTHONPATH=src
python - "$work/plan/archive_plan.json" "$run" "$work" <<'PY'
from range_archive import *
p=read(Path(sys.argv[1])); check_plan(p)
for i in [0,1]:
 d=Path(sys.argv[3])/str(i)
 try:
  subprocess.run(["gh","run","download",sys.argv[2],"--repo",os.environ['GITHUB_REPOSITORY'],"--name",name(p,i),"--dir",str(d)],check=True)
 except subprocess.CalledProcessError:
  download(p,i,d)
 f=verify(p,i,d)
 with open('reduced/prefix.sha256','a') as h:print(i,digest(f),file=h)
PY
# zstandard streaming reader permits a verified, intentionally partial last frame.
python -m pip install -q zstandard
python -c "import sys,zstandard,shutil;shutil.copyfileobj(zstandard.ZstdDecompressor(max_window_size=2147483648).stream_reader(sys.stdin.buffer,read_across_frames=True),sys.stdout.buffer)" < <(cat "$work/0/chunk.zstpart" "$work/1/chunk.zstpart") | "$work/clock"
git rev-parse HEAD > reduced/revision.txt

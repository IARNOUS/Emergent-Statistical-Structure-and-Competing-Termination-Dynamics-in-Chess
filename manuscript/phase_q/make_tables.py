"""Derive reporting tables from checked aggregate outputs, without target fitting."""
import csv,sys,gzip,json,hashlib
from pathlib import Path
from collections import defaultdict
from statistics import mean

src=Path(sys.argv[1])
out=Path(sys.argv[2])
def read(p):
    with p.open() as f:return list(csv.DictReader(f))
def esc(x):
    return str(x).replace("_",r"\_").replace("%",r"\%")
def number(v,d=5):
    return "--" if v in ("",None,"nan") else f"{float(v):.{d}f}"
def table(title,cols,rows,small=False):
    assert all(len(r)==len(cols) for r in rows)
    spec="l"+"r"*(len(cols)-1)
    # use floating tables for compact sections; clear after each table to avoid pileups
    return "\n".join([r"\begin{table}[htbp]\centering",r"\caption{"+title+"}",r"\small" if small else "",r"\begin{tabular}{"+spec+"}",r"\toprule"," & ".join(cols)+r"\\",r"\midrule",*[" & ".join(map(esc,r))+r"\\" for r in rows],r"\bottomrule",r"\end{tabular}",r"\end{table}",r"\clearpage",""])
ctrls=["60+0","180+0","180+2","300+0","600+0","600+5"]
models=["anchor_only","scalar_linear","local_scalar_linear","scalar_quadratic","stage_linear","stage_quadratic","nov_lookup"]
names=["Control","Anchor","Shared","Local","Scalar Q.","Stage L.","Stage Q.","Lookup"]
r=json.loads((src/"phase_p_receipt.json").read_text())
assert r["joint_gate"] and r["joint_reporting_ready"] and not r["target_refitting"]
A=[]
counts=read(src/"provenance/counts.csv")
A.append(table("Raw sequential parser filter counts; 3+0-specific stages are not general cohort counts.",["Stage","Games"],[[x["stage"],f'{int(x["count"]):,}'] for x in counts]))
# The board support count is computed on GitHub from the verified aggregate histogram.
N=0;B=0;score_count=0
with gzip.open(src/"provenance/extended_hist.csv.gz","rt",newline="") as f:
    for row in csv.DictReader(f):
        rating=int(row["rating"]);gap=int(row["gap"]);plies=int(row["plies"]);n=int(row["count"])
        if row["control"] in ctrls and 600<=rating<2200 and -100<=gap<100 and plies>0:
            N+=n
            if 6<=(plies+1)//2<=55 and row["cause"] in ("checkmate","normal_decisive_nonmate"):
                B+=n
                if rating//200*200!=1600:score_count+=n
A.append(r"\noindent Board-odds pregame denominator contains "+f"{N:,}"+r" games on all 480 strata. Board-decisive endings in the ten scored windows comprise "+f"{B:,}"+r" games including the anchor; "+f"{score_count:,}"+r" are in the 42 non-anchor groups. These are raw counts before equal-gap standardization.\par")
raw=read(src/"board/board_scores.csv")
assert len(raw)==294
for metric in ["tv","kl"]:
    grouped=defaultdict(list)
    for x in raw:grouped[x["control"],x["model"]].append(float(x[metric]))
    vals=[[c]+[number(mean(grouped[c,m])) for m in models] for c in ctrls]
    vals.append(["Mean"]+[number(mean(v for c in ctrls for v in grouped[c,m])) for m in models])
    A.append(table("Holdout board-odds "+metric.upper()+" for all seven frozen models.",names,vals,True))
coef=read(Path("coefficients.csv"))
A.append(table("November-fitted local and leave-control-out scalar coefficients.",["Control","Local beta","Shared beta","Local odds","Shared odds"],[[x["control"]]+[number(x[k]) for k in ("beta_local","beta_shared","multiplier_local","multiplier_shared")] for x in coef]))
gr=read(src/"gradient/dyadic_gradient_intervals.csv")
A.append(table("All holdout channel gradients and marginal 97.5 percent dyadic intervals. Pooled rows form the locked interval family.",["Control","Channel","Gradient","Lower","Upper","Dyadic SE","IID SE"],[[x["control"].replace("pooled_equal_control","Pooled"),x["cause"].replace("_decisive","").replace("_win","")]+[number(x[k],6) for k in ("gradient","lower_97_5","upper_97_5","dyadic_se","iid_se")] for x in gr],True))
s=read(src/"sensitivity/response_sensitivity_summary.csv")
assert len(s)==30
for pairing in ["ceil","floor"]:
    A.append(table("Fixed sensitivity summary: "+pairing+" pairing. Six possible controls per row; n is the number with complete support. Median, minimum and maximum are descriptive gradients.",["Window","Cause","n","Pos.","Neg.","Median","Min.","Max."],[[x["spec"],x["cause"],x["n"],x["positive"],x["negative"]]+[number(x[k],6) for k in ("median","min","max")] for x in s if x["pairing"]==pairing],True))
d=read(src/"sensitivity/gradient_deviations.csv");assert len(d)==48
D={(x["control"],x["cause"],x["development_month"]):x["difference"] for x in d}
A.append(table("Gradient deviations: holdout minus each development archive; no cross-month inference.",["Control","Channel","Jan.","Sep.","Oct.","Nov."],[[c,k.replace("_decisive","").replace("_win","")]+[number(D[c,k,m],6) for m in ["jan","sep","oct","nov"]] for c in ctrls for k in ["board_decisive","clock_win"]],True))
halves=read(src/"gradient/player_half_betas.csv")
A.append(table("Disjoint-player-half diagnostic. Same-half games only; slopes fitted separately for description, not used as target predictions.",["Control","Half","Local beta","Local odds","Shared beta","Shared odds"],[[x["control"],x["half"]]+[number(x[k]) for k in ("beta_local","multiplier_local","beta_shared","multiplier_shared")] for x in halves],True))
out.write_text("\n".join(A))

"""Publication-quality figures for the V14 manuscript, generated from the frozen
confirmatory data. Exports vector PDF + SVG alongside PNG (M09). Figure 2 corrected
to separate OBSERVED packet ordering from INFERRED transaction semantics (M02).
Uncertainty (IQR bands / Wilson CIs) added where applicable (M09)."""
import json, collections, statistics as st, math, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
from scipy import stats as sstats

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.titlesize": 11, "axes.labelsize": 10,
    "xtick.labelsize": 9, "ytick.labelsize": 9, "legend.fontsize": 9, "figure.dpi": 300,
    "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
    "grid.alpha": 0.25, "grid.linewidth": 0.6, "axes.axisbelow": True})
OK = {"blue":"#0072B2","orange":"#E69F00","green":"#009E73","vermillion":"#D55E00",
      "purple":"#CC79A7","sky":"#56B4E9","yellow":"#F0E442","black":"#111111","grey":"#888888"}
BASE="/home/claude/v14/EviGuard_V14"
RES=f"{BASE}/results/results.jsonl"; U2=f"{BASE}/results_u2/results.jsonl"; TCP=f"{BASE}/results_tcp/results_tcp.jsonl"
OUT="/home/claude/v14/figs"
def load(p): return [json.loads(l) for l in open(p) if l.strip() and '_error' not in l]
def grp(R):
    d=collections.defaultdict(list)
    for r in R: d[(r['_exp'],tuple(sorted(r['_cond'].items())))].append(r)
    return d
H1=load(RES); H2=load(U2); b1=grp(H1); b2=grp(H2)
def wilson(k,n,a=0.05):
    if n==0: return (0.0,1.0)
    z=sstats.norm.ppf(1-a/2); p=k/n; d=1+z*z/n
    c=(p+z*z/(2*n))/d; h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return max(0,c-h),min(1,c+h)
def save(fig,name):
    for ext in ("png","pdf","svg"):
        fig.savefig(f"{OUT}/{name}.{ext}",bbox_inches="tight")
    plt.close(fig)

PLAT_LABEL={"tc":"eBPF/tc","xdp":"eBPF/XDP","nftlib":"nftables\n(lib)","ipset":"ipset","ipt":"iptables\n-legacy","nftcli":"nftables\n(CLI)"}
ORDER=["tc","xdp","nftlib","ipset","ipt","nftcli"]
def p1cut(by):
    out={}
    for k,v in by.items():
        if k[0]!='P1': continue
        pl=dict(k[1])['platform']; cut=[x['first_drop_minus_call_ms'] for x in v if x['first_drop_minus_call_ms'] is not None]
        q=np.percentile(cut,[25,50,75]); out[pl]=(q[1],q[0],q[2])
    return out
def p1call(by):
    out={}
    for k,v in by.items():
        if k[0]!='P1': continue
        pl=dict(k[1])['platform']; out[pl]=np.median([x['call_ms'] for x in v])
    return out

# ---------- Fig 1: testbed topology ----------
fig,ax=plt.subplots(figsize=(6.6,2.5)); ax.axis("off"); ax.set_xlim(0,10); ax.set_ylim(0,3)
def box(x,y,w,h,label,color):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.02,rounding_size=0.08",
                 linewidth=1.3,edgecolor=OK["black"],facecolor=color,alpha=0.9))
    ax.text(x+w/2,y+h/2,label,ha="center",va="center",fontsize=9.5)
box(0.3,1.1,2.0,0.9,"Client\nnamespace",OK["sky"])
box(4.0,1.1,2.0,0.9,"Gateway namespace\n(enforcement point)",OK["yellow"])
box(7.7,1.1,2.0,0.9,"Server\nnamespace",OK["green"])
for x0,x1 in [(2.3,4.0),(6.0,7.7)]:
    ax.add_patch(FancyArrowPatch((x0,1.75),(x1,1.75),arrowstyle="-|>",mutation_scale=13,lw=1.4,color=OK["black"]))
    ax.add_patch(FancyArrowPatch((x1,1.35),(x0,1.35),arrowstyle="-|>",mutation_scale=13,lw=1.0,color=OK["grey"]))
ax.text(3.15,2.0,"probes",ha="center",fontsize=8.5); ax.text(6.85,2.0,"forward",ha="center",fontsize=8.5)
ax.text(5.0,0.78,"XDP ingress + tc egress observers (bpf_ktime_get_ns)",ha="center",fontsize=8,style="italic",color=OK["vermillion"])
ax.text(5.0,2.72,"sequence-numbered packets, CLOCK_MONOTONIC send timestamps",ha="center",fontsize=8,style="italic")
plt.tight_layout(); save(fig,"fig1_topology")

# ---------- Fig 2: timing schematic, OBSERVED events + NOT-timestamped commit (F02) ----------
fig,ax=plt.subplots(figsize=(6.8,2.9)); ax.axis("off"); ax.set_xlim(0,10); ax.set_ylim(0,3.1)
# kernel commit region: not timestamped, ordering vs return NOT asserted (no specific ACK event)
ax.add_patch(Rectangle((4.2,0.52),3.4,0.6,facecolor=OK["orange"],alpha=0.10,edgecolor=OK["orange"],lw=1.0,ls="--"))
ax.text(5.9,0.33,"kernel commit — not timestamped\n(ordering vs. return not asserted)",ha="center",va="top",fontsize=7.4,color=OK["orange"])
ax.add_patch(FancyArrowPatch((0.5,0.72),(9.6,0.72),arrowstyle="-|>",mutation_scale=14,lw=1.5,color=OK["black"]))
ax.text(9.6,0.46,"time",fontsize=9)
# observed, timestamped events (solid)
for x,lab in [(1.3,"revocation\ncall start"),(7.4,"command return")]:
    ax.plot([x,x],[0.52,0.92],color=OK["blue"],lw=2.6); ax.text(x,1.20,lab+"\n(observed)",ha="center",va="bottom",fontsize=8.0,color=OK["black"])
# first observed drop: uncertainty bar straddling the return (can fall before OR after it)
ax.annotate("",xy=(8.5,0.72),xytext=(6.3,0.72),arrowprops=dict(arrowstyle="<->",color=OK["vermillion"],lw=1.6))
ax.plot([7.4],[0.72],marker="o",ms=7,color=OK["vermillion"],zorder=5)
ax.text(7.4,1.72,"first observed drop\n(may precede OR follow the return;\nwithin one ingress gap, median 0.10 ms)",
        ha="center",va="bottom",fontsize=7.4,color=OK["vermillion"])
# measured fact band (denominator = trials)
ax.annotate("",xy=(7.4,2.52),xytext=(1.3,2.52),arrowprops=dict(arrowstyle="<->",color=OK["green"],lw=1.3))
ax.text(4.35,2.60,"MEASURED: 0/100 trials forwarded any packet after command return (each of 6 synchronous filters)",
        ha="center",fontsize=7.7,color=OK["green"])
ax.text(4.35,3.02,"NOT claimed: that the first drop precedes the return, or that the data-plane commit is atomic with it.",
        ha="center",fontsize=7.3,style="italic",color=OK["grey"])
plt.tight_layout(); save(fig,"fig2_timing_model")

# ---------- Fig 3: P1 cutover, both hosts (median, IQR) ----------
c1=p1cut(b1); c2=p1cut(b2)
fig,ax=plt.subplots(figsize=(6.6,3.4)); x=np.arange(len(ORDER)); w=0.38
for i,(cc,host,col) in enumerate([(c1,"H-W1 (2 vCPU, k6.18)",OK["blue"]),(c2,"H-W2 (4 vCPU, k7.0)",OK["orange"])]):
    med=[cc[p][0] for p in ORDER]; lo=[cc[p][0]-cc[p][1] for p in ORDER]; hi=[cc[p][2]-cc[p][0] for p in ORDER]
    ax.bar(x+(i-0.5)*w,med,w,yerr=[lo,hi],capsize=3,label=host,color=col,edgecolor=OK["black"],linewidth=0.6,error_kw=dict(lw=0.9))
ax.set_yscale("log"); ax.set_ylabel("Cutover: first-drop − call start (ms, log)"); ax.set_xticks(x)
ax.set_xticklabels([PLAT_LABEL[p] for p in ORDER]); ax.legend(frameon=False,title="host")
ax.set_title("Observed revocation cutover by filter (median, IQR whiskers)")
plt.tight_layout(); save(fig,"fig3_p1_cutover")

# ---------- Fig 4: P2 scaling with per-point IQR bands ----------
latmed=collections.defaultdict(dict); latiqr=collections.defaultdict(dict)
for k,v in b1.items():
    if k[0]!='P2': continue
    c=dict(k[1]); vals=[x['call_ms'] for x in v]
    latmed[c['platform']][c['size']]=np.median(vals)
    latiqr[c['platform']][c['size']]=(np.percentile(vals,25),np.percentile(vals,75))
fig,ax=plt.subplots(figsize=(6.6,3.8))
style={"ipt":("iptables-legacy",OK["vermillion"],"o","-"),"nftlib":("nftables (lib)",OK["blue"],"s","-"),
       "ipset":("ipset",OK["green"],"^","--"),"tc":("eBPF/tc",OK["purple"],"D","--")}
for pl,(lab,col,mk,ls) in style.items():
    szs=sorted(latmed[pl]); mids=[latmed[pl][s] for s in szs]
    los=[latmed[pl][s]-latiqr[pl][s][0] for s in szs]; his=[latiqr[pl][s][1]-latmed[pl][s] for s in szs]
    ax.errorbar(szs,mids,yerr=[los,his],marker=mk,ls=ls,color=col,label=lab,lw=1.8,ms=7,capsize=3,elinewidth=0.8)
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("Allowlist size (entries)"); ax.set_ylabel("Revocation latency (ms, log; median + IQR)")
ax.set_xticks([10,1000,10000]); ax.set_xticklabels(["10","1,000","10,000"]); ax.legend(frameon=False)
ax.set_title("Update-cost scaling: revocation latency vs. allowlist size")
plt.tight_layout(); save(fig,"fig4_p2_scaling")

# ---------- Fig 5: P3 retention UDP+TCP with Wilson CIs ----------
T=load(TCP); tb=collections.defaultdict(list)
for r in T: tb[(r['platform'],r['order'])].append(r['retained'])
p3=collections.defaultdict(dict)
for k,v in b1.items():
    if k[0]!='P3': continue
    c=dict(k[1]); p3[(c['platform'],c['order'])]['udp']=(sum(x['retained'] for x in v),len(v))
for (plat,order),lst in tb.items():
    p3[(plat,order)]['tcp']=(sum(lst),len(lst))
orders=["est_first","src_first","stateless"]; olab=["established-\nfirst","source-\nfirst","stateless"]
fig,axes=plt.subplots(1,2,figsize=(6.8,3.3),sharey=True)
for ax,(plat,title) in zip(axes,[("nft","nftables"),("ipt","iptables-legacy")]):
    x=np.arange(3); w=0.38
    for j,(tr,col) in enumerate([("udp",OK["blue"]),("tcp",OK["orange"])]):
        props=[]; los=[]; his=[]
        for o in orders:
            k,n=p3[(plat,o)].get(tr,(0,20)); p=k/n; lo,hi=wilson(k,n)
            props.append(p*100); los.append(max(0,(p-lo)*100)); his.append(max(0,(hi-p)*100))
        ax.bar(x+(j-0.5)*w,props,w,yerr=[los,his],capsize=3,label=tr.upper(),
               color=col,edgecolor=OK["black"],linewidth=0.6,error_kw=dict(lw=0.8))
    ax.set_xticks(x); ax.set_xticklabels(olab); ax.set_title(title); ax.set_ylim(0,112)
axes[0].set_ylabel("Revoked flow retained (%)\n(Wilson 95%)"); axes[0].legend(frameon=False,title="transport")
fig.suptitle("Stateful retention by rule ordering and transport (20 trials/cell)",y=1.02)
plt.tight_layout(); save(fig,"fig5_p3_retention")

# ---------- Fig 6: A1 reliability with Wilson CIs ----------
def a1counts(by):
    out={}
    for k,v in by.items():
        if k[0]!='A1': continue
        c=dict(k[1]); out[(c['platform'],c['proc'],c['rate'])]=(sum(x['retained'] for x in v),len(v))
    return out
a1h1=a1counts(b1); a1h2=a1counts(b2); rates=[100,1000,10000]
fig,axes=plt.subplots(1,2,figsize=(6.8,3.4),sharey=True)
for ax,(plat,title) in zip(axes,[("nft","nftables"),("ipt","iptables-legacy")]):
    x=np.arange(3); w=0.26
    series=[("flush",a1h1,"flush, H-W1",OK["sky"]),("flush",a1h2,"flush, H-W2",OK["vermillion"]),("drop_flush",a1h1,"drop-then-flush",OK["green"])]
    for i,(proc,src,lab,col) in enumerate(series):
        props=[]; los=[]; his=[]
        for r in rates:
            k,n=src.get((plat,proc,r),(0,50)); p=k/n; lo,hi=wilson(k,n)
            props.append(p*100); los.append(max(0,(p-lo)*100)); his.append(max(0,(hi-p)*100))
        ax.bar(x+(i-1)*w,props,w,yerr=[los,his],capsize=2,label=lab,color=col,edgecolor=OK["black"],linewidth=0.6,error_kw=dict(lw=0.7))
    ax.set_xticks(x); ax.set_xticklabels(["100","1,000","10,000"]); ax.set_xlabel("Reply rate (pkt/s)"); ax.set_title(title); ax.set_ylim(0,36)
axes[0].set_ylabel("Revoked traffic leaked\n(% of trials, Wilson 95%)"); axes[0].legend(frameon=False,loc="upper left")
fig.suptitle("Revocation reliability: conntrack flush leaks under load; drop-then-flush does not",y=1.02)
plt.tight_layout(); save(fig,"fig6_a1_reliability")

print("figures written:", sorted(f for f in os.listdir(OUT) if f.endswith(('.png','.pdf','.svg'))))

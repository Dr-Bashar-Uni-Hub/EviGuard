"""Frozen V14 analysis: applies the pre-registered statistics to results.jsonl."""
import json, collections, math, statistics as st, random
R=[json.loads(l) for l in open('/home/claude/v14/EviGuard_V14/results/results.jsonl') if '_error' not in l]
by=collections.defaultdict(list)
for r in R: by[(r['_exp'], tuple(sorted(r['_cond'].items())))].append(r)
def wilson(k,n,z=1.96):
    if n==0: return (0,0)
    p=k/n; d=1+z*z/n; c=p+z*z/(2*n); h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))
    return ((c-h)/d,(c+h)/d)
def cp_upper(k,n):  # Clopper-Pearson 97.5% upper for k successes
    if k==n: return 1.0
    from scipy.stats import beta
    return beta.ppf(0.975,k+1,n-k)
def iqr(x): x=sorted(x); n=len(x); return (x[n//4], x[n//2], x[(3*n)//4])
print("### P1 enforcement ordering (H-P1)")
for k,v in by.items():
    if k[0]!='P1': continue
    pl=dict(k[1])['platform']; n=len(v); afr=sum(x['accepts_after_return'] for x in v)
    mono=sum(x['monotone'] for x in v); cut=[x['first_drop_minus_call_ms'] for x in v if x['first_drop_minus_call_ms'] is not None]
    q=iqr(cut); ub=cp_upper(afr,n)
    print(f"  {pl:7s} fwd_after_return={afr}/{n} (95% CI 0-{ub*100:.1f}%) monotone={mono}/{n} cutover_ms med={q[1]:.3f} IQR[{q[0]:.3f},{q[2]:.3f}]")
print("### P2 update-call latency median (ms) by size (H-P2 differential scaling)")
lat=collections.defaultdict(dict)
for k,v in by.items():
    if k[0]!='P2': continue
    c=dict(k[1]); lat[c['platform']][c['size']]=[x['call_ms'] for x in v]
import numpy as np
for pl,sz in lat.items():
    meds={s:st.median(sz[s]) for s in sorted(sz)}
    xs=np.log10(sorted(sz)); ys=[meds[s] for s in sorted(sz)]
    slope=np.polyfit(xs,ys,1)[0]
    print(f"  {pl:7s} "+" ".join(f"sz{s}={meds[s]:.3f}" for s in sorted(sz))+f"  slope={slope:.3f} ms/decade")
print("### P2c concurrency (1 vs 32)")
for k,v in by.items():
    if k[0]!='P2c': continue
    c=dict(k[1]); print(f"  {c['platform']:7s} n_revoke={c['n_revoke']:2d} call_med={st.median([x['call_ms'] for x in v]):.3f}")
print("### P3 UDP retention (H-P3)")
for k,v in sorted(by.items()):
    if k[0]!='P3': continue
    c=dict(k[1]); ret=sum(x['retained'] for x in v); n=len(v); lo,hi=wilson(ret,n)
    cut=[x['first_drop_after_start_ms'] for x in v if x['first_drop_after_start_ms'] is not None]
    cm=f" cutover_med={st.median(cut):.2f}ms" if cut else ""
    print(f"  {c['platform']:4s} {c['order']:10s} retained={ret}/{n} (Wilson {lo*100:.0f}-{hi*100:.0f}%){cm}")
print("### A1 flush-race retention (secondary)")
for k,v in sorted(by.items()):
    if k[0]!='A1': continue
    c=dict(k[1]); ret=sum(x['retained'] for x in v); n=len(v); lo,hi=wilson(ret,n)
    print(f"  {c['platform']:4s} {c['proc']:10s} {c['rate']:5d}pps retained={ret}/{n} (Wilson {lo*100:.0f}-{hi*100:.0f}%)")
print("### A1k keep-alive retention")
for k,v in by.items():
    if k[0]!='A1k': continue
    c=dict(k[1]); ret=sum(x['retained'] for x in v); n=len(v); lo,hi=wilson(ret,n)
    print(f"  {c['platform']:4s} retained={ret}/{n} (Wilson {lo*100:.0f}-{hi*100:.0f}%)")

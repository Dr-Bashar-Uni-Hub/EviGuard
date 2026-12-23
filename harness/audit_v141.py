#!/usr/bin/env python3
"""V14.1 record audit: F04 ingress gaps, F05 A1 endpoint (retained vs transient),
F07 reconciliation, F08 Table-2 recompute. Reads archived records only."""
import json, struct, os, glob, collections
import numpy as np
BASE="/home/claude/v14/EviGuard_V14"
def rows(p): return [json.loads(l) for l in open(p) if l.strip()]
MAIN=rows(f"{BASE}/results/results.jsonl"); U2=rows(f"{BASE}/results_u2/results.jsonl")
CLIENT=struct.unpack("<I", bytes([10,9,0,2]))[0]

print("="*70); print("F05 — A1/A1k endpoint: retained (persistent) vs transient forwards")
print("="*70)
def a1_endpoint(data,label):
    cells=collections.defaultdict(lambda: dict(n=0,retained=0,any_transient=0,sum_fwd=0,max_fwd=0))
    for d in data:
        if d.get('_exp')!='A1': continue
        c=d['_cond']; key=(c['platform'],c['proc'],c['rate'])
        e=cells[key]; e['n']+=1
        e['retained']+= 1 if d['retained'] else 0
        f=d.get('forwarded_after_procedure',0)
        e['any_transient']+= 1 if f>0 else 0
        e['sum_fwd']+=f; e['max_fwd']=max(e['max_fwd'],f)
    print(f"\n[{label}]  cell = platform|proc|rate :  retained/n | trials_with_any_transient/n | total_transient_pkts | max_in_a_trial")
    for key in sorted(cells):
        e=cells[key]
        print(f"  {'|'.join(map(str,key)):28} {e['retained']:2}/{e['n']:<3} | {e['any_transient']:2}/{e['n']:<3} | {e['sum_fwd']:5} | {e['max_fwd']}")
    return cells
cw1=a1_endpoint(MAIN,"H-W1"); cw2=a1_endpoint(U2,"H-W2")
# Focus: drop_flush transient totals
print("\nDROP-THEN-FLUSH summary (does 0 retained == 0 transient packets?):")
for label,cells in [("H-W1",cw1),("H-W2",cw2)]:
    tot_ret=sum(e['retained'] for k,e in cells.items() if k[1]=='drop_flush')
    tot_tr=sum(e['sum_fwd'] for k,e in cells.items() if k[1]=='drop_flush')
    tot_any=sum(e['any_transient'] for k,e in cells.items() if k[1]=='drop_flush')
    n=sum(e['n'] for k,e in cells.items() if k[1]=='drop_flush')
    print(f"  {label}: drop_flush over {n} trials -> retained={tot_ret}, trials_with_any_transient_fwd={tot_any}, total_transient_pkts={tot_tr}")
print("\nFLUSH-ONLY summary (persistent retention vs transient leakage):")
for label,cells in [("H-W1",cw1),("H-W2",cw2)]:
    for rate in (100,1000,10000):
        for plat in ('ipt','nft'):
            e=cells.get((plat,'flush',rate))
            if e: print(f"  {label} {plat} flush @{rate}: retained={e['retained']}/{e['n']}, any_transient={e['any_transient']}/{e['n']}, total_pkts={e['sum_fwd']}, max={e['max_fwd']}")

# A1k keepalive endpoint
print("\nA1k keep-alive: retained + transient")
for data,label in [(MAIN,"H-W1"),(U2,"H-W2")]:
    kk=collections.defaultdict(lambda: dict(n=0,ret=0,fwd=0))
    for d in data:
        if d.get('_exp')!='A1k': continue
        e=kk[d['_cond']['platform']]; e['n']+=1; e['ret']+=1 if d['retained'] else 0; e['fwd']+=d.get('forwarded_after_procedure',0)
    for p,e in sorted(kk.items()): print(f"  {label} {p}: retained {e['ret']}/{e['n']}, total_forwarded_after {e['fwd']}")

print("\n"+"="*70); print("F07 — observer usage & validation reconciliation")
print("="*70)
def inv(data):
    c=collections.Counter(d['_exp'] for d in data); return dict(c)
print("H-W1 by exp:", inv(MAIN)); print("H-W2 by exp:", inv(U2))
obs_integrity = sum(1 for d in MAIN if d['_exp'] in('P1','P2','P2c')) + sum(1 for d in U2 if d['_exp'] in('P1','P2','P2c'))
stateful = sum(1 for d in MAIN if d['_exp'] in('P3','A1','A1k')) + sum(1 for d in U2 if d['_exp'] in('P3','A1','A1k'))
print(f"all trials use the eBPF observer (rec.bin). integrity-checked (P1/P2/P2c)={obs_integrity}; stateful-endpoint (P3/A1/A1k)={stateful}; sum={obs_integrity+stateful}")

print("\n"+"="*70); print("F04 — actual ingress inter-arrival gaps from rec.bin (point=0)")
print("="*70)
def gaps_for_platform(plat, ntrials=40):
    base=f"{BASE}/results/raw/P1_platform{plat}"
    dirs=sorted(glob.glob(f"{base}/{plat}_*"))[:ntrials]
    allgaps=[]
    for dd in dirs:
        rb=os.path.join(dd,'rec.bin')
        if not os.path.exists(rb): continue
        data=open(rb,'rb').read(); ing=[]
        for off in range(0,len(data),24):
            ts,seq,sa,pt,vd,_=struct.unpack_from("<QIIBBH",data,off)
            if sa==CLIENT and pt==0: ing.append(ts)
        ing.sort()
        g=np.diff(np.array(ing,dtype=np.int64))
        allgaps.append(g)
    if not allgaps: return None
    G=np.concatenate(allgaps)/1e6  # ms
    return G
summary={}
for plat in ['tc','xdp','nftlib','ipset','ipt','nftcli']:
    G=gaps_for_platform(plat)
    if G is None: continue
    summary[plat]=dict(n=int(G.size), median=float(np.median(G)), p95=float(np.percentile(G,95)),
                       p99=float(np.percentile(G,99)), p999=float(np.percentile(G,99.9)), max=float(G.max()))
    s=summary[plat]
    print(f"  {plat:7} gaps={s['n']:7} median={s['median']:.4f} p95={s['p95']:.4f} p99={s['p99']:.4f} p99.9={s['p999']:.4f} max={s['max']:.3f} ms")
allmed=np.median([summary[p]['median'] for p in summary])
print(f"\n  Pooled median gap ~{allmed:.4f} ms; the nominal send interval is 0.1 ms. Max gaps show the tail (scheduling).")
json.dump(summary, open('/home/claude/v14/gaps_summary.json','w'), indent=2)

print("\n"+"="*70); print("F08 — Table 2 cutover recompute (reconcile with Supplement S1)")
print("="*70)
import numpy as np
cut=collections.defaultdict(list)
for d in MAIN:
    if d['_exp']=='P1': cut[d['platform']].append(d['first_drop_minus_call_ms'])
for p in ['tc','xdp','nftlib','ipset','ipt','nftcli']:
    a=np.array(cut[p]); print(f"  {p:7} median={np.median(a):.3f} IQR[{np.percentile(a,25):.3f},{np.percentile(a,75):.3f}]")

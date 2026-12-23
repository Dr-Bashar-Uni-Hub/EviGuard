#!/usr/bin/env python3
"""V14 confirmatory statistics, computed from frozen raw data.
Follows PROTOCOL_V14_frozen.md: Clopper-Pearson for H-P1, LS slope + bootstrap CI
for H-P2, TOST equivalence (ipset vs eBPF), Wilson for H-P3/A1, Holm-Bonferroni
within each family. Seed 2026, 20000 bootstrap resamples (protocol V14-F05)."""
import json, math, collections
import numpy as np
from scipy import stats

RNG_SEED = 2026
NBOOT = 20000

def rows(p):
    return [json.loads(l) for l in open(p) if l.strip()]

MAIN = rows('EviGuard_V14/results/results.jsonl')     # H-W1
U2   = rows('EviGuard_V14/results_u2/results.jsonl')   # H-W2
TCP  = rows('EviGuard_V14/results_tcp/results_tcp.jsonl')

def sel(data, exp):
    return [d for d in data if d.get('_exp') == exp]

def clopper_pearson(k, n, alpha=0.05):
    lo = 0.0 if k == 0 else stats.beta.ppf(alpha/2, k, n-k+1)
    hi = 1.0 if k == n else stats.beta.ppf(1-alpha/2, k+1, n-k)
    return lo, hi

def wilson(k, n, alpha=0.05):
    if n == 0: return (0.0, 1.0)
    z = stats.norm.ppf(1-alpha/2); p = k/n
    d = 1 + z*z/n
    c = (p + z*z/(2*n))/d
    h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))/d
    return max(0.0, c-h), min(1.0, c+h)

def med_iqr(x):
    x = np.asarray(x, float)
    return float(np.median(x)), float(np.percentile(x,25)), float(np.percentile(x,75))

def holm(pvals_named):
    # pvals_named: list of (name, p). Returns dict name-> (p, p_adj, reject@0.05)
    m = len(pvals_named)
    order = sorted(range(m), key=lambda i: pvals_named[i][1])
    adj = [None]*m
    running = 0.0
    for rank, idx in enumerate(order):
        a = (m - rank) * pvals_named[idx][1]
        running = max(running, a)
        adj[idx] = min(1.0, running)
    return {pvals_named[i][0]: [float(pvals_named[i][1]), float(adj[i]), bool(adj[i] < 0.05)] for i in range(m)}

out = {}

# ---------- H-P1 enforcement ordering ----------
PLAT_ORDER = ['tc','xdp','nftlib','ipset','ipt','nftcli']
PLAT_NAME = {'tc':'eBPF/tc','xdp':'eBPF/XDP','nftlib':'nftables (libnftables)',
             'ipset':'ipset','ipt':'iptables-legacy','nftcli':'nftables (nft CLI)'}
def p1_block(data, host):
    res = {}
    famp = []
    for plat in PLAT_ORDER:
        r = [d for d in sel(data,'P1') if d['platform']==plat]
        n = len(r)
        k = sum(1 for d in r if d.get('accepts_after_return',0) > 0)  # trials with >=1 post-return forward
        lo,hi = clopper_pearson(k,n)
        # one-sided exact binomial H0: p>=0.01 vs H1: p<0.01
        # p-value = P(X <= k | p=0.01)
        pval = stats.binom.cdf(k, n, 0.01)
        cut = [d['first_drop_minus_call_ms'] for d in r]
        call = [d['call_ms'] for d in r]
        cm,cl,ch = med_iqr(cut); lm,ll,lh = med_iqr(call)
        res[plat] = dict(name=PLAT_NAME[plat], n=n, post_return_trials=k,
                         prop=k/n, ci95=[lo,hi], ci_upper_pct=hi*100,
                         exact_binom_p=pval,
                         cutover_ms=[cm,cl,ch], call_ms=[lm,ll,lh],
                         total_post_return_pkts=sum(d.get('accepts_after_return',0) for d in r))
        famp.append((f'{host}:{plat}', pval))
    return res, famp

p1_w1, fam_w1 = p1_block(MAIN,'H-W1')
p1_w2, fam_w2 = p1_block(U2,'H-W2')
# Family A Holm (6 synchronous platforms; OVS not run -> deviation). Use H-W1 as primary.
out['H-P1'] = dict(H_W1=p1_w1, H_W2=p1_w2,
                   family_A_holm_HW1=holm(fam_w1),
                   note='OVS (7th platform) not run; Family A has 6 tests, see deviation M01.')

# ---------- H-P2 update-cost scaling ----------
SIZES = [10,1000,10000]
LOGS = np.log10(SIZES)
P2PLAT = ['ipt','nftlib','ipset','tc']
P2NAME = {'ipt':'iptables-legacy','nftlib':'nftables (libnftables)','ipset':'ipset','tc':'eBPF/tc'}
def p2_trials(plat):
    by = {s: [d['call_ms'] for d in sel(MAIN,'P2') if d['platform']==plat and d['_cond']['size']==s] for s in SIZES}
    return by
def ls_slope(medians):
    # slope of median vs log10(size)
    x = LOGS; y = np.asarray(medians)
    b = np.polyfit(x, y, 1)[0]
    return float(b)
def p2_point(plat):
    by = p2_trials(plat)
    meds = [np.median(by[s]) for s in SIZES]
    return meds, ls_slope(meds), by
rng = np.random.default_rng(RNG_SEED)
def boot_slope_samples(by):
    # trial-level resample within each size, recompute median then slope
    samples = np.empty(NBOOT)
    arrs = [np.asarray(by[s],float) for s in SIZES]
    for i in range(NBOOT):
        meds = [np.median(rng.choice(a, size=len(a), replace=True)) for a in arrs]
        samples[i] = ls_slope(meds)
    return samples
p2 = {}
boot = {}
for plat in P2PLAT:
    meds, slope, by = p2_point(plat)
    bs = boot_slope_samples(by)
    boot[plat] = bs
    ci = np.percentile(bs,[2.5,97.5])
    p2[plat] = dict(name=P2NAME[plat], medians_ms=dict(zip(map(str,SIZES),[float(m) for m in meds])),
                    slope_ms_per_decade=slope, slope_ci95=[float(ci[0]),float(ci[1])])
# contrasts (paired bootstrap, same resample index space -> redo jointly)
def joint_boot():
    arrs = {plat:[np.asarray(p2_trials(plat)[s],float) for s in SIZES] for plat in P2PLAT}
    S = {plat: np.empty(NBOOT) for plat in P2PLAT}
    r2 = np.random.default_rng(RNG_SEED+1)
    for i in range(NBOOT):
        for plat in P2PLAT:
            meds=[np.median(r2.choice(a,size=len(a),replace=True)) for a in arrs[plat]]
            S[plat][i]=ls_slope(meds)
    return S
S = joint_boot()
def diff_ci(a,b,lo,hi):
    d = S[a]-S[b]; return np.percentile(d,[lo,hi]), float(np.mean(d))
# iptables > nftables (one-sided, 95% CI excludes 0 -> lower 2.5 pct > 0)
ci_in, md_in = diff_ci('ipt','nftlib',2.5,97.5)
# nftables > ipset
ci_ni, md_ni = diff_ci('nftlib','ipset',2.5,97.5)
# ipset vs eBPF TOST, 90% CI within +-0.10
ci_ie, md_ie = diff_ci('ipset','tc',5,95)
def p_one_sided_gt(a,b):  # P(diff<=0)
    return float(np.mean((S[a]-S[b])<=0))
famB = [('ipt>nftlib', p_one_sided_gt('ipt','nftlib')),
        ('nftlib>ipset', p_one_sided_gt('nftlib','ipset')),
        # equivalence contrast: use max of the two one-sided TOST p-values
        ('ipset~tc_TOST', max(float(np.mean((S['ipset']-S['tc'])>=0.10)),
                              float(np.mean((S['ipset']-S['tc'])<=-0.10))))]
def tost(margin):
    d = S['ipset']-S['tc']; ci = np.percentile(d,[5,95])
    return bool(ci[0]>-margin and ci[1]<margin), [float(ci[0]),float(ci[1])]
out['H-P2'] = dict(platforms=p2,
    contrast_ipt_gt_nftlib=dict(diff_mean=md_in, ci95=[float(ci_in[0]),float(ci_in[1])], supported=bool(ci_in[0]>0)),
    contrast_nftlib_gt_ipset=dict(diff_mean=md_ni, ci95=[float(ci_ni[0]),float(ci_ni[1])], supported=bool(ci_ni[0]>0)),
    equiv_ipset_tc=dict(diff_mean=md_ie, ci90=[float(ci_ie[0]),float(ci_ie[1])],
                        equivalent_at_0_10=tost(0.10)[0],
                        sensitivity={'0.05':tost(0.05)[0],'0.10':tost(0.10)[0],'0.20':tost(0.20)[0]}),
    family_B_holm=holm(famB),
    nftables_size_dependent=bool(p2['nftlib']['slope_ci95'][0] > 0))

# ---------- H-P3 stateful retention ----------
def p3_cells(data, transport_key=None, src='main'):
    cells = collections.OrderedDict()
    if src=='main':
        for d in sel(data,'P3'):
            key=(d['platform'], d['_cond']['order'], d['_cond'].get('transport','udp'))
            cells.setdefault(key,[]).append(1 if d['retained'] else 0)
    else:  # tcp file
        for d in data:
            key=(d['platform'], d['order'], 'tcp')
            cells.setdefault(key,[]).append(1 if d['retained'] else 0)
    return cells
cells = p3_cells(MAIN)
for k,v in p3_cells(TCP,src='tcp').items():
    cells[k]=v
p3res={}
for (plat,order,tr),v in cells.items():
    n=len(v); k=sum(v); lo,hi=wilson(k,n)
    p3res[f'{plat}|{order}|{tr}']=dict(retained=k,n=n,prop=k/n,wilson95=[lo,hi])
# Family C: est_first vs src_first per platform/transport (nft,ipt x udp,tcp = 4; OVS not run)
famC=[]
for plat in ['nft','ipt']:
    for tr in ['udp','tcp']:
        ef=cells.get((plat,'est_first',tr)); sf=cells.get((plat,'src_first',tr))
        if ef is None or sf is None: continue
        tbl=[[sum(ef),len(ef)-sum(ef)],[sum(sf),len(sf)-sum(sf)]]
        p=stats.fisher_exact(tbl)[1]
        famC.append((f'{plat}|{tr}:est_vs_src', p))
out['H-P3']=dict(cells=p3res, family_C_holm=holm(famC),
                 note='OVS not run; Family C has 4 tests (nft,ipt x udp,tcp).')

# ---------- A1 reliability (exploratory) + A1k ----------
def a1_block(data, host):
    r={}
    for d in sel(data,'A1'):
        key=(d['platform'], d['_cond']['proc'], d['_cond']['rate'])
        r.setdefault(key,[]).append(1 if d['retained'] else 0)
    res={}
    for (plat,proc,rate),v in sorted(r.items()):
        n=len(v);k=sum(v);lo,hi=wilson(k,n)
        res[f'{plat}|{proc}|{rate}']=dict(retained=k,n=n,prop=k/n,wilson95=[lo,hi])
    # keep-alive
    ka={}
    for d in sel(data,'A1k'):
        ka.setdefault(d['platform'],[]).append(1 if d['retained'] else 0)
    kar={p:dict(retained=sum(v),n=len(v),wilson95=list(wilson(sum(v),len(v)))) for p,v in ka.items()}
    return dict(cells=res, keepalive=kar)
out['A1']=dict(H_W1=a1_block(MAIN,'H-W1'), H_W2=a1_block(U2,'H-W2'),
               note='Secondary/exploratory; no pre-specified direction (H-A1).')

# ---------- Inventory (M05) ----------
def inv(data, label, observer_exps=('P1','P2','P2c')):
    by=collections.Counter(d['_exp'] for d in data)
    valid=collections.Counter()
    for d in data:
        e=d['_exp']
        if e in observer_exps:
            ok = d.get('monotone') and d.get('missing_ingress',0)==0 and d.get('egress_without_ingress',0)==0
        else:
            ok = d.get('n_ingress',0)>0
        if ok: valid[e]+=1
    return {e:dict(attempted=by[e], valid=valid[e], excluded=by[e]-valid[e]) for e in sorted(by)}
out['inventory']=dict(H_W1=inv(MAIN,'H-W1'),
                      H_W2=inv(U2,'H-W2'),
                      TCP_P3=dict(P3_tcp=dict(attempted=len(TCP), valid=sum(1 for d in TCP if d['sent']>0), excluded=0)),
                      totals=dict(H_W1=len(MAIN), H_W2=len(U2), TCP=len(TCP), grand=len(MAIN)+len(U2)+len(TCP)))

json.dump(out, open('/home/claude/v14/stats_v14.json','w'), indent=2)
print("WROTE stats_v14.json")
# compact human summary
print("\n== H-P1 cutover medians (H-W1) ms ==")
for p in PLAT_ORDER:
    b=p1_w1[p]; print(f"  {b['name']:24} cutover {b['cutover_ms'][0]:.3f} [{b['cutover_ms'][1]:.3f},{b['cutover_ms'][2]:.3f}]  call {b['call_ms'][0]:.3f}  post-return {b['post_return_trials']}/{b['n']} CI_up {b['ci_upper_pct']:.1f}%")
print("\n== H-P2 slopes (ms/decade) + 95% CI ==")
for p in P2PLAT:
    b=p2[p]; print(f"  {b['name']:24} slope {b['slope_ms_per_decade']:+.4f} CI[{b['slope_ci95'][0]:+.4f},{b['slope_ci95'][1]:+.4f}]  meds {b['medians_ms']}")
print("  contrast ipt>nftlib:", out['H-P2']['contrast_ipt_gt_nftlib'])
print("  contrast nftlib>ipset:", out['H-P2']['contrast_nftlib_gt_ipset'])
print("  equiv ipset~tc:", out['H-P2']['equiv_ipset_tc'])
print("  Family B Holm:", out['H-P2']['family_B_holm'])
print("  nftables size-dependent:", out['H-P2']['nftables_size_dependent'])
print("\n== H-P3 retention ==")
for k,v in p3res.items(): print(f"  {k:28} {v['retained']}/{v['n']} Wilson[{v['wilson95'][0]:.3f},{v['wilson95'][1]:.3f}]")
print("  Family C Holm:", out['H-P3']['family_C_holm'])
print("\n== A1 flush@10000 both hosts ==")
for h in ('H_W1','H_W2'):
    for plat in ('ipt','nft'):
        for proc in ('flush','drop_flush'):
            k=f'{plat}|{proc}|10000'; c=out['A1'][h]['cells'].get(k)
            if c: print(f"  {h} {k:20} {c['retained']}/{c['n']} Wilson[{c['wilson95'][0]:.3f},{c['wilson95'][1]:.3f}]")
print("\n== Inventory totals ==", out['inventory']['totals'])

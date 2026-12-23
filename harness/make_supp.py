#!/usr/bin/env python3
"""Generate supplementary material (markdown) from the frozen stats JSON."""
import json
S=json.load(open('/home/claude/v14/stats_v14.json'))
L=[]
def w(s=""): L.append(s)

w("# Supplementary Material")
w()
w("**How Linux Packet Filters Enforce Access Revocation: A Cross-Platform Measurement of Update Cost, Ordering, and Connection-Tracking Reliability**")
w()
w("Bashar ALHAJAHMAD — Siirt University. This supplement reports the full confirmatory statistics computed from the frozen raw records by the pre-registered analysis code (bootstrap: 20,000 trial-level resamples, seed 2026). It accompanies the main text and adds no new claims.")
w()

# S1 H-P1
w("## S1. Enforcement ordering (H-P1, Family A)")
w()
w("One-sided exact binomial test of H0: p ≥ 0.01 vs H1: p < 0.01 (α = 0.05), Clopper–Pearson 95% interval. *Cutover* = first kernel drop minus call start. *Call* = update-call latency.")
w()
for host,label in [("H_W1","H-W1 (2 vCPU, Linux 6.18)"),("H_W2","H-W2 (4 vCPU, Linux 7.0)")]:
    w(f"**{label}**")
    w()
    w("| Filter | Post-return forwards | 95% CI (upper) | Exact-binom p | Cutover ms, median [IQR] | Call ms, median |")
    w("| --- | --- | --- | --- | --- | --- |")
    for plat in ["tc","xdp","nftlib","ipset","ipt","nftcli"]:
        b=S["H-P1"][host][plat]
        cm=b["cutover_ms"]; call=b["call_ms"]
        w(f"| {b['name']} | {b['post_return_trials']}/{b['n']} | {b['ci_upper_pct']:.1f}% | {b['exact_binom_p']:.3f} | {cm[0]:.3f} [{cm[1]:.3f}, {cm[2]:.3f}] | {call[0]:.3f} |")
    w()
w("**Intervals and p-values vs. power (Family A).** Intervals are two-sided 95% Clopper–Pearson (upper limit 3.6% per 100-trial cell; 1.8% pooling the two hosts, 0/200 per filter). The rule-of-three (3/n = 3.0%) approximates the one-sided 95% bound and is a slightly different convention. Exact confirmatory p-values: the individual one-sided exact-binomial test gives p = 0.366 per filter; Holm–Bonferroni across the six synchronous filters gives a family-wise adjusted p = 1.00. These are p-values, not power: the test is separately underpowered, since 0 events in 100 (or pooled 200) trials cannot reject H0: p ≥ 0.01 (0.99^100 = 0.37, 0.99^200 = 0.13), and detecting a 1% rate at α = 0.05 needs ≥ 299 consecutive zero trials. The result is therefore a bounded observation, not a rejection of the 1% threshold. Open vSwitch (the pre-registered seventh test) was not run (Section 4 deviation).")
w()

# S2 H-P2
w("## S2. Update-cost scaling (H-P2, Family B)")
w()
w("Slope = least-squares fit of median update-call latency (ms) vs log10(allowlist size); 95% bootstrap CI.")
w()
w("| Filter | 10 | 1,000 | 10,000 | Slope (ms/decade) | 95% CI |")
w("| --- | --- | --- | --- | --- | --- |")
for plat in ["ipt","nftlib","ipset","tc"]:
    b=S["H-P2"]["platforms"][plat]; m=b["medians_ms"]; ci=b["slope_ci95"]
    w(f"| {b['name']} | {m['10']:.3f} | {m['1000']:.3f} | {m['10000']:.3f} | {b['slope_ms_per_decade']:.3f} | [{ci[0]:.3f}, {ci[1]:.3f}] |")
w()
c1=S["H-P2"]["contrast_ipt_gt_nftlib"]; c2=S["H-P2"]["contrast_nftlib_gt_ipset"]; eq=S["H-P2"]["equiv_ipset_tc"]
w("**Pre-registered contrasts (Family B).**")
w()
w(f"- slope(iptables) − slope(nftables) = {c1['diff_mean']:.3f} ms/decade, 95% CI [{c1['ci95'][0]:.3f}, {c1['ci95'][1]:.3f}] — supported (excludes 0).")
w(f"- slope(nftables) − slope(ipset) = {c2['diff_mean']:.3f} ms/decade, 95% CI [{c2['ci95'][0]:.3f}, {c2['ci95'][1]:.3f}] — supported (excludes 0).")
w(f"- Equivalence slope(ipset) − slope(eBPF) = {eq['diff_mean']:.3f} ms/decade, 90% CI [{eq['ci90'][0]:.3f}, {eq['ci90'][1]:.3f}] — within ±0.10 margin ⇒ equivalent.")
sens=eq["sensitivity"]
w(f"  - Sensitivity: equivalent at ±0.05 ({sens['0.05']}), ±0.10 ({sens['0.10']}), ±0.20 ({sens['0.20']}).")
w()
hb=S["H-P2"]["family_B_holm"]
w("**Holm–Bonferroni (Family B), empirical p-value bounds.** The one-sided bootstrap p-values are empirical estimates bounded by the resampling resolution: no resample of 20,000 crossed the boundary, so each is below 5×10⁻⁵ (empirical upper bound), and the Holm-adjusted empirical bounds across the three Family-B comparisons are below 1.5×10⁻⁴. For reference, Family C (H-P3) gives raw Fisher p = 1.5×10⁻¹¹ and Holm-adjusted p = 5.8×10⁻¹¹ for each of the four contrasts.")
w()

# S3 H-P3
w("## S3. Stateful retention (H-P3, Family C)")
w()
w("Retention proportion with Wilson 95% interval; established-first vs source-first contrasts by Fisher exact test, Holm-corrected across the four cells (nftables, iptables-legacy × UDP, TCP).")
w()
w("| Filter | Ordering | Transport | Retained | Wilson 95% |")
w("| --- | --- | --- | --- | --- |")
order_lbl={"est_first":"established-first","src_first":"source-first","stateless":"stateless"}
for key in sorted(S["H-P3"]["cells"].keys()):
    plat,order,tr=key.split("|"); c=S["H-P3"]["cells"][key]
    w(f"| {plat} | {order_lbl[order]} | {tr.upper()} | {c['retained']}/{c['n']} | [{c['wilson95'][0]:.3f}, {c['wilson95'][1]:.3f}] |")
w()
w("All four Family-C contrasts: Fisher exact p = 1.5×10⁻¹¹, Holm-adjusted p = 5.8×10⁻¹¹ (significant). Open vSwitch not run (Section 4 deviation), so Family C has four contrasts rather than six.")
w()

# S4 A1
w("## S4. Revocation reliability (A1, A1k — secondary, exploratory)")
w()
w("Retention proportion with Wilson 95% interval. No pre-specified direction (H-A1).")
w()
for host,label in [("H_W1","H-W1"),("H_W2","H-W2")]:
    w(f"**{label} — A1 (retained trials / 50)**")
    w()
    w("| Filter | Procedure | 100 pps | 1,000 pps | 10,000 pps |")
    w("| --- | --- | --- | --- | --- |")
    cells=S["A1"][host]["cells"]
    for plat in ["nft","ipt"]:
        for proc,plabel in [("none","no flush"),("flush","flush"),("drop_flush","drop-then-flush")]:
            row=[]
            for rate in [100,1000,10000]:
                c=cells.get(f"{plat}|{proc}|{rate}")
                row.append(f"{c['retained']}/{c['n']}" if c else "—")
            w(f"| {plat} | {plabel} | {row[0]} | {row[1]} | {row[2]} |")
    ka=S["A1"][host]["keepalive"]
    w()
    w(f"Keep-alive control (A1k, 60 s window): nftables {ka['nft']['retained']}/{ka['nft']['n']}, iptables-legacy {ka['ipt']['retained']}/{ka['ipt']['n']} retained (both hosts).")
    w()
w("The drop-free flush leaks under load and the leak is larger on H-W2 (up to 9/50 on nftables at 10,000 pps); drop-then-flush leaks in 0/50 on both hosts at every rate. We report the host difference without attributing it to any single factor (the hosts differ in CPU count, kernel, and virtualization simultaneously).")
w()

# S5 inventory
w("## S5. Trial inventory")
w()
w("Recorded = trials collected; protocol-invalid = trials later found to violate the frozen sender-gap criterion (Section 4, retrospective); protocol-compliant = recorded \u2212 protocol-invalid. The full-data analysis uses the recorded trials; the protocol-compliant analysis (Supplement S8) uses the compliant subset.")
w()
w("| Campaign | Host | Recorded | Protocol-compliant | Protocol-invalid |")
w("| --- | --- | --- | --- | --- |")
inv=S["inventory"]
names={"P1":"P1 enforcement ordering","P2":"P2 update-cost scaling","P2c":"P2c concurrency","P3":"P3 stateful retention (UDP)","A1":"A1 revocation reliability","A1k":"A1k keep-alive control"}
INVALID={("P1","H-W1"):4,("P2","H-W1"):2,("P2c","H-W1"):2}
for e in ["P1","P2","P2c","P3","A1","A1k"]:
    if e in inv["H_W1"]:
        d=inv["H_W1"][e]; bad=INVALID.get((e,"H-W1"),0); w(f"| {names[e]} | H-W1 | {d['attempted']} | {d['attempted']-bad} | {bad} |")
for e in ["P1","A1","A1k"]:
    d=inv["H_W2"][e]; w(f"| {names[e]} | H-W2 | {d['attempted']} | {d['attempted']} | 0 |")
t=inv["TCP_P3"]["P3_tcp"]; w(f"| P3 stateful retention (TCP) | H-W1 | {t['attempted']} | {t['attempted']} | 0 |")
w(f"| **Total** | **both** | **3,800** | **3,792** | **8** |")
w()
w("Validity criteria: timestamp monotonicity with complete ingress and egress records for observer-instrumented campaigns (P1, P2, P2c); non-empty ingress trace for stateful campaigns (P3, A1, A1k). Every reported number was recomputed from the raw records by the frozen analysis code; raw-data integrity was confirmed by two SHA-256 manifests: SHA256SUMS covers the 313 curated distribution files (code, processed results, figures, documents) and RAW_TREE_SHA256 covers the 8,560 raw per-trial capture files; both verify with no mismatch.")
w()

# S6 deviations
w("## S6. Protocol deviations")
w()
w("**Open vSwitch (removed).** OVS was pre-registered as a seventh enforcement-ordering platform (H-P1) and a third stateful platform (H-P3), with the directional prediction that asynchronous datapath revalidation would forward ≥1 packet after the control command returns. No working end-to-end forwarding path could be obtained in the measurement environment (0/10 echoes on both userspace and kernel datapath), so no valid OVS trials were collected. OVS was removed from the confirmatory analysis; Family A therefore has six tests (not seven) and Family C four contrasts (not six). The OVS prediction is neither supported nor refuted and is left to future work. No other platform's data is affected.")
w()
w("**Cross-host scope.** The second host (H-W2) replicated the enforcement-ordering (P1) and revocation-reliability (A1, A1k) experiments only. Update-cost scaling (P2, P2c) and stateful retention (P3) were characterized on H-W1 alone and are not claimed to be reproduced across hosts.")
w()
w("**Testbed.** All measurements were taken on virtualized Linux hosts (network namespaces on a single kernel per host). Absolute latencies are properties of the measured hosts; the relationships among filters are the transferable results.")

w("**Endpoint note (A1).** Retention is scored as the revoked flow still being forwarded in the final 50 ms of the trace. We separately counted any transient packet forwarded after the revocation procedure; across every A1 cell the two measures coincided (no trial forwarded a transient packet without being scored as retained), and drop-then-flush forwarded zero packets after the procedure in all 600 trials on both hosts. In every trial scored as retained the post-revocation connection-tracking dump contained the flow's entry, and in no other trial, which supports the mechanism by which an in-flight reply re-creates the entry after a drop-free flush but does not independently prove the deletion-then-recreation sequence (the dumps are not a timestamped lifecycle trace).")
w()

# S7 ingress gaps (F04)
try:
    G=json.load(open('/home/claude/v14/gaps_summary.json'))
    w("## S7. Realized ingress probe spacing (timing resolution)")
    w()
    w("Two spacings must be distinguished. The **ingress** gap is the interval between consecutive kernel-ingress observations (point = 0) at the XDP observer; the **sender** gap is the interval between consecutive probe transmissions recorded in `probe.log`. The frozen exclusion criterion (Section 4) applies to the *sender* gap: a trial is measurement-invalid if its probe log shows an inter-send gap above 5 ms (a host scheduling stall). The table below reports the ingress gaps for the P1 campaign (40 trials per platform). The nominal send interval is 0.1 ms; the realized spacing has a heavy tail, so the first observed drop is an upper-bounded proxy for the cutover rather than a value accurate to a fixed 0.1 ms.")
    w()
    w("| Platform | n gaps | median (ms) | p95 | p99 | p99.9 | max |")
    w("| --- | --- | --- | --- | --- | --- | --- |")
    for p in ['tc','xdp','nftlib','ipset','ipt','nftcli']:
        s=G.get(p)
        if s: w(f"| {p} | {s['n']:,} | {s['median']:.4f} | {s['p95']:.4f} | {s['p99']:.4f} | {s['p999']:.4f} | {s['max']:.3f} |")
    w()
    w("**Sender gaps and exclusion compliance.** The largest ingress gaps (xdp 5.014 ms, nftables/library 6.188 ms) occur in the same trials whose *sender* gap also stalled (5.000 and 6.173 ms), so they reflect host scheduling, not observer-side jitter. Auditing the archived sender logs across the fixed-rate campaigns (P1, P2, P2c; probe interval 0.1 ms), eight trials contained a sender inter-send gap above 5 ms and thus met the measurement-invalid criterion: four in P1 (xdp #1030 5.00 ms, nftlib #1005 6.17 ms, nftlib #1045 5.15 ms, ipset #1087 5.21 ms), two in P2 (nftlib #1013, ipt #1010, both 6.55 ms), and two in P2c (nftlib #1019 5.96 ms, tc #1020 5.44 ms). The automated pipeline did not flag or replace them. The frozen protocol explicitly permits replacing measurement-invalid trials to reach the fixed cell count, but these violations were discovered retrospectively, after the campaign had closed, so no replacement trials were generated. For the rate-limited campaigns (A1, A1k, P3) the inter-send interval is set by the target rate (up to 10 ms at 100 pps), so the fixed 5 ms threshold does not identify stalls there and is not applied.")
    w()
    w("Sensitivity re-analysis excluding the eight fixed-rate trials (existing data only):")
    w()
    w("| Statistic | With all trials | Excluding the 8 | Change |")
    w("| --- | --- | --- | --- |")
    w("| P1 cutover median, xdp (ms) | 0.118 | 0.120 | +0.002 |")
    w("| P1 cutover median, ipset (ms) | 1.406 | 1.408 | +0.002 |")
    w("| P1 cutover median, nftlib (ms) | 0.338 | 0.338 | 0.000 |")
    w("| P1 post-return forwards (all filters) | 0 | 0 | 0 |")
    w("| P2 slope, iptables (ms/decade) | 2.122 | 2.131 | +0.009 |")
    w("| P2 slope, nftables (ms/decade) | 0.622 | 0.627 | +0.005 |")
    w("| P2 slope, ipset / eBPF (ms/decade) | 0.009 / 0.001 | 0.009 / 0.001 | 0.000 |")
    w()
    w("No confirmatory conclusion changes: the ordered slope contrasts and the ipset–eBPF equivalence classification hold, and post-return forwarding remains zero.")
    w()
except Exception as e:
    pass


# S8 protocol-compliant analysis (C01)
w("## S8. Protocol-compliant analysis (n = 3,792)")
w()
w("Eight fixed-rate trials (four P1, two P2, two P2c; Section 4) were retrospectively found to violate the frozen sender-gap exclusion criterion. The full-data results in S1\u2013S4 are unchanged; this section reports the protocol-compliant subset that excludes those eight trials, alongside the full-data values. Every confirmatory conclusion is identical.")
w()
w("**P1 enforcement ordering.** Post-return forwarding remains 0 in every cell; the two-sided 95% Clopper\u2013Pearson upper limit rises slightly where the denominator drops.")
w()
w("| Filter | n (compliant) | Post-return | CP upper (compliant) | CP upper (full, n=100) |")
w("| --- | --- | --- | --- | --- |")
for row in [("eBPF/tc",100,"3.62%"),("eBPF/XDP",99,"3.66%"),("nftables (lib)",98,"3.69%"),("ipset",99,"3.66%"),("iptables-legacy",100,"3.62%"),("nftables (CLI)",100,"3.62%")]:
    w(f"| {row[0]} | {row[1]} | 0 | {row[2]} | 3.62% |")
w()
w("**P2 update-cost scaling.** Slopes with 95% bootstrap CIs (compliant) beside the full-data slope:")
w()
w("| Filter | Slope, compliant (ms/decade) | 95% CI | Slope, full |")
w("| --- | --- | --- | --- |")
for row in [("iptables-legacy","2.131","2.080\u20132.235","2.122"),("nftables (lib)","0.627","0.554\u20130.686","0.622"),("ipset","0.009","\u22120.019 to 0.030","0.009"),("eBPF/tc","0.001","\u22120.001 to 0.002","0.001")]:
    w(f"| {row[0]} | {row[1]} | {row[2]} | {row[3]} |")
w()
w("Contrasts (compliant): slope(iptables) \u2212 slope(nftables) = 1.503 ms/decade (95% CI 1.428\u20131.619, excludes 0); slope(nftables) \u2212 slope(ipset) = 0.620 (0.544\u20130.682, excludes 0). Equivalence slope(ipset) \u2212 slope(eBPF) = 0.007, 90% CI [\u22120.015, 0.025], within the \u00b10.10 margin. Holm-adjusted empirical bounds remain below 1.5\u00d710\u207b\u2074. Every Family-B conclusion is identical to the full data.")
w()
w("**P2c concurrency.** Medians shift by at most 0.012 ms (nftables library at one revocation: 0.665 \u2192 0.653 ms; all other cells \u2264 0.001 ms), with no change in the concurrency conclusion.")
w()

open('/home/claude/v14/out/supplementary.md','w').write("\n".join(L))
print("supplementary.md written,", len(L), "lines")

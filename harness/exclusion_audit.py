#!/usr/bin/env python3
"""Exclusion-criterion audit (frozen protocol Section 8): flag trials whose probe
log shows a SENDER inter-send gap > 5 ms. Distinguishes sender gaps (probe.log)
from ingress gaps (rec.bin). For the rate-limited campaigns the intended interval
is set by the rate, so the fixed 5 ms threshold is applied only to the fixed-rate
campaigns (P1, P2, P2c; 0.1 ms interval). Reads archived records only."""
import glob, os, sys, numpy as np, collections
RAW = os.path.join(os.path.dirname(__file__), "..", "results", "raw")
THRESH_MS = 5.0
def sender_max_ms(probe_log):
    ts = [int(l.split()[1]) for l in open(probe_log) if len(l.split()) == 2]
    ts = np.array(sorted(ts), dtype=np.int64)
    return (np.diff(ts).max() / 1e6) if len(ts) > 1 else 0.0
FIXED_RATE = ("P1", "P2", "P2c")   # 0.1 ms probe interval
flagged = collections.defaultdict(list)
for camp in sorted(glob.glob(f"{RAW}/*")):
    exp = os.path.basename(camp).split("_")[0]
    for d in glob.glob(f"{camp}/*"):
        lp = os.path.join(d, "probe.log")
        if not os.path.exists(lp):
            continue
        mx = sender_max_ms(lp)
        if mx > THRESH_MS:
            flagged[exp].append((os.path.basename(d), round(mx, 3)))
print("Trials with a SENDER inter-send gap > 5 ms, by campaign:")
for exp in sorted(flagged):
    tag = "FIXED-RATE (criterion applies)" if exp in FIXED_RATE else "rate-limited (interval set by rate; 5 ms threshold N/A)"
    print(f"  {exp}: {len(flagged[exp])}  [{tag}]")
    if exp in FIXED_RATE:
        for name, g in sorted(flagged[exp]):
            print(f"      {name}: {g} ms")
n_fixed = sum(len(v) for e, v in flagged.items() if e in FIXED_RATE)
print(f"\nFixed-rate trials meeting the measurement-invalid criterion: {n_fixed}")
print("Frozen protocol forbids data-dependent re-runs and the campaign is closed, so no")
print("replacements were generated; a sensitivity re-analysis excluding these trials is in")
print("Supplement S7 and leaves every confirmatory result unchanged.")

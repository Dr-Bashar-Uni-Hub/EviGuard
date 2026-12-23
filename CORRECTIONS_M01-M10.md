# Response to final scientific corrections (M01–M10)

This document records how each pre-submission correction was addressed in the V14
Computer Networks manuscript and reproducibility package. All cumulative
experimental evidence and negative findings were preserved; no existing result was
changed and no new research branch was introduced.

**M01 — Open vSwitch removal / protocol deviation.**
OVS could not be exercised end-to-end in the measurement environment (0/10 echoes
on both userspace and kernel datapath), so no valid OVS trials exist. Completing it
was not feasible. The deviation is now documented transparently in Section 4
("Protocol deviation: Open vSwitch"), in Supplement S6, and in the limitations. The
pre-registered error-control families were updated accordingly: Family A has six
tests (not seven) and Family C four contrasts (not six).

**M02 — Remove universal enforcement guarantees; observed vs inferred.**
The abstract and Section 5 no longer state that filters "applied the revocation
before the call returned." They now report the observed fact — no packet forwarded
after the call returned (0/1,200 traced trials; Clopper–Pearson upper bound 3.6%
per cell) — and state explicitly that this is an ordering of packet events, not a
sub-probe-resolution transaction guarantee. Figure 2 was redrawn to separate
OBSERVED events (first kernel drop, command return) from INFERRED ones (commit,
Netlink ACK) and carries the "NOT claimed" caveat. Operational recommendations were
aligned with the observed, bounded claim.

**M03 — Full confirmatory statistics.**
Added, computed from the frozen raw data (bootstrap: 20,000 trial-level resamples,
seed 2026): slope 95% bootstrap CIs (H-P2), the two superiority contrast CIs and the
TOST equivalence test with ±0.05/±0.10/±0.20 sensitivity, Clopper–Pearson intervals
and the exact-binomial tests with their power limitation (H-P1), and Wilson
intervals with Fisher exact + Holm-adjusted contrasts (H-P3). Per-family
Holm–Bonferroni results are reported. Full tables are in Supplement S1–S4;
`harness/stats_v14.py` reproduces every number into `results/stats_v14.json`.

**M04 — Correct size-independence claims.**
nftables (libnftables) has a positive, size-dependent slope (0.622 ms/decade, 95%
CI 0.533–0.675; CI excludes zero). The manuscript now states size-independence only
for ipset (0.009, CI −0.019–0.030) and the eBPF map (0.001, CI −0.001–0.002), which
are statistically flat and TOST-equivalent; nftables is explicitly described as
size-dependent.

**M05 — Complete experimental inventory.**
Table 5 (main text) and Supplement S5 give attempted / valid / excluded counts per
campaign and host: 2,140 (H-W1) + 1,540 (H-W2) + 120 (TCP P3) = 3,800 trials, 0
excluded. "Verified" denotes recomputation from raw records by the frozen analysis
code with SHA-256 integrity confirmation (all distribution files, no mismatch).

**M06 — Verify cross-host replication; do not over-claim.**
Corrected. H-W2 replicated the enforcement-ordering (P1) and revocation-reliability
(A1, A1k) experiments only. Update-cost scaling (P2, P2c) and stateful retention (P3)
were characterized on H-W1 alone; the manuscript no longer claims they were
reproduced across hosts (the previous "stateful retention held identically on H-W2"
statement was removed, as P3 was never run on H-W2).

**M07 — Strengthen methodology / observer validation / timing.**
Section 3 now documents observer validation (XDP ingress + tc egress on one clock
via `bpf_ktime_get_ns`/`CLOCK_MONOTONIC`; per-trial integrity checks; 0/3,680
observer trials invalid), timing uncertainty (0.1 ms probe spacing bounds the
cutover; microsecond-scale clock jitter), and the explicit distinction between the
observed first drop (an upper-bounded proxy) and the true enforcement cutover.

**M08 — Novelty and literature audit.**
Section 2 adds process- and host-level Linux enforcement (ProcRoute, SACMAT '26,
arXiv:2604.16080 [39]) and connection-tracking reliability as a documented
operational liability [40, 41], and positions this work as the first side-by-side
revocation-enforcement measurement across production Linux filters with kernel
ground truth. References expanded to 41.

**M09 — Improve figures; uncertainty; vector export.**
All six figures regenerated with statistical uncertainty where applicable (IQR bands
for scaling, Wilson 95% intervals for retention and reliability, IQR whiskers for
cutover) and exported as vector PDF and SVG alongside PNG (`figures/`). Figure 2 was
corrected per M02.

**M10 — Restore declarations.**
A Declarations section was added: author (Bashar ALHAJAHMAD, Siirt University,
ORCID 0009-0009-3455-7206), CRediT sole-author contributions, no funding, no
competing interests, data/code availability (this repository + SHA-256 manifest),
and an accurate declaration of AI-assisted tooling used under the author's direction
and verification.

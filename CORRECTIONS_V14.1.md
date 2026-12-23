# V14.1 corrections (F01–F09)

Second-round corrections after the V14 review. All resolved from the archived
records; no new experimental campaign or mathematical research was run. Where a
claim could not be verified from the records it was narrowed, not invented.

**F01 — Enforcement ordering wording.** Removed every statement that the kernel
applied the revocation *before* the call returned or that the control interface
"can be trusted." Section 5 renamed to "Enforcement ordering: no forwarding
observed after the update call returns." The intro finding, Section 5 body, the
discussion ("For operators"), and the conclusion now report the observed fact —
no packet forwarded after the call returned — and state that for the fastest paths
the first observed drop falls just after the return. Claim framed as observed
packet ordering, not a transaction guarantee.

**F02 — Figure 2.** Regenerated. Denominator is now trials ("0/100 trials," not
packets). The non-timestamped kernel commit is shown as a region whose ordering
relative to the return is not asserted (no universal Netlink-ACK event). The first
observed drop is drawn with an uncertainty bar that may fall before or after the
return.

**F03 — Statistical consistency.** Clopper–Pearson convention standardized to the
exact 95% upper bound of 3.6% per 100-trial cell (1.8% pooled), with the
rule-of-three 3/n ≈ 3.0% named as an approximation. Individual-test power
(exact-binomial p = 0.366) and Holm-adjusted family-wise power (p = 1.00) reported
separately for Family A. Raw and Holm-adjusted p-values reported for Families B
(raw < 5×10⁻⁵, adjusted < 1.5×10⁻⁴) and C (raw 1.5×10⁻¹¹, adjusted 5.8×10⁻¹¹). TOST
and Holm recomputed by the frozen analysis (`harness/stats_v14.py` →
`results/stats_v14.json`).

**F04 — Timing uncertainty.** Computed the realized ingress inter-arrival gaps from
the archived `rec.bin` records (`results/stats` and Supplement S7): median
0.100 ms, p99 0.12–0.14 ms, but p99.9 0.19–0.37 ms and a maximum gap of several ms
under scheduling pressure. The manuscript no longer treats 0.1 ms as a guaranteed
maximum observation delay. Observer placement documented: the XDP ingress observer
is upstream of netfilter/tc enforcement (drops inferred from absence at egress),
while for the eBPF/XDP platform the enforcement program records the verdict itself,
co-locating observation and enforcement.

**F05 — Retention vs leakage.** Audited the A1/A1k endpoint. `retained` = the flow
still forwarding in the final 50 ms; we also counted any transient post-procedure
forwarding. The two coincided in every cell (no transient-only leakage).
Drop-then-flush forwarded **zero** packets after the procedure in all 600 trials on
both hosts. The connection-tracking re-creation mechanism is now directly supported
by the records: the post-revocation `conntrack -L` dump contained the client's flow
entry in exactly the trials scored as retained (flush: 2 of 300 on H-W1; 0 of 300
for drop-then-flush) and in no other.

**F06 — Scaling.** "Flat/size-independent" restricted to ipset and the eBPF map.
The order-of-magnitude improvement is attributed to the eBPF map (~100× at scale);
ipset is flat but only several-fold below iptables-legacy at the tested sizes. Added
that the update path (process spawn for the nft CLI), not only the data structure,
contributes to the differences.

**F07 — Reproducibility.** Distribution manifest (`SHA256SUMS`, 316 curated files)
and raw-tree manifest (`RAW_TREE_SHA256`, 8,560 per-trial files) both verify with no
mismatch. Trial reconciliation: 3,680 trials carry the eBPF kernel observer
(P1/P2/P2c/P3-UDP/A1/A1k on both hosts); the remaining 120 are the TCP-P3 trials,
validated by application-level TCP receipt accounting at the echo server;
3,680 + 120 = 3,800 valid trials. Per-campaign validation criteria documented in
Section 3 and Supplement S5.

**F08 — Consistency audit.** Table 2 cutover values reconciled to Supplement S1 /
`stats_v14.json` (tc 0.104, xdp 0.118, ipset 1.406, with matching IQRs). Residual
"3.0%" reduced to the single rule-of-three note; "independent verifier" wording
removed from all three occurrences; figure captions and the README ordering bullet
updated to the observed-ordering framing.

**F09 — Submission details.** GitHub URL inserted
(https://github.com/Dr-Bashar-Uni-Hub/EviGuard) in the Data Availability statement
and cover letter. The unfinished reference-formatting note was removed. References
verified complete and numbered [1]–[41]. Highlights replaced with the five supplied
bullets.

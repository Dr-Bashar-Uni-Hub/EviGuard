# V14.2 corrections (R01–R07)

Final residual-inconsistency pass. All resolved from the archived records; no new
campaigns, hypotheses, methodology or restructuring.

**R01 — Exclusion criteria (sender vs ingress gaps).** The S7 maxima (xdp 5.014 ms,
nftables/library 6.188 ms) are *ingress* gaps, and they occur in the same trials
whose *sender* inter-send gap also stalled (5.000 and 6.173 ms). The frozen
criterion (protocol §8) excludes a trial whose probe log shows a sender gap > 5 ms.
Auditing the sender logs (`harness/exclusion_audit.py`): eight fixed-rate trials
(four P1, two P2, two P2c) met this criterion but were not flagged or replaced by
the pipeline. The protocol forbids data-dependent re-runs and the campaign is
closed, so no replacements were generated; a sensitivity re-analysis excluding the
eight (Supplement S7) leaves every result unchanged (P1 medians shift ≤ 0.002 ms,
post-return forwarding still zero; P2 slopes shift ≤ 0.009 ms/decade). Recorded as a
deviation in Section 4. For the rate-limited campaigns (A1, A1k, P3) the inter-send
interval is set by the target rate (up to 10 ms at 100 pps), so the fixed 5 ms
threshold is not a stall indicator and is not applied. The protocol was not changed.

**R02 — Residual enforcement overclaims.** Removed "a control loop can rely on no
traffic being forwarded after the call return" (§5) and "treat a completed call as
the point after which traffic is no longer forwarded" (§9). Both now state observed
packet ordering and advise independent verification where certainty is required.
Sections 2, 5, 9, 10, 11 scanned; observed-ordering language used consistently.

**R03 — Cross-host scope.** Sections 9, 10 and the conclusion corrected: only
enforcement ordering (P1) and revocation reliability (A1, A1k) were reproduced
across hosts; update-cost scaling (P2, P2c) and stateful retention (P3) were
characterized on H-W1 only, and their cross-host generality is argued from the
mechanism, not demonstrated.

**R04 — Conntrack causality.** The post-revocation entry presence is now described
as *supporting* the re-creation mechanism, not direct causal proof, since the dumps
are not a timestamped deletion-then-recreation trace (§7, intro finding). The
verified zero-forwarding result for drop-then-flush is preserved (0 of 600, zero
transient packets) with its exact observation window stated: from the end of the
revocation procedure to the end of the 2-second trial (~1 s).

**R05 — Scaling.** Universal size-independence removed; ipset and the eBPF map are
described as approximately flat *over the tested range*, with nftables intermediate.
The order-of-magnitude improvement is attributed to the eBPF map; exclusive causal
attribution to data structures softened (the §6 title now reads "dominates," and the
update path is noted as a contributing factor).

**R06 — Statistical consistency.** The Clopper–Pearson interval is identified as
two-sided 95% (upper limit 3.6%); the rule-of-three (3/n = 3.0%) is labelled as an
approximation of the one-sided bound. p-values and power are now distinguished
explicitly (individual p = 0.366, Holm family-wise p = 1.00; the underpowered-test
statement is kept separate). Exact raw and Holm-adjusted p-values for Family B are
given in Supplement S2 (raw < 5×10⁻⁵, adjusted < 1.5×10⁻⁴). Manifest file counts are
reconciled: the manuscript cites "all distribution files"; the README and this note
use the actual curated and raw-tree counts, which match `SHA256SUMS` and
`RAW_TREE_SHA256`.

**R07 — Repository.** The GitHub URL is retained; the repository is now described as
currently private, available to editors and reviewers on request, and public on
acceptance, in the manuscript Data Availability statement, the cover letter, and the
README.

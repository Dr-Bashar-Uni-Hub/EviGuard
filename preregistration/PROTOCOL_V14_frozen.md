# EviGuard V14 — Pre-registration (Confirmatory Protocol)

Dec 18, 2026 · @Dr. Bashar ALHAJAHMAD

Target journal: Computer Networks (Elsevier). This document is the single authoritative confirmatory protocol. On approval it is frozen with SHA-256 hashes together with the analysis code, before any confirmatory trial.

## 1. Study, contributions and correction crosswalk

**Question.** On seven Linux enforcement points, how long does the data plane keep forwarding a host’s traffic after its authorization is revoked, how does this depend on the enforcement mechanism and allowlist size, and how reliable is stateful revocation?

**Principal contribution.** A cross-platform, kernel-ground-truth measurement of revocation enforcement, separating update-call latency, enforcement behaviour, transaction semantics and measurement resolution across nftables (two backends), iptables-legacy, ipset, eBPF (tc and XDP) and Open vSwitch.

**Secondary investigation (A1).** The reliability of stateful revocation, including the established-first retention property and the drop-free conntrack flush race, reported with both the earlier 14/50 and the current 0/30 observations and no causal claim.

The mathematics and the conditional-certification method from the JISA version are retained only as a short assumption-free violation-evidence result; they are not a principal claim here.

**Correction crosswalk.**

| ID | Correction | Addressed in |
| --- | --- | --- |
| V14-F01 | H-P2 tests differential scaling, not independence | §5 (H-P2) |
| V14-F02 | Justify equivalence margins; relative-margin sensitivity | §7 |
| V14-F03 | One authoritative protocol; resolve P1 incl. OVS | §5 (H-P1) |
| V14-F04 | Zero failures reported with confidence bounds | §5, §8 |
| V14-F05 | Median/IQR primary; max descriptive; p99 exploratory | §8 |
| V14-F06 | Measurement-invalid vs operational; exclusion/replacement/stopping | §8 |
| V14-F07 | Four distinct measurement dimensions | §3 |
| V14-F08 | One definitive experimental matrix | §4 |
| V14-F09 | Comparison families and multiplicity control | §6 |

## 2. Testbed and platforms

**Topology.** Three network namespaces: client, gateway, server. The enforcement point sits on the gateway forward path. Probes are UDP (and TCP for P3) from client to server, port 9000, sequence-numbered, with the send time recorded on CLOCK\_MONOTONIC immediately before `sendto`. An in-kernel observer (XDP at gateway ingress, tc at gateway egress) timestamps every probe at both points on the same clock via a ring buffer, giving kernel ground truth for forwarded-vs-dropped and for the cutover.

**Hosts.** (H-W1) this 2-vCPU workspace, Linux 6.18.44; (H-W2) the author’s 4-vCPU Ubuntu VirtualBox VM for U1/U2. Both virtualized; physical-NIC validation is out of scope until hardware is confirmed, and this is stated as a limitation.

**Platforms and revocation operation.**

| Platform | Revocation | Transaction semantics |
| --- | --- | --- |
| nftables libnftables | delete set element, in process | atomic set-element delete |
| nftables nft CLI | delete set element, new process | atomic delete + process spawn |
| iptables-legacy | delete per-client ACCEPT rule | whole-table replace (xtables lock) |
| ipset | delete set member | in-place hash delete |
| eBPF tc (clsact ingress) | delete hash-map entry via bpf() | map-entry delete, RCU reclaim |
| eBPF XDP (generic on veth) | delete hash-map entry via bpf() | map-entry delete, RCU reclaim |
| Open vSwitch kernel datapath | ovs-ofctl del-flows | async datapath revalidation |

**Measurement resolution.** Timestamps are CLOCK\_MONOTONIC / bpf\_ktime\_get\_ns. On the pilot host, scheduling jitter between the probe send call and the ingress observer is on the order of tens of microseconds; the protocol adopts a conservative measurement-resolution floor of 0.05 ms (§7). XDP generic mode is used on veth because veth exposes no native XDP driver here; the mode is reported, and native mode is attempted on the VM.

## 3. Four measurement dimensions (V14-F07)

Every result is reported under exactly one of these dimensions, and comparisons stay within a dimension. They are not combined into a single score.

1. **Operational update latency.** Wall time from the start of the revocation call to its return, on the controller’s clock (call → return). This is what an operator’s control loop observes. It is a property of the userspace API and the commit path, not of packet enforcement.
2. **Enforcement behaviour.** Kernel-observed packet outcome: whether any client packet is forwarded after the call returns, and the time from the call to the first kernel drop (cutover). Measured from the in-kernel observer, independent of the controller clock.
3. **Transaction semantics.** The functional nature of the update: atomic whole-table replace (iptables-legacy), atomic set-element delete (nftables), in-place hash delete (ipset), RCU-reclaimed map delete (eBPF), asynchronous flow revalidation (OVS). Described and used to interpret results; never scored against each other.
4. **Measurement resolution.** The timestamp source and its jitter floor (§2). Differences smaller than this floor are reported as below resolution, not as platform differences.

**Functional differences that are described, not scored.** eBPF tc/XDP have no built-in connection tracking, so P3 and A1 do not apply to them in the same way; this is itself a finding about stateful-vs-stateless enforcement. The nft CLI spawns a process per call, so its update latency includes process cost; libnftables isolates the commit path. These are reported as functional distinctions, not as one platform being “slower” without qualification.

## 4. Definitive experimental matrix (V14-F08)

This table is authoritative. Conditions, counts, outcomes and analysis are fixed here.

| Exp. | Platforms | Conditions | Trials | Primary outcome | Primary analysis |
| --- | --- | --- | --- | --- | --- |
| P1 | all 7 | single client; UDP; 0.1 ms probe; allowlist = 10 | 100/platform | forwards after call return (count); cutover = first-drop − call | per-platform count with 95% rule-of-three bound; median cutover + IQR |
| P2 | nftables-lib, iptables-legacy, ipset, eBPF-tc | allowlist ∈ {10, 1000, 10000}; single revoke | 30/cell | update-call latency (call → return) | per-platform slope of median latency vs log10 size, 95% bootstrap CI |
| P2c | nftables-lib, eBPF-tc | simultaneous revocations ∈ {1, 32}; allowlist 1000 | 30/cell | update-call latency | median + IQR; 1-vs-32 difference, 95% bootstrap CI |
| P3 | nftables, iptables-legacy, OVS | order ∈ {established-first, source-first, stateless} × {UDP, TCP} | 20/cell | forwards after revocation to window end (retention, binary) | per-cell retention proportion, Wilson 95% |
| A1 | nftables, iptables-legacy | procedure ∈ {none, flush, drop-then-flush} × reply rate ∈ {100, 1000, 10000} pps | 50/cell | retention (binary); retention duration | Wilson 95% on retention; median duration |
| A1k | nftables, iptables-legacy | keep-alive attack; no defense; 60 s window | 20/cell | retention over 60 s (binary) | Wilson 95% |
| V | all | assumption-free violation-evidence recomputation from P1/P3 records | n/a | agreement of independent verifier | exact-match audit |

Total on H-W1: about 3,400 trials, roughly 10 hours. OVS rows (P1, P3) and an author-replication subset (P1, A1 on nftables and iptables) run on H-W2 under the same frozen code (U1, U2). TCP for P1/P2 is exploratory and reported separately. All 7 platforms appear in P1; P2 drops the nft CLI and XDP to the four comparable single-structure deletes (CLI process cost and XDP-generic overhead are reported descriptively from P1).

## 5. Confirmatory hypotheses (consolidated)

This supersedes every earlier hypothesis list. Each is reported whatever the outcome.

**H-P1 — enforcement ordering, with an explicit per-platform expectation (resolves F03, incl. OVS).** For each platform we measure the number of client packets forwarded after the update call returns. The platforms are not assumed to behave alike:

- Synchronous-commit platforms (nftables lib and CLI, iptables-legacy, ipset, eBPF tc and XDP): expectation 0 post-return forwards. Supported per platform if 0 across all 100 trials; a zero result is reported with its 95% rule-of-three upper bound (≤ 3% for n = 100), explicitly not as proof of impossibility (F04).
- Open vSwitch: because datapath revalidation is asynchronous, the expectation is a positive, bounded interval of post-return forwarding. The pre-registered prediction is that OVS forwards at least one packet after `ovs-ofctl` returns in a majority of trials; reported as a proportion with Wilson 95% and the median post-return forwarding duration. A null OVS result (0 post-return forwards) would refute this prediction and is reported as such.

**H-P2 — differential update-cost scaling (F01).** Update-call latency scales with allowlist size differently across data structures. We do not claim size-independence for any platform. For each platform we estimate the slope of median latency against log10(allowlist size) with a 95% bootstrap CI. The pre-registered directional prediction: the iptables-legacy slope is strictly greater than the ipset and eBPF slopes; nftables is intermediate and its slope is pre-registered as positive (the pilot already shows size-dependence). The primary comparison is the ordered contrast slope(iptables) > slope(nftables) > slope(ipset) ≈ slope(eBPF), each pair with a CI.

**H-P3 — stateful retention.** Established-first ordering forwards revoked flows to the window end on every stateful platform (nftables, iptables-legacy, OVS), for UDP and TCP; source-first does not. Supported per platform/transport if every established-first trial retains and every source-first trial cuts over; reported as retention proportions with Wilson 95%.

**H-A1 — secondary, reliability (no pre-specified direction).** Under a drop-free flush procedure, retention proportion is reported per platform and reply rate with Wilson 95%. The earlier 14/50 (0.28, 95% 0.17–0.42) and the current pilot 0/30 are reported side by side as evidence from different, incompletely controlled conditions. No hypothesis asserts which host property causes the difference.

## 6. Comparison families and multiplicity (V14-F09)

Three primary confirmatory families. Within each, the Holm–Bonferroni procedure controls the family-wise error rate across the listed primary comparisons. Everything else is exploratory, unadjusted and labelled.

- **Family A — enforcement ordering (H-P1).** Seven per-platform tests of post-return forwarding (OVS one-sided for a positive interval; the six synchronous platforms for 0). Holm–Bonferroni across the seven.
- **Family B — update-cost scaling (H-P2).** The three ordered slope contrasts (iptables vs nftables, nftables vs ipset, ipset vs eBPF). Holm–Bonferroni across the three.
- **Family C — stateful retention (H-P3).** Per-platform/transport retention contrasts established-first vs source-first (nftables, iptables, OVS × UDP, TCP = 6). Holm–Bonferroni across the six.

**Exploratory (separated, not in any family):** all pairwise cross-platform latency comparisons, the 99th-percentile latencies, TCP results for P1/P2, the P2c concurrency contrast, A1 and A1k entirely, and the OVS revalidation-duration distribution. Exploratory results may motivate future work but do not support confirmatory claims.

A1 is secondary by design and sits outside the confirmatory families; it is reported with descriptive statistics and intervals only.

## 7. Equivalence margins and sensitivity (V14-F02)

**Where equivalence tests apply.** Only to within-structure comparisons where “no meaningful difference” is a substantive claim: the two nftables backends against each other, and the policy variants (IP-only vs combined MAC–IP–port, carried from S3) on one platform. Equivalence is **not** used for cross-platform latency, where the pre-registered claim is a difference with a CI, not equivalence.

**Margin definition.** A relative margin of ±25% of the reference condition’s median latency, with an absolute floor of 0.05 ms so that sub-0.1 ms platforms are not held to a difference below measurement resolution (§2). Equivalence is declared only if the 90% bootstrap CI of the difference lies within ±max(0.25 × reference median, 0.05 ms).

**Justification.** The relative form keeps the margin meaningful across platforms spanning 0.07 ms to 18 ms, where a fixed absolute margin would be trivial for slow platforms and unattainable for fast ones. 25% is the smallest relative difference we treat as operationally meaningful for a control-loop update; the 0.05 ms floor reflects timestamp jitter.

**Pre-registered sensitivity.** Every equivalence classification is recomputed at relative margins of ±10%, ±25% and ±50%, and the full classification table at all three is reported. A classification that flips across this range is reported as margin-sensitive rather than as equivalent or different.

## 8. Statistics, exclusion, replacement and stopping

**Latency statistics (V14-F05).** Median and interquartile range are the primary latency statistics for every experiment, P2 included. The maximum is reported descriptively only. The 99th percentile is exploratory, given 30–100 trials per cell, and is never used for a confirmatory claim. Bootstrap: trial-level percentile, 20,000 resamples, seed 2026. Proportions use Wilson intervals. Slopes use least squares with bootstrap CIs.

**Zero-event reporting (V14-F04).** A cell with 0 observed failures in n trials is reported as “0/n, 95% upper bound ≈ 3/n” (rule of three), never as proof that the event cannot occur. This applies to H-P1 synchronous platforms and to any 0-retention A1 cell.

**Measurement-invalid vs operational variability (V14-F06).** These are kept strictly separate.

- **Measurement-invalid (exclude and replace):** the in-kernel observer reports a dropped ring-buffer record; counter reconciliation fails (ingress ≠ egress + drops); the probe log shows an inter-send gap > 5 ms (host scheduling stall); or observer/enforcement attach fails. These are instrument faults. Each is logged with its reason, excluded, and the trial re-run so the cell reaches its fixed count.
- **Genuine operational variability (always kept):** a slow update, a retained flow, a late or early cutover, a high-latency tail. These are the phenomenon under study and are never excluded.

**Replacement cap.** If more than 2% of trials in any cell are measurement-invalid, the campaign halts for that cell and the instrument is investigated before continuing; replacement is not used to paper over a systematic measurement fault. The invalid count and reasons are reported.

**Stopping (no data-dependent stopping).** Trial counts are fixed in §4. No cell is extended, shortened or re-run to change an outcome. The campaign ends when every cell reaches its count. The only permitted re-run is one-for-one replacement of a measurement-invalid trial.

## 9. Secondary investigation A1 (conntrack retention reliability)

A1 studies how reliably stateful revocation removes access, and whether a revoked client can retain it. It is secondary: it does not gate the study’s success, and a negative result is a valid outcome (directive 4).

**Baseline (established-first, no flush).** A revoked client keeps access while its conntrack entry lives, because the established-state rule precedes the allowlist check. This is documented behaviour (OpenStack Neutron, Calico, OpenWrt); A1 quantifies it, it is not claimed as novel.

**Flush race (drop-free procedure).** When the operator removes the allowlist entry and flushes the client’s conntrack entries without first inserting a drop, a reply in flight during the flush can recreate the entry, and the next client packet matches it as established. The earlier nftables run showed this in 14/50 trials; the current pilot showed 0/30 on 2 vCPUs across 100–10,000 pps. Both are reported. No causal attribution to core count or virtualization is made without controlled evidence; the 4-vCPU run (U2) adds one controlled comparison, and bare metal remains future work.

**Defenses, reported descriptively.** Source-first ordering (removes the retention property); drop-then-flush (insert a client drop before flushing, closing the race window); and generation-tagged acceptance (established traffic accepted only if its conntrack mark matches the current binding generation). Each is measured for residual retention and for cost to legitimate traffic.

A1 is framed as a reliability and defense study of an existing mechanism, with mitigations, not as a new exploit. Its value does not depend on the flush race reproducing.

## 10. VM package, artifacts and freeze procedure

**4-vCPU VM package (U1, U2), prepared in parallel.** One self-contained archive, one command per job, each writing a result archive to send back.

- **U1 — Open vSwitch:** P1 and P3 on the OVS kernel datapath with `ct()`. Adds the seventh platform and tests the H-P1 OVS prediction (async revalidation).
- **U2 — author replication:** P1 and A1 on nftables and iptables, on the 4-vCPU VM. A second host and core count, run by the author, which also gives the one controlled core-count comparison A1 needs.
- Requirements: root; `apt install openvswitch-switch bpftrace conntrack`; a snapshot taken first (scripts rewrite firewall rules).

**Preserved artifacts (directive 8).** Nothing is discarded: the V13/JISA manuscript, package and SHA-256 manifests; the V14 planning doc; all pilot source, raw records, configurations and results, positive and negative; the verifier; and this pre-registration. All carried in the V14 repository with a cumulative manifest.

**Freeze procedure (on your approval).**

1. Freeze this document and the analysis code (harness, platform drivers, analysis, verifier) with SHA-256 hashes; record them here and in the repository.
2. Run the confirmatory campaign on H-W1 under the frozen code.
3. Run the separately written verifier over the raw records.
4. Send you the VM package for U1/U2.
5. Analyze H-W1 and VM archives with the same frozen code; report every hypothesis, including inconclusive and negative ones.
6. Restructure the manuscript for Computer Networks around the measurement question.

**This document needs your approval before step 1.** Once you confirm, nothing in §§1–9 changes except by a recorded, dated amendment.

## 11. Final clarifications before freeze (approved items)

**H-P1 statistical tests.** Post-return forwarding is a per-trial binary. For each of the six synchronous platforms the confirmatory test is a one-sided exact binomial test of H0: p ≥ 0.01 against H1: p < 0.01 at α = 0.05, with a Clopper–Pearson 95% interval; 0/100 yields a Clopper–Pearson upper bound of 3.0%, so any p ≥ 0.03 is rejected, and the result is reported as “0/100, 95% CI 0–3.0%” (never as impossibility). For Open vSwitch the test is one-sided exact binomial of H0: p ≤ 0.5 against H1: p > 0.5 (post-return forwarding occurs in a majority of trials), with a Clopper–Pearson interval and the median post-return forwarding duration. The seven tests form Family A and are corrected together by Holm–Bonferroni (§6).

**H-P2 slope equivalence margin.** Slopes are median update-call latency in milliseconds per decade of allowlist size (log10, over 10 → 10,000, i.e. two decades). The two superiority contrasts (iptables-legacy > nftables, nftables > ipset) are one-sided: supported if the 95% bootstrap CI of the slope difference excludes 0. The equivalence contrast (ipset vs eBPF) uses two one-sided tests (TOST): equivalence is declared if the 90% bootstrap CI of (slope\_ipset − slope\_eBPF) lies within ±0.10 ms/decade. Justification: 0.10 ms/decade is twice the 0.05 ms measurement-resolution floor (§2) spread across the measured range, so it is the tightest slope difference distinguishable from zero here. This equivalence classification is also reported at ±0.05 and ±0.20 ms/decade (sensitivity).

**Exact trial counts (final, no ranges).** P1: 100 × 7 = 700. P2: 30 × 4 platforms × 3 sizes = 360. P2c: 30 × 2 platforms × 2 concurrencies = 120. P3: 20 × 2 platforms × 3 orders × 2 transports = 240 on H-W1 (OVS adds 20 × 3 × 2 = 120 on H-W2). A1: 50 × 2 platforms × 3 procedures × 3 rates = 900. A1k: 20 × 2 platforms = 40. On H-W1 the six non-OVS platforms run: P1 600, P2 360, P2c 120, P3 UDP 120, P3 TCP 120, A1 900, A1k 40 = 2,260 confirmatory trials. Open vSwitch (P1 100, P3 120 = 220) runs on H-W2. The UDP cells (2,140) use the validated harness; the TCP-P3 cells use a TCP-probe variant of the harness, added and validated before those cells run. Fixed probe windows: P1/P2 1.0 s window, revocation at a uniform 0.4–0.6 s; A1 2.0 s window, revocation at 0.8–1.0 s; A1k 20 s window. These window values are frozen with the protocol.

**No cross-host causal claims (directive).** H-W1 (2 vCPU) and H-W2 (4 vCPU) differ in CPU count, kernel build and virtualization layer at once. Any difference between them is reported as a host difference bundling all three; CPU count is never named as the cause without a controlled single-variable experiment, which is out of scope here.

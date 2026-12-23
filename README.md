# EviGuard V14 — Cross-Platform Measurement of Access-Revocation Enforcement in Linux Packet Filters

Reproducibility repository for the paper *How Linux Packet Filters Enforce Access
Revocation: A Cross-Platform Measurement of Update Cost, Ordering, and
Connection-Tracking Reliability* (targeted to **Computer Networks**, Elsevier).

This is the **principal research contribution** of the EviGuard project. It
contains the frozen pre-registered protocol, the measurement harness, the analysis
and exclusion-audit code, the complete raw and processed experimental records, the
full-data and protocol-compliant analyses, the publication figures, and SHA-256
integrity manifests needed to reproduce every number in the paper.

**Availability.** The measurement harness, frozen experimental protocols, analysis
scripts, raw and processed experimental records, publication figures, and
protocol-compliance sensitivity analyses are publicly available in this repository.
SHA-256 integrity manifests and reproduction instructions are provided to support
independent verification and replication of the reported findings.

## What the study measures

Access-revocation enforcement across **six Linux filtering configurations** —
nftables via libnftables, nftables via the nft CLI, iptables-legacy (x_tables),
ipset, and eBPF at the tc and XDP hooks — on an instrumented testbed with in-kernel
ground truth (XDP ingress and tc egress observers on one monotonic clock).

- **Trials.** 3,800 recorded trials; **3,792 protocol-compliant** (eight fixed-rate
  trials were retrospectively found to violate the frozen sender-gap exclusion
  criterion — see `CORRECTIONS_V14.1.md` and `harness/exclusion_audit.py`). The
  full-data and protocol-compliant analyses agree on every confirmatory result.
- **Cross-host scope.** Enforcement ordering (P1) and revocation reliability
  (A1, A1k) were reproduced on a second host and kernel; update-cost scaling
  (P2, P2c) and stateful retention (P3) were characterized on one host (H-W1).

### Principal findings

- **Update-cost scaling is structural.** Revoking one host costs 2.1 ms/decade of
  allowlist size on iptables-legacy; nftables is intermediate (0.62); ipset and the
  eBPF map are approximately flat over the tested range (0.009 and 0.001).
- **No post-return forwarding was observed.** No filter forwarded a packet after
  the update call returned (0 of 1,200 traced trials, two hosts; two-sided 95%
  Clopper–Pearson upper limit 3.6% per cell). Reported as an observed ordering of
  packet events at the probe's nominal spacing — not a sub-probe atomicity
  guarantee, and statistically bounded rather than a universal property.
- **The conntrack flush is unreliable; drop-then-flush is not.** A drop-free flush
  leaked revoked traffic in up to 9/50 trials under load; inserting a drop before
  the flush forwarded no packet after the procedure in 0/600.

### Principal limitations

Virtualized single-host testbeds (network namespaces per host); UDP and a single
established TCP connection (no many-connection concurrency or application layer);
Open vSwitch could not be exercised and was removed (the asynchronous
software-revalidation case is unresolved); iptables-nft (the nft-backed iptables
interface) was not evaluated; the pre-registered H-P1 test is bounded but
underpowered at the 1% threshold. See the manuscript's Limitations section.

## Repository layout

```
preregistration/   Frozen protocol (PROTOCOL_V14_frozen.md), hashed before the runs
harness/           Measurement harness, platform drivers, analysis, stats, exclusion audit
  stats_v14.py       Confirmatory statistics (CIs, TOST, Holm) -> results/stats_v14.json
  exclusion_audit.py Sender-gap exclusion-criterion audit (reproduces the 8-trial finding)
results/           Primary-host records (results.jsonl), stats_v14.json, gaps_summary.json
results_tcp/       TCP stateful-retention records
results_u2/        Second-host replication records (P1, A1, A1k)
figures/           Publication figures (PNG + vector PDF/SVG) + make_figs.py
submission/        Manuscript (.docx + .pdf), supplementary, highlights, cover letter, reports
CORRECTIONS_*.md   Point-by-point records of each correction round (M01-M10, V14.1-V14.3)
docs/              toolchain notes
SHA256SUMS, MANIFEST_SHA256   integrity manifest of the curated distribution (316 files)
RAW_TREE_SHA256               integrity manifest of the raw per-trial captures (8,560 files)
```

## Software requirements

Linux host with root and network-namespace support; `clang`/`libbpf` for the eBPF
observer; `nftables`, `iptables-legacy`, `ipset`; Python 3 with `numpy` and
`scipy`; `gcc`. (Open vSwitch is referenced by a driver script but could not be
exercised in our environment and is not required to reproduce the reported results.)

## Reproduce

```bash
cd harness
clang -O2 -g -target bpf -I/usr/include/$(uname -m)-linux-gnu -c obs.bpf.c -o obs.bpf.o
gcc -O2 -o obsd obsd.c -lbpf && gcc -O2 -o probe probe.c && gcc -O2 -o echo echo.c && gcc -O2 -o tcp_echo tcp_echo.c
sudo python3 campaign_v14.py ../results_repro 999999   # fresh campaign (new seed)
python3 analyze_v14.py                                  # analyze
python3 stats_v14.py                                    # confirmatory statistics
python3 exclusion_audit.py                              # exclusion-criterion audit
python3 ../figures/make_figs.py                         # figures
```

The `results/*` files are the frozen confirmatory outputs; every reported number is
recomputed from the raw per-trial records by the frozen analysis code, with
raw-data integrity confirmed by the SHA-256 manifests.

## Integrity

Verify the curated distribution and the raw tree:

```bash
sha256sum -c SHA256SUMS        # 316 curated files
sha256sum -c RAW_TREE_SHA256   # 8,560 raw per-trial files
```

`MANIFEST_SHA256` is the hash of `SHA256SUMS`. The protocol, hypotheses,
experimental matrix, analysis code, and exclusion/stopping rules were frozen with
SHA-256 before any confirmatory trial (see `preregistration/` and `FROZEN.md`).

## Use of AI and computational tools

The harness, platform and observer programs, analysis, statistics, and
exclusion-audit code, and the experimental campaigns were developed and executed
with the assistance of an AI system under the author's direction; the author defined
the research questions, approved the pre-registered design before the confirmatory
runs, and reviewed and verified the results. All experiments are real measurements
on the described testbeds, and all reported numbers are recomputed from the raw
records by the frozen analysis code.

## License

MIT (see LICENSE).

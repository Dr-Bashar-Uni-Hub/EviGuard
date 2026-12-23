# EviGuard V14 — Reproducibility Release

**Release tag:** `v14.0`
**Study:** *How Linux Packet Filters Enforce Access Revocation: A Cross-Platform
Measurement of Update Cost, Ordering, and Connection-Tracking Reliability*
**Target venue:** Computer Networks (Elsevier)

This is a frozen reproducibility snapshot of the final V14 Computer Networks study.
It supersedes, but does not delete, the earlier EviGuard DHCP/nftables material,
which is preserved as historical releases.

## Contents

- `preregistration/` — frozen protocol (SHA-256 hashed before the confirmatory runs)
- `harness/` — measurement harness, platform drivers, analysis (`analyze_v14.py`),
  statistics (`stats_v14.py`), exclusion audit (`exclusion_audit.py`)
- `results/`, `results_tcp/`, `results_u2/` — complete raw and processed records
- `results/stats_v14.json` — machine-readable full-data statistics
- Full-data and protocol-compliant (n = 3,792) analyses (manuscript + Supplement S8)
- `figures/` — publication figures (PNG + vector PDF/SVG) and generator
- `submission/` — manuscript (.docx + .pdf), supplementary, highlights, cover letter,
  consistency reports
- `SHA256SUMS` (316 curated files), `RAW_TREE_SHA256` (8,560 raw files),
  `MANIFEST_SHA256`

## Integrity (fill in at tag time)

After the final files are in place, record the manifest hash so the release is
independently checkable:

```
MANIFEST_SHA256 = <contents of MANIFEST_SHA256>
```

Verify with:

```bash
sha256sum -c SHA256SUMS
sha256sum -c RAW_TREE_SHA256
sha256sum SHA256SUMS   # compare to MANIFEST_SHA256
```

## Scope recorded in this release

- Six Linux filtering configurations; 3,800 recorded trials, 3,792 protocol-compliant.
- Enforcement ordering and reliability reproduced on two hosts; scaling and retention
  on one host.
- Virtualized testbeds; UDP + single TCP connection; Open vSwitch and iptables-nft
  not evaluated. See the manuscript Limitations section.

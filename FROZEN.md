# EviGuard V14 — Frozen confirmatory protocol and analysis code

Frozen: 2026-12-18. Target: Computer Networks (Elsevier).
Authoritative protocol: preregistration/PROTOCOL_V14_frozen.md
(exported from the Claude Doc rev 13; the live doc is the same text).

This freeze fixes the hypotheses (H-P1, H-P2, H-P3, H-A1), the experimental
matrix, exact trial counts, statistics, exclusion/replacement/stopping rules,
and the analysis code below. No confirmatory result precedes this freeze.

Harness:
- obs.bpf.c / obsd.c : in-kernel XDP+tc observers and eBPF enforcement.
- probe.c / echo.c   : UDP sequence-numbered prober and echo server.
- platforms.py       : nftables(lib/cli), iptables-legacy, ipset, eBPF(tc/xdp) drivers.
- stateful.py        : conntrack rulesets + revocation procedures (P3, A1).
- topo.py            : three-namespace gateway topology.
- p1.py / a1.py      : P1/P2 and P3/A1 trial runners (frozen windows).
- campaign_v14.py    : resumable, budgeted confirmatory runner.
- ovs_up.sh / ovs_driver.sh / ovs_validate.sh : Open vSwitch driver (U1, VM).
- bpfsys.py          : in-process bpf() map wrapper.

Pending harness item (declared, not yet frozen-complete): TCP-probe variant for
the P3 TCP cells, to be added and validated before those cells run.

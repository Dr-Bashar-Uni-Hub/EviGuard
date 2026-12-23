# EviGuard V14 — confirmatory results summary (UDP + TCP, two hosts)

Frozen protocol: preregistration/PROTOCOL_V14_frozen.md. Zero errors across all campaigns.

## H-P1 enforcement ordering — SUPPORTED on both hosts
All 6 platforms: 0/100 packets forwarded after update-call return (95% CI 0-3.6%), all monotone,
on H-W1 (2-vCPU, k6.18) and H-W2 (4-vCPU, k7.0). Cutover ordering identical on both hosts:
eBPF-tc < eBPF-xdp < nftables-lib < ipset ~ iptables < nft-CLI.

## H-P2 differential update-cost scaling — SUPPORTED (H-W1)
Slope (ms per decade of allowlist size): iptables 2.12 > nftables 0.62 > ipset 0.009 ~ eBPF 0.001.
Ordered contrast iptables > nftables > ipset ~ eBPF as pre-registered.

## H-P3 stateful retention — SUPPORTED, UDP and TCP
Established-first retains the revoked flow 20/20 on nftables and iptables, for UDP and TCP.
Source-first and stateless cut over 0/20. (OVS: pending kernel-datapath run on the VM.)

## A1 conntrack reliability (secondary) — rate- and host-dependent; defense robust
Drop-free flush leaks more at higher reply rate and more on H-W2:
  iptables flush 10000pps: 2/50 (H-W1), 5/50 (H-W2)
  nftables flush 10000pps: 0/50 (H-W1), 9/50 (H-W2)
Drop-then-flush: 0/50 on both hosts, all rates. Keep-alive: 20/20 both hosts.
Host difference bundles CPU count, kernel version and configuration; not attributed to CPU count.

## Trial totals
H-W1 UDP 2,140 + TCP-P3 120 = 2,260. H-W2 (U2) 1,540. OVS (U1) pending.

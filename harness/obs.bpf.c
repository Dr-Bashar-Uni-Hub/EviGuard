// EviGuard V14 observers and eBPF enforcement programs.
// Ingress observer (XDP), egress observer (tc), eBPF enforcement (tc ingress or XDP).
#include <linux/bpf.h>
#include <linux/if_ether.h>
#include <linux/ip.h>
#include <linux/udp.h>
#include <linux/in.h>
#include <linux/pkt_cls.h>
#include <bpf/bpf_helpers.h>
#include <bpf/bpf_endian.h>
#define PROBE_PORT 9000
struct rec { __u64 ts; __u32 seq; __u32 saddr; __u8 point; __u8 verdict; __u16 pad; };
struct { __uint(type, BPF_MAP_TYPE_RINGBUF); __uint(max_entries, 1 << 24); } rb SEC(".maps");
struct { __uint(type, BPF_MAP_TYPE_HASH); __uint(max_entries, 65536); __type(key, __u32); __type(value, __u8); } allow SEC(".maps");
// returns 1 if probe; fills seq and saddr
static __always_inline int parse(void *data, void *end, __u32 *seq, __u32 *saddr) {
  struct ethhdr *e = data; if ((void *)(e + 1) > end) return 0;
  if (e->h_proto != bpf_htons(ETH_P_IP)) return 0;
  struct iphdr *ip = (void *)(e + 1); if ((void *)(ip + 1) > end) return 0;
  *saddr = ip->saddr;
  if (ip->protocol != IPPROTO_UDP || ip->ihl != 5) return -1;
  struct udphdr *u = (void *)(ip + 1); if ((void *)(u + 1) > end) return -1;
  if (u->dest != bpf_htons(PROBE_PORT)) return -1;
  __u32 *p = (void *)(u + 1); if ((void *)(p + 1) > end) return -1;
  *seq = bpf_ntohl(*p); return 1; }
static __always_inline void logrec(__u32 seq, __u32 saddr, __u8 point, __u8 verdict) {
  struct rec *r = bpf_ringbuf_reserve(&rb, sizeof(*r), 0); if (!r) return;
  r->ts = bpf_ktime_get_ns(); r->seq = seq; r->saddr = saddr; r->point = point; r->verdict = verdict; r->pad = 0;
  bpf_ringbuf_submit(r, 0); }
static __always_inline int allowed(void *data, void *end) {
  struct ethhdr *e = data; if ((void *)(e + 1) > end) return 1;
  if (e->h_proto != bpf_htons(ETH_P_IP)) return 1;            // non-IP (ARP) passes
  struct iphdr *ip = (void *)(e + 1); if ((void *)(ip + 1) > end) return 1;
  __u32 s = ip->saddr; return bpf_map_lookup_elem(&allow, &s) ? 1 : 0; }
SEC("xdp") int xdp_observe(struct xdp_md *x) {
  void *d = (void *)(long)x->data, *e = (void *)(long)x->data_end; __u32 seq, sa;
  if (parse(d, e, &seq, &sa) == 1) logrec(seq, sa, 0, 1); return XDP_PASS; }
SEC("xdp") int xdp_enforce(struct xdp_md *x) {
  void *d = (void *)(long)x->data, *e = (void *)(long)x->data_end; __u32 seq, sa;
  int ok = allowed(d, e);
  if (parse(d, e, &seq, &sa) == 1) logrec(seq, sa, 0, ok);
  return ok ? XDP_PASS : XDP_DROP; }
SEC("tc") int tc_enforce(struct __sk_buff *s) {
  void *d = (void *)(long)s->data, *e = (void *)(long)s->data_end;
  return allowed(d, e) ? TC_ACT_OK : TC_ACT_SHOT; }
SEC("tc") int tc_egress_observe(struct __sk_buff *s) {
  void *d = (void *)(long)s->data, *e = (void *)(long)s->data_end; __u32 seq, sa;
  if (parse(d, e, &seq, &sa) == 1) logrec(seq, sa, 1, 1); return TC_ACT_OK; }
char LICENSE[] SEC("license") = "GPL";

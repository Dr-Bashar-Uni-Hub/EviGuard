// Loader: obsd <netns_path> <mode: observe|xdp|tc> <xdp_flags: generic|native> <in_dev> <out_dev> <out_file> <pin_dir>
// Attaches ingress XDP (observer or enforcement), tc egress observer, optional tc ingress enforcement;
// pins the allow map at <pin_dir>/allow; streams ring-buffer records to <out_file> until SIGTERM.
#define _GNU_SOURCE
#include <bpf/libbpf.h>
#include <bpf/bpf.h>
#include <linux/if_link.h>
#include <net/if.h>
#include <sched.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <unistd.h>
static volatile int stop = 0; static FILE *out; static long nrec = 0;
static void on_sig(int s) { stop = 1; }
static int on_rec(void *ctx, void *data, size_t sz) { fwrite(data, sz, 1, out); nrec++; return 0; }
int main(int argc, char **argv) {
  if (argc < 8) { fprintf(stderr, "usage\n"); return 2; }
  const char *ns = argv[1], *mode = argv[2], *xf = argv[3], *in = argv[4], *ou = argv[5], *of = argv[6], *pin = argv[7];
  int fd = open(ns, O_RDONLY); if (fd < 0 || setns(fd, CLONE_NEWNET)) { perror("setns"); return 1; }
  struct bpf_object *obj = bpf_object__open_file("obs.bpf.o", NULL); if (!obj || bpf_object__load(obj)) { fprintf(stderr, "load failed\n"); return 1; }
  int ifin = if_nametoindex(in), ifout = if_nametoindex(ou); if (!ifin || !ifout) { fprintf(stderr, "no dev\n"); return 1; }
  char p[256]; snprintf(p, sizeof p, "%s/allow", pin); unlink(p);
  if (bpf_map__pin(bpf_object__find_map_by_name(obj, "allow"), p)) { fprintf(stderr, "pin failed\n"); return 1; }
  __u32 flags = strcmp(xf, "native") == 0 ? XDP_FLAGS_DRV_MODE : XDP_FLAGS_SKB_MODE;
  const char *xprog = strcmp(mode, "xdp") == 0 ? "xdp_enforce" : "xdp_observe";
  int xfd = bpf_program__fd(bpf_object__find_program_by_name(obj, xprog));
  if (bpf_xdp_attach(ifin, xfd, flags, NULL)) { fprintf(stderr, "xdp attach failed\n"); return 1; }
  DECLARE_LIBBPF_OPTS(bpf_tc_hook, he, .ifindex = ifout, .attach_point = BPF_TC_EGRESS);
  bpf_tc_hook_create(&he);
  DECLARE_LIBBPF_OPTS(bpf_tc_opts, oe, .prog_fd = bpf_program__fd(bpf_object__find_program_by_name(obj, "tc_egress_observe")));
  if (bpf_tc_attach(&he, &oe)) { fprintf(stderr, "tc egress attach failed\n"); return 1; }
  DECLARE_LIBBPF_OPTS(bpf_tc_hook, hi, .ifindex = ifin, .attach_point = BPF_TC_INGRESS);
  DECLARE_LIBBPF_OPTS(bpf_tc_opts, oi, .prog_fd = bpf_program__fd(bpf_object__find_program_by_name(obj, "tc_enforce")));
  int tcin = strcmp(mode, "tc") == 0;
  if (tcin) { bpf_tc_hook_create(&hi); if (bpf_tc_attach(&hi, &oi)) { fprintf(stderr, "tc ingress attach failed\n"); return 1; } }
  out = fopen(of, "wb"); signal(SIGTERM, on_sig); signal(SIGINT, on_sig);
  struct ring_buffer *rb = ring_buffer__new(bpf_map__fd(bpf_object__find_map_by_name(obj, "rb")), on_rec, NULL, NULL);
  printf("READY\n"); fflush(stdout);
  while (!stop) ring_buffer__poll(rb, 50);
  ring_buffer__consume(rb); fclose(out);
  bpf_xdp_detach(ifin, flags, NULL); oe.prog_fd = oe.prog_id = 0; oe.flags = 0; bpf_tc_detach(&he, &oe);
  if (tcin) { oi.prog_fd = oi.prog_id = 0; oi.flags = 0; bpf_tc_detach(&hi, &oi); }
  unlink(p); fprintf(stderr, "records %ld\n", nrec); return 0; }

"""Controller, run inside the gateway netns: configure platform, then revoke at an absolute monotonic time.
usage: ctl.py <platform> <n_extra> <t_revoke_ns> <ips_to_revoke comma>  -> prints JSON {t_call, t_ret}"""
import sys, time, json
from platforms import configure, Revoker
plat, n_extra, t_rev, ips = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4].split(",")
if t_rev == 0:
    configure(plat, n_extra, clients=ips); print(json.dumps({"configured": True})); sys.exit(0)
r = Revoker(plat)
while time.clock_gettime_ns(time.CLOCK_MONOTONIC) < t_rev - 2_000_000: time.sleep(0.001)
while time.clock_gettime_ns(time.CLOCK_MONOTONIC) < t_rev: pass
t0, t1 = r.revoke(ips)
print(json.dumps({"t_call": t0, "t_ret": t1}))

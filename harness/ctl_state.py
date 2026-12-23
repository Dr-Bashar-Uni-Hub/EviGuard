"""usage: ctl_state.py <platform> <order> <proc> <t_revoke_ns|0> [transport]"""
import sys, json, time
from stateful import configure, Procedure
pl, order, proc, t = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); tr = sys.argv[5] if len(sys.argv) > 5 else "udp"
if t == 0: configure(pl, order, tr); print("{}"); sys.exit(0)
p = Procedure(pl, proc)
while time.clock_gettime_ns(time.CLOCK_MONOTONIC) < t - 2_000_000: time.sleep(0.001)
while time.clock_gettime_ns(time.CLOCK_MONOTONIC) < t: pass
print(json.dumps({"steps": p.run()}))

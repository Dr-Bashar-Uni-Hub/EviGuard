#!/bin/bash
# OVS P3 retention campaign on the kernel datapath (system OVS). Self-diagnosing.
# Pre-flight forwarding check, then 20 trials x 3 orders. Writes results_ovs.jsonl.
# Set OVS_DP=netdev only for local userspace testing. On the VM leave it unset (defaults to system).
set -u; H="$(cd "$(dirname "$0")" && pwd)"; DP=${OVS_DP:-system}
OUT="$H/../results_ovs"; mkdir -p "$OUT"; RJ="$OUT/results_ovs.jsonl"; : > "$RJ"
echo "[OVS-P3] datapath=$DP  ovs=$(ovs-vswitchd --version | head -1)"
# pre-flight: configure est_first, confirm forwarding works before spending trials
OVS_DP=$DP bash "$H/ovs_p3.sh" est_first >/dev/null 2>&1 || { echo "[OVS-P3] FAIL: bridge/flow setup failed"; exit 1; }
ip netns exec sO "$H/tcp_echo" >/dev/null 2>&1 & E=$!; sleep 0.3
FW=$(ip netns exec cO python3 -c "
import socket,time
s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);s.settimeout(0.5);s.bind(('0.0.0.0',0));ok=0
for i in range(10):
 s.sendto(b'x'*32,('10.10.0.2',9000))
 try: s.recvfrom(64);ok+=1
 except: pass
print(ok)" 2>/dev/null); kill $E 2>/dev/null
echo "[OVS-P3] pre-flight echoes: ${FW:-0}/10"
if [ "${FW:-0}" -lt 5 ]; then echo "[OVS-P3] FAIL: forwarding not working on $DP datapath; cannot run OVS P3 here."; exit 2; fi
echo "[OVS-P3] forwarding OK; running 20 trials x 3 orders"
for order in est_first src_first stateless; do
  for t in $(seq 1 20); do
    OVS_DP=$DP bash "$H/ovs_p3.sh" $order >/dev/null 2>&1
    ip netns exec sO "$H/tcp_echo" >/dev/null 2>&1 & E=$!; sleep 0.2
    ip netns exec cO python3 "$H/ovs_p3.py" 10.10.0.2 500 2.0 1.0 "$OUT/t.json" >/dev/null 2>&1 &
    P=$!; sleep 1.0; ovs-ofctl del-flows br0 "table=1,ip,nw_src=10.9.0.2" 2>/dev/null
    wait $P; kill $E 2>/dev/null
    python3 -c "import json;r=json.load(open('$OUT/t.json'));r.update(platform='ovs',order='$order',trial=$t);print(json.dumps(r))" >> "$RJ"
  done
  echo "[OVS-P3] $order: $(python3 -c "import json;print(sum(json.loads(l)['retained'] for l in open('$RJ') if '\"$order\"' in l),'/20')")"
done
ovs-vsctl --if-exists del-br br0; ip netns del cO 2>/dev/null; ip netns del sO 2>/dev/null
echo "[OVS-P3] DONE. Send back: results_ovs/results_ovs.jsonl (or the whole results_ovs folder)"

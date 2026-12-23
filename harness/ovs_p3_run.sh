#!/bin/bash
# One OVS P3 trial: configure order, run probe+echo, revoke at t_rev, report retention.
set -e; order=$1; H="$(cd "$(dirname "$0")" && pwd)"
OVS_DP=${OVS_DP:-system} bash "$H/ovs_p3.sh" $order >/dev/null 2>&1
ip netns exec sO python3 -c "
import socket; s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); s.bind(('0.0.0.0',9000))
while True:
    d,a=s.recvfrom(64); s.sendto(d,a)" &
ECHO=$!; sleep 0.3
ip netns exec cO python3 "$H/ovs_p3.py" 10.10.0.2 500 2.0 1.0 /tmp/ovs_p3_$order.json &
PROBE=$!
sleep 1.0  # revoke at ~1.0s into the 2.0s window
ovs-ofctl del-flows br0 "table=1,ip,nw_src=10.9.0.2" 2>/dev/null
wait $PROBE; kill $ECHO 2>/dev/null
python3 -c "import json; r=json.load(open('/tmp/ovs_p3_$order.json')); print('$order: sent_after=%d recv_after=%d retained=%s'%(r['sent_after'],r['recv_after'],r['retained']))"

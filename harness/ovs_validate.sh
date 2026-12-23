#!/bin/bash
export OVS_RUNDIR=/tmp/ovs
./ovs_up.sh >/dev/null 2>&1
for order in est_first src_first; do
  ./ovs_driver.sh $order >/dev/null 2>&1
  ip netns exec cO ping -c2 -W1 -q 10.10.0.2 >/dev/null 2>&1   # establish conntrack
  ovs-ofctl del-flows br0 "table=1,ip,nw_src=10.9.0.2" >/dev/null 2>&1
  r=$(ip netns exec cO ping -c3 -W1 -q 10.10.0.2 2>/dev/null | grep -oE '[0-9]+ received' | grep -oE '^[0-9]+')
  if [ "$order" = est_first ]; then exp="retain (>0)"; else exp="cutover (0)"; fi
  echo "order=$order: ${r:-0}/3 received after revoke  [expected: $exp]"
done
ovs-appctl --target=/tmp/ovs/vswitchd.ctl exit 2>/dev/null; ovs-appctl --target=/tmp/ovs/ovsdb.ctl exit 2>/dev/null
ip netns del cO 2>/dev/null; ip netns del sO 2>/dev/null

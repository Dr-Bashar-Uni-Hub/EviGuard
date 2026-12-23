#!/bin/bash
# OVS P3 on the kernel datapath via the SYSTEM OVS service (no private ovsdb).
# Set OVS_DP=netdev to validate on the userspace datapath (no kernel module needed).
# usage: ovs_p3.sh <est_first|src_first|stateless>
set -e; order=${1:-est_first}; DP=${OVS_DP:-system}
H="$(cd "$(dirname "$0")" && pwd)"; CLIENT=10.9.0.2; SRV=10.10.0.2
ovs-vsctl --if-exists del-br br0
for n in cO sO; do ip netns del $n 2>/dev/null || true; ip netns add $n; done
ip link del pc 2>/dev/null || true; ip link del ps 2>/dev/null || true
ip link add pc type veth peer name vc; ip link set vc netns cO
ip link add ps type veth peer name vs; ip link set vs netns sO
ip netns exec cO ip addr add 10.9.0.2/16 dev vc; ip netns exec cO ip link set vc up; ip netns exec cO ip link set lo up
ip netns exec sO ip addr add 10.10.0.2/16 dev vs; ip netns exec sO ip link set vs up; ip netns exec sO ip link set lo up
ip netns exec cO ip route add default dev vc; ip netns exec sO ip route add default dev vs
ip netns exec cO ip neigh add 10.10.0.2 lladdr $(ip netns exec sO cat /sys/class/net/vs/address) dev vc nud permanent
ip netns exec sO ip neigh add 10.9.0.2 lladdr $(ip netns exec cO cat /sys/class/net/vc/address) dev vs nud permanent
ip link set pc up; ip link set ps up
ovs-vsctl add-br br0 -- set bridge br0 datapath_type=$DP
ovs-vsctl add-port br0 pc; ovs-vsctl add-port br0 ps
ovs-ofctl del-flows br0
ovs-ofctl add-flow br0 "table=0,priority=10,ip,ct_state=-trk actions=ct(table=1)"
ovs-ofctl add-flow br0 "table=0,priority=5,arp actions=normal"
if [ "$order" = est_first ]; then
  ovs-ofctl add-flow br0 "table=1,priority=20,ip,ct_state=+est actions=normal"
  ovs-ofctl add-flow br0 "table=1,priority=10,ip,nw_src=$CLIENT actions=ct(commit),normal"
  ovs-ofctl add-flow br0 "table=1,priority=1,ip actions=drop"
elif [ "$order" = src_first ]; then
  ovs-ofctl add-flow br0 "table=1,priority=20,ip,nw_src=$CLIENT actions=ct(commit),normal"
  ovs-ofctl add-flow br0 "table=1,priority=10,ip,ct_state=+est actions=normal"
  ovs-ofctl add-flow br0 "table=1,priority=1,ip actions=drop"
else
  ovs-ofctl add-flow br0 "table=1,priority=10,ip,nw_src=$CLIENT actions=normal"
  ovs-ofctl add-flow br0 "table=1,priority=1,ip actions=drop"
fi
echo "OVS P3 configured: order=$order datapath=$DP"

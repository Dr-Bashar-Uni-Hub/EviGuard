#!/bin/bash
# OVS driver: build client/server ports on br0 and install conntrack flows for a given order.
# Validated on the userspace (netdev) datapath here; runs on the kernel datapath on the VM (U1).
set -e
export OVS_RUNDIR=/tmp/ovs
OF() { ovs-ofctl "$@"; }
V() { ovs-vsctl --db=unix:/tmp/ovs/db.sock "$@"; }
CLIENT=10.9.0.2; SRV=10.10.0.2
order=${1:-est_first}
# namespaces + veths into br0
for n in cO sO; do ip netns del $n 2>/dev/null || true; ip netns add $n; done
ip link add pc type veth peer name vc 2>/dev/null || true; ip link set vc netns cO
ip link add ps type veth peer name vs 2>/dev/null || true; ip link set vs netns sO
ip netns exec cO ip addr add 10.9.0.2/16 dev vc; ip netns exec cO ip link set vc up; ip netns exec cO ip link set lo up
ip netns exec sO ip addr add 10.10.0.2/16 dev vs; ip netns exec sO ip link set vs up; ip netns exec sO ip link set lo up
ip netns exec cO ip route add default dev vc; ip netns exec sO ip route add default dev vs
# static neighbours (L2 learning not needed)
ip netns exec cO ip neigh add 10.10.0.2 lladdr $(ip netns exec sO cat /sys/class/net/vs/address) dev vc nud permanent
ip netns exec sO ip neigh add 10.9.0.2 lladdr $(ip netns exec cO cat /sys/class/net/vc/address) dev vs nud permanent
ip link set pc up; ip link set ps up
V add-port br0 pc; V add-port br0 ps
PC=$(OF dump-ports-desc br0 | awk '/pc/{print $1}' | tr -d '()' | head -1)
PS=$(OF dump-ports-desc br0 | awk '/ps/{print $1}' | tr -d '()' | head -1)
OF del-flows br0
# allowlist flow + conntrack ordering. Service = to server. Replies pass by policy.
OF add-flow br0 "table=0,priority=10,ip,ct_state=-trk actions=ct(table=1)"
OF add-flow br0 "table=0,priority=5,arp actions=normal"
if [ "$order" = est_first ]; then
  OF add-flow br0 "table=1,priority=20,ip,ct_state=+est actions=normal"
  OF add-flow br0 "table=1,priority=10,ip,nw_src=$CLIENT actions=ct(commit),normal"
  OF add-flow br0 "table=1,priority=1,ip actions=drop"
elif [ "$order" = src_first ]; then
  OF add-flow br0 "table=1,priority=20,ip,nw_src=$CLIENT actions=ct(commit),normal"
  OF add-flow br0 "table=1,priority=10,ip,ct_state=+est actions=normal"
  OF add-flow br0 "table=1,priority=1,ip actions=drop"
else # stateless
  OF add-flow br0 "table=1,priority=10,ip,nw_src=$CLIENT actions=normal"
  OF add-flow br0 "table=1,priority=1,ip actions=drop"
fi
echo "configured order=$order ports pc=$PC ps=$PS"

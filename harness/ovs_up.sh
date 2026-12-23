#!/bin/bash
# Bring up an OVS userspace (netdev) datapath bridge with conntrack, in the gateway netns.
# Validates the OVS driver here; on the VM (U1) the same flows run on the kernel datapath.
set -e
rm -rf /tmp/ovs; mkdir -p /tmp/ovs/db
export OVS_RUNDIR=/tmp/ovs OVS_DBDIR=/tmp/ovs/db OVS_LOGDIR=/tmp/ovs OVS_PKGDATADIR=/usr/share/openvswitch
ovsdb-tool create /tmp/ovs/db/conf.db /usr/share/openvswitch/vswitch.ovsschema 2>/dev/null
ovsdb-server --remote=punix:/tmp/ovs/db.sock --pidfile=/tmp/ovs/ovsdb.pid --unixctl=/tmp/ovs/ovsdb.ctl --log-file=/tmp/ovs/ovsdb.log --detach >/dev/null 2>&1
export OVS_RUNDIR=/tmp/ovs
ovs-vsctl --db=unix:/tmp/ovs/db.sock --no-wait init
ovs-vswitchd unix:/tmp/ovs/db.sock --pidfile=/tmp/ovs/vswitchd.pid --unixctl=/tmp/ovs/vswitchd.ctl --log-file=/tmp/ovs/vswitchd.log --detach >/dev/null 2>&1
V() { ovs-vsctl --db=unix:/tmp/ovs/db.sock "$@"; }
V add-br br0 -- set bridge br0 datapath_type=netdev
echo "OVS up: $(ovs-vsctl --db=unix:/tmp/ovs/db.sock get bridge br0 datapath_type)"

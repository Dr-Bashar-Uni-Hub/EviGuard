"""Three-namespace gateway topology: client c (10.9.0.2) - gateway g - server s (10.10.0.2)."""
import subprocess, os
def sh(cmd): subprocess.run(cmd, shell=True, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def teardown():
    for n in ("c", "g", "s"): subprocess.run(f"ip netns del {n}", shell=True, stderr=subprocess.DEVNULL)
    subprocess.run("rm -rf /sys/fs/bpf/ev", shell=True)
def setup(n_clients=1):
    teardown()
    for n in ("c", "g", "s"): sh(f"ip netns add {n}")
    sh("ip link add vc type veth peer name vg"); sh("ip link set vc netns c"); sh("ip link set vg netns g")
    sh("ip link add vs type veth peer name vgs"); sh("ip link set vs netns s"); sh("ip link set vgs netns g")
    sh("ip -n c addr add 10.9.0.2/16 dev vc")
    for i in range(1, n_clients): sh(f"ip -n c addr add 10.9.1.{i}/16 dev vc")
    sh("ip -n g addr add 10.9.0.1/16 dev vg"); sh("ip -n g addr add 10.10.0.1/24 dev vgs"); sh("ip -n s addr add 10.10.0.2/24 dev vs")
    for n, d in (("c", "vc"), ("g", "vg"), ("g", "vgs"), ("s", "vs")): sh(f"ip -n {n} link set {d} up")
    for n in ("c", "g", "s"): sh(f"ip -n {n} link set lo up")
    sh("ip -n c route add default via 10.9.0.1"); sh("ip -n s route add default via 10.10.0.1")
    sh("ip netns exec g sysctl -qw net.ipv4.ip_forward=1")
    # static neighbours so ARP never interferes with the revocation window
    subprocess.run("mountpoint -q /sys/fs/bpf || mount -t bpf bpf /sys/fs/bpf; mkdir -p /sys/fs/bpf/ev", shell=True)
def client_ips(n):
    return ["10.9.0.2"] + [f"10.9.1.{i}" for i in range(1, n)]

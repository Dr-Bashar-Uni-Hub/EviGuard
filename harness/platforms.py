"""Platform configuration and revocation operations. All functions run inside the gateway network namespace."""
import subprocess, time
CLIENT = "10.9.0.2"
PIN = "/sys/fs/bpf/ev"
def sh(*a): subprocess.run(a, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
def filler(n):  # extra allowlist entries 10.20.x.y (not the client), to vary allowlist size
    return [f"10.{20 + i // 65025}.{(i // 255) % 255}.{i % 255 + 1}" for i in range(n)]
def configure(platform, n_extra=0, clients=(CLIENT,)):
    allowed = list(clients) + filler(n_extra)
    if platform in ("nftlib", "nftcli"):
        elems = ", ".join(allowed)
        rules = ("table inet f {\n set allow { type ipv4_addr; elements = { " + elems + " } }\n"
                 " chain fw { type filter hook forward priority 0; policy drop; ip saddr @allow accept; }\n}\n")
        subprocess.run(["nft", "-f", "-"], input=rules.encode(), check=True)
    elif platform == "ipt":
        sh("iptables-legacy", "-P", "FORWARD", "DROP")
        body = "*filter\n:INPUT ACCEPT [0:0]\n:FORWARD DROP [0:0]\n:OUTPUT ACCEPT [0:0]\n" + "".join(f"-A FORWARD -s {ip}/32 -j ACCEPT\n" for ip in allowed[::-1]) + "COMMIT\n"
        subprocess.run(["iptables-legacy-restore"], input=body.encode(), check=True)
    elif platform == "ipset":
        body = "create allow hash:ip maxelem 1048576\n" + "".join(f"add allow {ip}\n" for ip in allowed)
        subprocess.run(["ipset", "restore"], input=body.encode(), check=True)
        sh("iptables-legacy", "-P", "FORWARD", "DROP")
        sh("iptables-legacy", "-A", "FORWARD", "-m", "set", "--match-set", "allow", "src", "-j", "ACCEPT")
    elif platform in ("tc", "xdp"):
        from bpfsys import PinnedMap
        m = PinnedMap(f"{PIN}/allow")
        for ip in allowed: m.add(ip)
    else: raise ValueError(platform)
class Revoker:
    """Prepared revocation; revoke(ip) returns (t_call_ns, t_return_ns) on CLOCK_MONOTONIC."""
    def __init__(self, platform):
        self.p = platform
        if platform == "nftlib":
            import nftables; self.nft = nftables.Nftables(); self.nft.set_handle_output(False)
            self.nft.cmd("list set inet f allow")  # warm-up: build the cache before the timed call
        if platform in ("tc", "xdp"):
            from bpfsys import PinnedMap; self.m = PinnedMap(f"{PIN}/allow")
    def cmd(self, ips):
        p = self.p; s = ", ".join(ips)
        if p == "nftcli": return ["nft", f"delete element inet f allow {{ {s} }}"]
        if p == "ipt": return ["sh", "-c", "; ".join(f"iptables-legacy -D FORWARD -s {ip}/32 -j ACCEPT" for ip in ips)] if len(ips) > 1 else ["iptables-legacy", "-D", "FORWARD", "-s", f"{ips[0]}/32", "-j", "ACCEPT"]
        if p == "ipset": return ["sh", "-c", "; ".join(f"ipset del allow {ip}" for ip in ips)] if len(ips) > 1 else ["ipset", "del", "allow", ips[0]]
    def revoke(self, ips):
        p = self.p; c = None if p in ("nftlib", "tc", "xdp") else self.cmd(ips)
        t0 = time.clock_gettime_ns(time.CLOCK_MONOTONIC)
        if p == "nftlib":
            rc, out, err = self.nft.cmd(f"delete element inet f allow {{ {', '.join(ips)} }}")
            if rc: raise RuntimeError(err)
        elif p in ("tc", "xdp"):
            for ip in ips: self.m.delete(ip)
        else:
            subprocess.run(c, check=True)
        t1 = time.clock_gettime_ns(time.CLOCK_MONOTONIC)
        return t0, t1

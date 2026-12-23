"""Stateful gateway rulesets (P3, A1) and revocation procedures. Service traffic = client -> server UDP/TCP port 9000.
Replies pass by policy accept, as in Experiment J and S3."""
import subprocess, time
SRV, CLIENT = "10.10.0.2", "10.9.0.2"
NFT_SVC = f"ip daddr {SRV} meta l4proto {{ tcp, udp }} th dport 9000"
IPT_SVC = ["-d", SRV, "-p", "udp", "--dport", "9000"]
def nft_rules(order):
    est = f"    {NFT_SVC} ct state established,related accept\n"
    allow = f"    {NFT_SVC} ip saddr @allow accept\n    {NFT_SVC} drop\n"
    body = {"est_first": est + allow, "src_first": f"    {NFT_SVC} ip saddr != @allow drop\n" + est + f"    {NFT_SVC} accept\n",
            "stateless": allow}[order]
    return ("flush ruleset\ntable inet f {\n set allow { type ipv4_addr; elements = { " + CLIENT + " } }\n"
            " chain fw { type filter hook forward priority 0; policy accept;\n" + body + " }\n}\n")
def configure(platform, order, transport="udp"):
    svc_ipt = IPT_SVC if transport == "udp" else ["-d", SRV, "-p", "tcp", "--dport", "9000"]
    if platform == "nft":
        subprocess.run(["nft", "-f", "-"], input=nft_rules(order).encode(), check=True)
    elif platform == "ipt":
        subprocess.run(["ipset", "create", "allow", "hash:ip"], check=True); subprocess.run(["ipset", "add", "allow", CLIENT], check=True)
        A = lambda *r: subprocess.run(["iptables-legacy", "-A", "FORWARD", *svc_ipt, *r], check=True)
        if order == "est_first":
            A("-m", "conntrack", "--ctstate", "ESTABLISHED,RELATED", "-j", "ACCEPT"); A("-m", "set", "--match-set", "allow", "src", "-j", "ACCEPT"); A("-j", "DROP")
        elif order == "src_first":
            A("-m", "set", "!", "--match-set", "allow", "src", "-j", "DROP"); A("-m", "conntrack", "--ctstate", "ESTABLISHED,RELATED", "-j", "ACCEPT"); A("-j", "ACCEPT")
        elif order == "stateless":
            A("-m", "set", "--match-set", "allow", "src", "-j", "ACCEPT"); A("-j", "DROP")
def now(): return time.clock_gettime_ns(time.CLOCK_MONOTONIC)
class Procedure:
    """Revocation procedures. 'none': remove from allowlist only. 'flush': remove, then conntrack -D for the client.
    'flush2': remove, flush, wait 10 ms, flush again. 'drop_flush': insert explicit drop for client, remove, flush."""
    def __init__(self, platform, proc):
        self.pl, self.pr = platform, proc
        if platform == "nft":
            import nftables; self.nft = nftables.Nftables(); self.nft.cmd("list ruleset")
    def remove(self):
        if self.pl == "nft":
            rc, o, e = self.nft.cmd(f"delete element inet f allow {{ {CLIENT} }}"); assert rc == 0, e
        else: subprocess.run(["ipset", "del", "allow", CLIENT], check=True)
    def drop(self):
        if self.pl == "nft":
            rc, o, e = self.nft.cmd(f"insert rule inet f fw ip saddr {CLIENT} drop"); assert rc == 0, e
        else: subprocess.run(["iptables-legacy", "-I", "FORWARD", "1", "-s", CLIENT, "-j", "DROP"], check=True)
    def flush(self):
        subprocess.run(["conntrack", "-D", "-s", CLIENT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["conntrack", "-D", "-d", CLIENT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    def run(self):
        steps = []; mark = lambda n: steps.append((n, now()))
        mark("start")
        if self.pr == "drop_flush": self.drop(); mark("drop")
        self.remove(); mark("remove")
        if self.pr in ("flush", "flush2", "drop_flush"): self.flush(); mark("flush")
        if self.pr == "flush2": time.sleep(0.01); self.flush(); mark("flush2")
        return steps

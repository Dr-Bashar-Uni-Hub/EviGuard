"""P1 trial: update semantics on one platform. usage: p1.py <platform> <trial_id> <outdir> [xdp_mode]"""
import subprocess, sys, os, json, time, random, struct, socket
import topo
H = os.path.dirname(os.path.abspath(__file__))
def run_trial(plat, tid, outdir, xdpmode="generic", n_extra=0, n_revoke=1, rng=None, probe_ms=1.0, dur_ms=1000):
    rng = rng or random.Random(tid)
    topo.setup(n_clients=n_revoke)
    ips = topo.client_ips(n_revoke)
    mode = {"tc": "tc", "xdp": "xdp"}.get(plat, "observe")
    raw = os.path.join(outdir, f"{plat}_{tid}"); os.makedirs(raw, exist_ok=True)
    ob = subprocess.Popen([f"{H}/obsd", "/run/netns/g", mode, xdpmode, "vg", "vgs", f"{raw}/rec.bin", "/sys/fs/bpf/ev"],
                          cwd=H, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    assert ob.stdout.readline().strip() == "READY", ob.stderr.read()
    ns = ["nsenter", "--net=/run/netns/g"]
    subprocess.run(ns + ["python3", f"{H}/ctl.py", plat, str(n_extra), "0", ",".join(ips)], cwd=H, check=True, stdout=subprocess.DEVNULL)
    n = int(dur_ms / probe_ms)
    pr = subprocess.Popen(["ip", "netns", "exec", "c", f"{H}/probe", "10.10.0.2", str(int(probe_ms * 1000)), str(n), f"{raw}/probe.log"], stdout=subprocess.PIPE, text=True)
    t_start = int(pr.stdout.readline().split()[1])
    delay_ms = rng.uniform(400, 600)  # frozen: revoke at 0.4-0.6s
    t_rev = t_start + int(delay_ms * 1e6)
    ct = subprocess.run(ns + ["python3", f"{H}/ctl.py", plat, str(n_extra), str(t_rev), ",".join(ips)], cwd=H, capture_output=True, text=True, check=True)
    times = json.loads(ct.stdout); pr.wait(); time.sleep(0.2)
    ob.terminate(); ob.wait()
    meta = {"platform": plat, "trial": tid, "xdpmode": xdpmode, "n_extra": n_extra, "n_revoke": n_revoke, "t_start": t_start, "t_rev_target": t_rev, **times}
    json.dump(meta, open(f"{raw}/meta.json", "w"))
    return analyze(raw)
def analyze(raw):
    meta = json.load(open(f"{raw}/meta.json")); client = struct.unpack("<I", socket.inet_aton("10.9.0.2"))[0]
    ing, egr = {}, {}
    data = open(f"{raw}/rec.bin", "rb").read()
    for off in range(0, len(data), 24):
        ts, seq, sa, pt, vd, _ = struct.unpack_from("<QIIBBH", data, off)
        if sa != client: continue
        (ing if pt == 0 else egr)[seq] = (ts, vd)
    sent = {int(a): int(b) for a, b in (l.split() for l in open(f"{raw}/probe.log"))}
    acc = sorted((ing[s][0], s) for s in ing if s in egr); drp = sorted((ing[s][0], s) for s in ing if s not in egr)
    t_ret, t_call = meta["t_ret"], meta["t_call"]
    last_acc = max((t for t, _ in acc if True), default=None)
    first_drop = min((t for t, _ in drp), default=None)
    res = dict(platform=meta["platform"], trial=meta["trial"], n_sent=len(sent), n_ingress=len(ing), n_egress=len(egr),
               n_accepted=len(acc), n_dropped=len(drp), call_ms=(t_ret - t_call) / 1e6,
               accepts_after_return=sum(1 for t, _ in acc if t > t_ret),
               accepts_after_call=sum(1 for t, _ in acc if t > t_call),
               monotone=(last_acc is None or first_drop is None or last_acc < first_drop),
               last_accept_minus_call_ms=None if last_acc is None else (last_acc - t_call) / 1e6,
               first_drop_minus_call_ms=None if first_drop is None else (first_drop - t_call) / 1e6,
               return_minus_first_drop_ms=None if first_drop is None else (t_ret - first_drop) / 1e6,
               missing_ingress=len(sent) - len(ing), egress_without_ingress=len(set(egr) - set(ing)))
    json.dump(res, open(f"{raw}/result.json", "w")); return res
if __name__ == "__main__":
    import os
    a = sys.argv
    ne = int(os.environ.get("NEXTRA", "0")); nr = int(os.environ.get("NREVOKE", "1"))
    print(json.dumps(run_trial(a[1], int(a[2]), a[3], xdpmode=(a[4] if len(a) > 4 else "generic"), probe_ms=float(a[5]) if len(a) > 5 else 1.0, n_extra=ne, n_revoke=nr)))

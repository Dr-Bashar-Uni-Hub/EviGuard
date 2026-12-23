"""A1-race / P3 trial (UDP). usage: a1.py <platform> <order> <proc> <rate_pps> <trial> <outdir>"""
import subprocess, sys, os, json, time, random, struct, socket
import topo
H = os.path.dirname(os.path.abspath(__file__))
def run_trial(pl, order, proc, rate, tid, outdir, dur_s=2.0, t_rev_s=0.8):
    topo.setup(); raw = os.path.join(outdir, f"{pl}_{order}_{proc}_{rate}_{tid}"); os.makedirs(raw, exist_ok=True)
    ns = ["nsenter", "--net=/run/netns/g"]
    subprocess.run(ns + ["python3", f"{H}/ctl_state.py", pl, order, proc, "0"], cwd=H, check=True, stdout=subprocess.DEVNULL)
    ec = subprocess.Popen(["ip", "netns", "exec", "s", f"{H}/echo"], stdout=subprocess.PIPE, text=True); assert ec.stdout.readline().strip() == "READY"
    ob = subprocess.Popen([f"{H}/obsd", "/run/netns/g", "observe", "generic", "vg", "vgs", f"{raw}/rec.bin", "/sys/fs/bpf/ev"], cwd=H, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    assert ob.stdout.readline().strip() == "READY"
    iv_us = int(1e6 / rate); n = int(dur_s * rate)
    pr = subprocess.Popen(["ip", "netns", "exec", "c", f"{H}/probe", "10.10.0.2", str(iv_us), str(n), f"{raw}/probe.log"], stdout=subprocess.PIPE, text=True)
    t_start = int(pr.stdout.readline().split()[1]); rng = random.Random(tid * 7919 + rate)
    t_rev = t_start + int((t_rev_s + rng.uniform(0, 0.2)) * 1e9)  # frozen: revoke at 0.8-1.0s
    ct = subprocess.run(ns + ["python3", f"{H}/ctl_state.py", pl, order, proc, str(t_rev)], cwd=H, capture_output=True, text=True, check=True)
    steps = json.loads(ct.stdout)["steps"]; pr.wait(); time.sleep(0.2)
    ctd = subprocess.run(["ip", "netns", "exec", "g", "conntrack", "-L"], capture_output=True, text=True).stdout
    ob.terminate(); ob.wait(); ec.terminate()
    meta = dict(platform=pl, order=order, proc=proc, rate=rate, trial=tid, t_start=t_start, steps=steps, dur_s=dur_s, conntrack_after=ctd)
    json.dump(meta, open(f"{raw}/meta.json", "w")); return analyze(raw)
def analyze(raw):
    m = json.load(open(f"{raw}/meta.json")); client = struct.unpack("<I", socket.inet_aton("10.9.0.2"))[0]
    ing, egr = {}, {}; d = open(f"{raw}/rec.bin", "rb").read()
    for off in range(0, len(d), 24):
        ts, seq, sa, pt, vd, _ = struct.unpack_from("<QIIBBH", d, off)
        if sa == client: (ing if pt == 0 else egr)[seq] = ts
    st = dict((k, v) for k, v in m["steps"]); t0, t_done = st["start"], m["steps"][-1][1]
    acc_after = sorted(ing[s] for s in egr if s in ing and ing[s] > t_done)
    last_ing = max(ing.values())
    res = dict(platform=m["platform"], order=m["order"], proc=m["proc"], rate=m["rate"], trial=m["trial"],
               procedure_ms=(t_done - t0) / 1e6, n_ingress=len(ing), n_egress=len(egr),
               forwarded_after_procedure=len(acc_after), sent_after_procedure=sum(1 for t in ing.values() if t > t_done),
               retained=bool(acc_after) and acc_after[-1] > last_ing - 50_000_000,   # still forwarding in the final 50 ms
               last_forward_after_done_ms=(acc_after[-1] - t_done) / 1e6 if acc_after else None,
               first_drop_after_start_ms=None)
    drops = sorted(ing[s] for s in ing if s not in egr and ing[s] > t0)
    if drops: res["first_drop_after_start_ms"] = (drops[0] - t0) / 1e6
    json.dump(res, open(f"{raw}/result.json", "w")); return res
if __name__ == "__main__":
    a = sys.argv; print(json.dumps(run_trial(a[1], a[2], a[3], int(a[4]), int(a[5]), a[6])))

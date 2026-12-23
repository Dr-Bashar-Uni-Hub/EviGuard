"""EviGuard V14 confirmatory campaign runner. Resumable, wall-clock-budgeted, deterministic.
Reads the frozen cell manifest, runs trials, appends to results.jsonl, tracks per-cell progress.
usage: campaign_v14.py <outdir> <budget_seconds>"""
import sys, os, json, time, random
import p1, a1


def cells():
    C = []
    # P1: 100 x 7 platforms
    for pl in ["nftlib", "nftcli", "ipt", "ipset", "tc", "xdp"]:
        C.append(("P1", dict(platform=pl), 100))
    # P2: 30 x 4 platforms x 3 sizes
    for pl in ["nftlib", "ipt", "ipset", "tc"]:
        for sz in [10, 1000, 10000]:
            C.append(("P2", dict(platform=pl, size=sz), 30))
    # P2c: 30 x 2 platforms x 2 concurrencies
    for pl in ["nftlib", "tc"]:
        for nr in [1, 32]:
            C.append(("P2c", dict(platform=pl, n_revoke=nr), 30))
    # P3: 20 x 2 platforms x 3 orders x 2 transports (UDP only here; TCP exploratory handled separately)
    for pl in ["nft", "ipt"]:
        for order in ["est_first", "src_first", "stateless"]:
            C.append(("P3", dict(platform=pl, order=order, transport="udp"), 20))
    # A1: 50 x 2 platforms x 3 procs x 3 rates
    for pl in ["nft", "ipt"]:
        for proc in ["none", "flush", "drop_flush"]:
            for rate in [100, 1000, 10000]:
                C.append(("A1", dict(platform=pl, proc=proc, rate=rate), 50))
    # A1k: 20 x 2 platforms (keep-alive, 20s window)
    for pl in ["nft", "ipt"]:
        C.append(("A1k", dict(platform=pl), 20))
    return C

def key(exp, cond): return exp + ":" + ",".join(f"{k}={cond[k]}" for k in sorted(cond))

def run_one(exp, cond, tid, RAW):
    cdir = os.path.join(RAW, key(exp, cond).replace(":", "_").replace(",", "_").replace("=", ""))
    if exp == "P1":
        return p1.run_trial(cond["platform"], tid, cdir, xdpmode="generic", n_extra=0, n_revoke=1, probe_ms=0.1)
    if exp == "P2":
        return p1.run_trial(cond["platform"], tid, cdir, n_extra=cond["size"], probe_ms=0.1)
    if exp == "P2c":
        return p1.run_trial(cond["platform"], tid, cdir, n_extra=1000, n_revoke=cond["n_revoke"], probe_ms=0.1)
    if exp == "P3":
        return a1.run_trial(cond["platform"], cond["order"], "none", 500, tid, cdir)
    if exp == "A1":
        return a1.run_trial(cond["platform"], "est_first", cond["proc"], cond["rate"], tid, cdir)
    if exp == "A1k":
        return a1.run_trial(cond["platform"], "est_first", "none", 500, tid, cdir, dur_s=20.0, t_rev_s=1.0)

def main():
    OUT = sys.argv[1]; BUDGET = float(sys.argv[2]) if len(sys.argv) > 2 else 540
    os.makedirs(OUT, exist_ok=True)
    RESULTS = os.path.join(OUT, "results.jsonl"); PROG = os.path.join(OUT, "progress.json")
    RAW = os.path.join(OUT, "raw"); os.makedirs(RAW, exist_ok=True)
    prog = json.load(open(PROG)) if os.path.exists(PROG) else {}
    t_end = time.time() + BUDGET; did = 0
    out = open(RESULTS, "a")
    for exp, cond, n in cells():
        k = key(exp, cond); done = prog.get(k, 0)
        while done < n:
            if time.time() > t_end:
                json.dump(prog, open(PROG, "w")); out.close()
                print(json.dumps(dict(status="budget_reached", did=did, next=k, next_done=done))); return
            tid = 1000 + done
            try:
                r = run_one(exp, cond, tid, RAW); r["_exp"] = exp; r["_cond"] = cond; r["_tid"] = tid
                out.write(json.dumps(r) + "\n"); out.flush()
            except Exception as e:
                out.write(json.dumps(dict(_exp=exp, _cond=cond, _tid=tid, _error=str(e)[:200])) + "\n"); out.flush()
            done += 1; did += 1; prog[k] = done
        json.dump(prog, open(PROG, "w"))
    json.dump(prog, open(PROG, "w")); out.close()
    print(json.dumps(dict(status="complete", did=did)))

if __name__ == "__main__":
    import topo; topo.teardown()
    main()

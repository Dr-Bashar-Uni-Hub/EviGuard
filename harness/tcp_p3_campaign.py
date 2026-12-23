"""TCP-P3 confirmatory: 2 platforms x 3 orders x 20 trials = 120. Appends to results_tcp.jsonl."""
import json, os, sys, tcp_p3
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
rf=os.path.join(OUT,"results_tcp.jsonl"); done=set()
if os.path.exists(rf):
    for l in open(rf):
        r=json.loads(l); done.add((r['platform'],r['order'],r['trial']))
out=open(rf,"a")
for pl in ["nft","ipt"]:
    for order in ["est_first","src_first","stateless"]:
        for t in range(1,21):
            if (pl,order,t) in done: continue
            try: r=tcp_p3.run_trial(pl,order,t,os.path.join(OUT,"raw"))
            except Exception as e: r=dict(platform=pl,order=order,trial=t,_error=str(e)[:150])
            out.write(json.dumps(r)+"\n"); out.flush()
            import subprocess; subprocess.run("pkill -9 -f tcp_echo",shell=True,stderr=subprocess.DEVNULL)
print("TCP-P3 done")

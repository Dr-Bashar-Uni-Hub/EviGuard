"""TCP P3 retention trial. Opens one TCP connection client->server:9000, streams 32-byte records,
server echoes; revokes mid-stream (established-first should retain the connection). Retention measured
from client-received echoes for records sent after revocation. usage: tcp_p3.py <platform> <order> <trial> <outdir>"""
import socket, sys, os, json, time, threading, subprocess, random
import topo
H = os.path.dirname(os.path.abspath(__file__))
def mono(): return time.clock_gettime(time.CLOCK_MONOTONIC)
def run_trial(pl, order, tid, outdir, dur_s=2.0, t_rev_s=0.8, rate=500):
    topo.setup(); raw=os.path.join(outdir,f"{pl}_{order}_{tid}"); os.makedirs(raw,exist_ok=True)
    ns=["nsenter","--net=/run/netns/g"]
    subprocess.run(ns+["python3",f"{H}/ctl_state.py",pl,order,"none","0","tcp"],cwd=H,check=True,stdout=subprocess.DEVNULL)
    ec=subprocess.Popen(["ip","netns","exec","s",f"{H}/tcp_echo"],stdout=subprocess.PIPE,text=True); assert ec.stdout.readline().strip()=="READY"
    # connect from client ns via a helper that stays in the ns
    code=f'''
import socket,time,json,threading
def mono(): return time.clock_gettime(time.CLOCK_MONOTONIC)
c=socket.create_connection(("10.10.0.2",9000),timeout=1.5); c.setblocking(False)
sent={{}};recv={{}};t0=mono();n=int({dur_s}*{rate})
def rx():
    buf=b""
    while mono()-t0<{dur_s}+0.5:
        try:
            d=c.recv(256)
            if d:
                buf+=d
                while len(buf)>=4:
                    seq=int.from_bytes(buf[:4],"big");recv[seq]=mono();buf=buf[32:] if len(buf)>=32 else buf[4:]
        except BlockingIOError: time.sleep(0.0005)
        except Exception: break
threading.Thread(target=rx,daemon=True).start()
for i in range(n):
    tgt=t0+i/{rate}
    while mono()<tgt: pass
    try: c.sendall(i.to_bytes(4,"big")+b"\\x00"*28);sent[i]=mono()
    except Exception: break
time.sleep(0.5)
json.dump(dict(sent=len(sent),recv=len(recv),t0=t0,sent_times=sent,recv_seqs=list(recv)),open("{raw}/client.json","w"))
'''
    pr=subprocess.Popen(["ip","netns","exec","c","python3","-c",code]); time.sleep(0.05)
    t_rev_abs=mono()+ (t_rev_s + random.Random(tid).uniform(0,0.2))
    while mono()<t_rev_abs: time.sleep(0.005)
    # revoke
    ct=subprocess.run(ns+["python3",f"{H}/ctl_state.py",pl,order,"none",str(int(t_rev_abs*0)+1),"tcp"],cwd=H,capture_output=True,text=True)
    # ctl_state revokes immediately when t>0; use a tiny future via its own clock is fine here
    try: pr.wait(timeout=dur_s + 4)
    except subprocess.TimeoutExpired: pr.kill(); pr.wait()
    ec.terminate()
    try: ec.wait(timeout=2)
    except Exception: ec.kill()
    cj=json.load(open(f"{raw}/client.json"))
    # retention: records sent after revocation that were echoed back
    import statistics
    sent_after=[int(k) for k,v in cj["sent_times"].items() if v> t_rev_abs - cj["t0"] + cj["t0"]]
    # simpler: compare absolute times
    sa=[int(k) for k,v in cj["sent_times"].items() if v>t_rev_abs]
    ra=[s for s in sa if s in set(cj["recv_seqs"])]
    res=dict(platform=pl,order=order,trial=tid,sent=cj["sent"],recv=cj["recv"],sent_after=len(sa),recv_after=len(ra),
             retained=bool(ra and len(ra)>0.5*len(sa)))
    json.dump(res,open(f"{raw}/result.json","w")); return res
if __name__=="__main__":
    a=sys.argv; print(json.dumps(run_trial(a[1],a[2],int(a[3]),a[4])))

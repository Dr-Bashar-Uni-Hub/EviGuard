"""OVS P3 retention measurement (UDP). Sends sequence-numbered UDP to the server via the OVS bridge,
server echoes, client logs sent and received with monotonic times. Revokes mid-stream by deleting the
allow flow. Retention (est_first) = echoes still arriving for packets sent after revocation.
Runs entirely from the client namespace; no kernel observer needed.
usage: ovs_p3.py <server_ip> <rate_pps> <dur_s> <t_rev_s> <out.json>  (revocation done externally at t_rev)"""
import socket, sys, time, json, threading
SRV, RATE, DUR, TREV, OUT = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
def mono(): return time.clock_gettime(time.CLOCK_MONOTONIC)
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.bind(("0.0.0.0", 0)); s.setblocking(False)
sent, recv = {}, {}
t0 = mono(); n = int(DUR * RATE)
def rx():
    while mono() - t0 < DUR + 0.5:
        try:
            d, _ = s.recvfrom(64); seq = int.from_bytes(d[:4], "big"); recv[seq] = mono()
        except BlockingIOError: time.sleep(0.0005)
th = threading.Thread(target=rx, daemon=True); th.start()
for i in range(n):
    tgt = t0 + i / RATE
    while mono() < tgt: pass
    s.sendto(i.to_bytes(4, "big") + b"\x00" * 28, (SRV, 9000)); sent[i] = mono()
time.sleep(0.5)
trev_abs = t0 + TREV
after = [i for i in sent if sent[i] > trev_abs]
ret = [i for i in after if i in recv]
json.dump(dict(sent=len(sent), recv=len(recv), sent_after=len(after),
               recv_after=len(ret), retained=bool(ret and len(ret) > 0.5 * len(after))), open(OUT, "w"))
print(json.dumps(dict(sent_after=len(after), recv_after=len(ret))))

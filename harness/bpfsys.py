"""Minimal bpf(2) wrapper: open a pinned map and update/delete u32 keys (in-process, no helper process)."""
import ctypes, struct, os
libc = ctypes.CDLL(None, use_errno=True); SYS_BPF = 321
BPF_MAP_UPDATE_ELEM, BPF_MAP_DELETE_ELEM, BPF_OBJ_GET = 2, 3, 7
def _bpf(cmd, attr):
    buf = ctypes.create_string_buffer(attr, 128)
    r = libc.syscall(SYS_BPF, cmd, buf, 128)
    if r < 0: raise OSError(ctypes.get_errno(), os.strerror(ctypes.get_errno()))
    return r
class PinnedMap:
    def __init__(self, path):
        self._p = ctypes.create_string_buffer(path.encode())
        self.fd = _bpf(BPF_OBJ_GET, struct.pack("QII", ctypes.addressof(self._p), 0, 0))
        self._k = ctypes.create_string_buffer(4); self._v = ctypes.create_string_buffer(b"\x01", 1)
    def _key(self, ip):
        self._k.raw = bytes(int(x) for x in ip.split("."))
    def add(self, ip):
        self._key(ip); _bpf(BPF_MAP_UPDATE_ELEM, struct.pack("IIQQQ", self.fd, 0, ctypes.addressof(self._k), ctypes.addressof(self._v), 0))
    def delete(self, ip):
        self._key(ip); _bpf(BPF_MAP_DELETE_ELEM, struct.pack("IIQ", self.fd, 0, ctypes.addressof(self._k)))

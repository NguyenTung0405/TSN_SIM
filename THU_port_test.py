import socket, sys, platform
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
print("python", sys.version.split()[0], platform.platform(), flush=True)
print("allow_reuse_address default:", ThreadingHTTPServer.allow_reuse_address, flush=True)
a = ThreadingHTTPServer(("127.0.0.1", 8791), BaseHTTPRequestHandler)
print("first bind 8791: ok", flush=True)
try:
    b = ThreadingHTTPServer(("127.0.0.1", 8791), BaseHTTPRequestHandler)
    print("second bind 8791 (same default settings): ALSO OK  -> port is silently shared", flush=True)
    b.server_close()
except OSError as e:
    print("second bind 8791: refused ->", e, flush=True)
class Excl(ThreadingHTTPServer):
    allow_reuse_address = False
    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()
try:
    c = Excl(("127.0.0.1", 8791), BaseHTTPRequestHandler)
    print("exclusive bind on busy 8791: ok (BAD)", flush=True)
    c.server_close()
except OSError as e:
    print("exclusive bind on busy 8791: refused (GOOD) ->", e, flush=True)
a.server_close()

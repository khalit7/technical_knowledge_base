import socket, asyncio.base_events as be
def _nd(sock):
    if sock.family in {socket.AF_INET, socket.AF_INET6} and sock.type == socket.SOCK_STREAM:
        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
be._set_nodelay = _nd
from conc_app import app

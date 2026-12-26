"""Two files of 100,000 bytes over one HTTP/2 connection. The program gives new room only for the second one. Prints what came for each until nothing more comes.
    python credit.py plenty|usual   the room of the connection as a whole: 16.8 million bytes more, or the usual 65,535, given back only for what is read"""
import json, socket, ssl, sys, time
import h2.config, h2.connection, h2.events
ctx = ssl.create_default_context(); ctx.set_alpn_protocols(["h2"])
s = ctx.wrap_socket(socket.create_connection(("chat.test", 443)), server_hostname="chat.test"); s.settimeout(1.5)
c = h2.connection.H2Connection(h2.config.H2Configuration(header_encoding="utf-8")); c.initiate_connection(); plenty = sys.argv[1] == "plenty"
if plenty: c.increment_flow_control_window(1 << 24)     # room for the connection as a whole
for i in (1, 3): c.send_headers(i, [(":method", "GET"), (":scheme", "https"), (":authority", "chat.test"), (":path", "/files/notes.txt")], end_stream=True)
s.sendall(c.data_to_send()); got, end, t0 = {1: 0, 3: 0}, {}, time.perf_counter()
def read():
    while len(end) < 2:
        try: d = s.recv(65536)
        except TimeoutError: return
        for e in c.receive_data(d):
            if isinstance(e, h2.events.DataReceived):
                got[e.stream_id] += len(e.data)
                if e.stream_id == 3 and not e.stream_ended: (c.increment_flow_control_window(len(e.data), 3), plenty or c.increment_flow_control_window(len(e.data)))     # new room for the second file only
            if isinstance(e, h2.events.StreamEnded): end[e.stream_id] = round((time.perf_counter() - t0) * 1000)
        s.sendall(c.data_to_send())
read(); first = dict(got)
if not plenty: print(json.dumps(first)); sys.exit()
c.increment_flow_control_window(65535, 1); t1 = round((time.perf_counter() - t0) * 1000); s.sendall(c.data_to_send()); read()
print(json.dumps({"without new room for the first": first, "room given at": t1, "after it": got, "complete at": end, "announced by the program": c.local_settings.initial_window_size}))

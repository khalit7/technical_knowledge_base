"""A job that breaks its connection off (SO_LINGER 0: close sends a reset) after one line."""
import socket, struct, time
c = socket.create_connection(("127.0.0.1", 5000)); c.sendall(b"job X: step 50\n"); time.sleep(.2)
c.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0)); c.close()

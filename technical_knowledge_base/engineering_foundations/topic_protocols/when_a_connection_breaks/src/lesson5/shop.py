"""The credits service of section 4. It breaks off every conversation by force, either before or after it has noted the purchase.  python shop.py PORT before|after FILE"""
import socket, struct, sys
port, when, notes = int(sys.argv[1]), sys.argv[2], sys.argv[3]
open(notes, 'w').close(); door = socket.create_server(('0.0.0.0', port))
while True:
    c, _ = door.accept(); c.recv(2000)
    if when == 'after': open(notes, 'a').write('bought 20\n')
    c.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack('ii', 1, 0)); c.close()      # close by force: a reset instead of a goodbye

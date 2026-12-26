"""A login the way it was done before SSH: the program asks for a name and a password, and both cross the line as they are typed."""
import socket
s = socket.create_server(('', 2323))
while True:
    c, _ = s.accept(); f = c.makefile('rw'); f.write('name: '); f.flush(); n = f.readline().strip(); f.write('password: '); f.flush(); p = f.readline().strip()
    f.write('welcome to jump\n' if (n, p) == ('ana', 'blue-sky-demo') else 'no\n'); f.close(); c.close()

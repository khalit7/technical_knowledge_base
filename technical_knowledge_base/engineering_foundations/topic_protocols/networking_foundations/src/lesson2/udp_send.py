import socket

out = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)       # SOCK_DGRAM: UDP
for number in range(1, 6):
    out.sendto(f"piece {number}".encode(), ("203.0.113.10", 7002))
print("sent 5")

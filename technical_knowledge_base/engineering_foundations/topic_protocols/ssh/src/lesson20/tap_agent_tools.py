import struct
def take(b): n = struct.unpack('>I', b[:4])[0]; return b[4:4 + n], b[4 + n:]

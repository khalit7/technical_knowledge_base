"""How long a transfer takes when nothing gets lost: the careful start, then the smaller of window / trip and bandwidth."""
def seconds(size, trip, bandwidth, window):
    """size and window in bytes, trip in seconds, bandwidth in bytes per second"""
    may_send, arrives = 10 * 1448, trip                 # the first burst: 10 packets, there after one trip
    while True:
        burst = min(may_send, window)
        if burst >= bandwidth * trip or burst >= size:  # the line is full, or this is the last burst
            return arrives + size / bandwidth
        size -= burst
        arrives += trip
        may_send = min(2 * may_send, window)

if __name__ == "__main__":
    print(f"{seconds(5_000_000, 0.08, 6_250_000, 65_536):.2f} s   trip 80 ms, window 65,536")
    print(f"{seconds(5_000_000, 0.20, 6_250_000, 65_536):.2f} s  trip 200 ms, window 65,536")
    print(f"{seconds(5_000_000, 0.08, 6_250_000, 3_000_000):.2f} s   trip 80 ms, window 3,000,000")

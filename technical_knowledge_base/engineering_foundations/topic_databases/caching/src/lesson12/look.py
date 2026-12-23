cache = redis.Redis(port=6379, decode_responses=True,
                    socket_timeout=0.1, socket_connect_timeout=0.1, retry=None)

def look(key):
    try:
        return cache.get(key)
    except redis.RedisError:                          # Redis is away or too slow:
        return None                                   # treat it like a miss

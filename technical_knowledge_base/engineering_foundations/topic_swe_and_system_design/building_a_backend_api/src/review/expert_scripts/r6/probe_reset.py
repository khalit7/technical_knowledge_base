import http.client, sys
try:
    c = http.client.HTTPConnection("127.0.0.1", int(sys.argv[1]), timeout=5)
    c.request("GET", "/healthz"); r = c.getresponse(); print("status", r.status)
except Exception as e:
    print(type(e).__name__, e)

import httpx

for http2 in (False, True):
    with httpx.Client(http2=http2) as client:
        print(http2, client.get("https://chat.test/health").http_version)

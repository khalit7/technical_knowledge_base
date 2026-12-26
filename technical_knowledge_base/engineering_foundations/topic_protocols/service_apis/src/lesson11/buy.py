import httpx, time, uuid

URL = "http://chat.test/v1/credits"

def buy(amount, tries=5):
    key = str(uuid.uuid4())           # one for this purchase, before the first try
    for i in range(1, tries + 1):
        try:
            r = httpx.post(URL, json={"amount": amount},
                           headers={"Idempotency-Key": key}, timeout=1)
            print(f"try {i}: {r.status_code} {r.text}")
            if r.status_code not in (409, 500, 502, 503, 504):  # after these: again
                return
        except httpx.TransportError:  # too late, or the connection broke
            print(f"try {i}: no answer")
        time.sleep(1)

buy(20)

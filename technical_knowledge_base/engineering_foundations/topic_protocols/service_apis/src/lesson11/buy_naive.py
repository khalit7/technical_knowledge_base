import httpx, time

URL = "http://chat.test/v1/credits"

def buy(amount, tries=3):
    for i in range(1, tries + 1):
        try:
            r = httpx.post(URL, json={"amount": amount}, timeout=1)
            print(f"try {i}: {r.status_code} {r.text}")
            return
        except httpx.TimeoutException:
            print(f"try {i}: no answer within 1 second")
            time.sleep(1)

buy(20)

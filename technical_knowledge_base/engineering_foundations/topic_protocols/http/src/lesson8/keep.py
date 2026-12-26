import httpx, time

URL = "http://chat.test/files/notes.txt"
copy = None                                              # nothing kept yet
start = time.time()
client = httpx.Client()

def notes():
    global copy
    now = time.time() - start
    if copy and now < copy["good until"]:                # 1. young enough: no request at all
        return "my copy", 0
    ask = {"If-None-Match": copy["etag"]} if copy else {}
    r = client.get(URL, headers=ask)
    seconds = int(r.headers["cache-control"].split("=")[1])      # "max-age=60"
    if r.status_code == 304:                             # 2. still the same: keep the text, trust it again
        copy["good until"] = now + seconds
    else:                                                # 3. first time, or changed: a whole answer
        copy = {"text": r.text, "etag": r.headers["etag"], "good until": now + seconds}
    return r.status_code, len(r.content)

for at in (0, 20, 70, 100):
    time.sleep(max(0, start + at - time.time()))
    print(f"{at:3} s:", *notes())

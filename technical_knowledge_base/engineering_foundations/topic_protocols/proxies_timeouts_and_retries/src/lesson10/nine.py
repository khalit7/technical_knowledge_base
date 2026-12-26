import httpx, time

def library(question):                                  # a library that repeats by itself: 3 tries
    for i in range(3):
        r = httpx.post("http://chat.test/v1/messages", json={"question": question}, timeout=120)
        if r.status_code < 500:
            return r.json()
        time.sleep(0.5 * 2 ** i)
    raise RuntimeError(f"library: status {r.status_code}")

def program(question):                                  # your own loop around it: 3 tries
    for i in range(3):
        try:
            return library(question)
        except RuntimeError as e:
            print(f"program, try {i + 1}: {e}")
            time.sleep(1)

program("Why is the sky blue?")

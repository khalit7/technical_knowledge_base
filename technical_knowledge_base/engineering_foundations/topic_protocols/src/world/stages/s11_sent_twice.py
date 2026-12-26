"""Lesson 11: the same payment sent twice, because its first answer came too late; without and with an Idempotency-Key. And the limit: 429."""
from netw import *
if __name__ == '__main__':
    head(11, 'the same request twice')
    with World('front', 'app') as w:
        buy = lambda t, k='', n=20: f"curl -sS --max-time {t} https://chat.test/v1/credits --json '{{\"amount\": {n}}}'" + (f" -H 'Idempotency-Key: \"{k}\"'" if k else '')
        see = 'curl -s https://chat.test/v1/credits'
        for title, k in (('without a key', ''), ('with a key', 'order-7')):
            print('--', title); w.show('laptop', see); w.app_state(slow_ms=1500); w.show('laptop', buy(1, k)); w.app_state(); time.sleep(1); w.show('laptop', buy(5, k)); w.show('laptop', see)
        print('-- the same key for another amount'); w.show('laptop', buy(5, 'order-7', 50) + " -w '\\nstatus %{http_code}\\n'")
        print('-- too many questions'); w.app_state(limit=2)
        for i in range(3): w.show('laptop', "curl -si https://chat.test/v1/messages --http1.1 --json '{\"question\":\"What colour is the sky?\"}' | grep -iE '^HTTP|retry|answer|error'")

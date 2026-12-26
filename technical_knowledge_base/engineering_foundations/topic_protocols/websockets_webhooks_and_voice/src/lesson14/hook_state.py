"""hook.py with another job: instead of mailing, it asks the service. It prints what the news says and what the service says when asked."""
import json, time, urllib.request
import hook

def state(news):
    with urllib.request.urlopen("https://chat.test/v1/jobs/" + news["job"]) as r:
        return json.load(r)["status"]

def handle(news): print(f"{time.time() % 3600:7.1f} s  the news says: {news['type']}; the service says: {state(news)}", flush=True)
hook.handle = handle
if __name__ == "__main__":
    hook.threading.Thread(target=hook.work, daemon=True).start()
    hook.ThreadingHTTPServer(("127.0.0.1", 8000), hook.Hook).serve_forever()

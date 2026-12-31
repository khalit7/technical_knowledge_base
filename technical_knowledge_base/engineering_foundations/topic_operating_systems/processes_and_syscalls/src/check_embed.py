"""Check that the page embeds exactly the recorded outputs and that the numbers written in the prose match them.
1. parts/22_js_data.js equals what build_data.py builds from runs/out/ today.
2. Every number the HTML parts state about these runs is recomputed from the data and must appear in the text.
3. No private paths or tokens in src/ or the page.
Run from src/: python3 check_embed.py"""
import getpass, glob, os, re, statistics, sys
import build_data

HERE = os.path.dirname(os.path.abspath(__file__))
bad = 0


def fail(msg):
    global bad
    bad += 1
    print("FAIL", msg)


pd = build_data.build()
with open(os.path.join(HERE, "parts", "22_js_data.js")) as f:
    if f.read() != build_data.js(pd):
        fail("parts/22_js_data.js is stale: run python3 build_data.py")
html = ""
for p in sorted(glob.glob(os.path.join(HERE, "parts", "*"))):
    with open(p) as f:
        html += f.read()
text = re.sub(r"\s+", " ", html)

sp = {(r["mib"], r["m"]): r for r in pd["spawn"]}
py = {r["label"]: r for r in pd["pyspawn"]}
torch = py["+ import torch"]; huge = py["+ torch + 1 GiB numpy (huge pages, the default)"]; nohuge = py["+ torch + 1 GiB numpy (NUMPY_MADVISE_HUGEPAGE=0)"]
expect = {
    "fork 0 MiB 0.25 ms": "%.2f ms" % (sp[(0, "fork_exit")]["med"] / 1000),
    "fork 1 GiB 17.1 ms": "%.1f ms" % (sp[(1024, "fork_exit")]["med"] / 1000),
    "ratio about 70": "about %d times longer" % (round(sp[(1024, "fork_exit")]["med"] / sp[(0, "fork_exit")]["med"], -1)),
    "VmPTE 2,100": "{:,} KiB".format(sp[(1024, "fork_exit")]["pte_kib"]),
    "ns per page": "about %d ns per 4 KiB page" % round((sp[(1024, "fork_exit")]["med"] - sp[(0, "fork_exit")]["med"]) * 1000 / 262144),
    "posix_spawn 0.38 ms": "about %.2f ms" % (statistics.median(sp[(m, "spawn_exec")]["med"] for m in (0, 64, 256, 1024)) / 1000),
    "getppid 269": "%d ns" % round(pd["sysc"]["plain_ns"]),
    "strace 124 us": "%d µs" % round(pd["sysc"]["strace_ns"] / 1000),
    "torch fork 6 ms": "about %d ms" % round(torch["os_fork"]),
    "no huge pages 22.5": "%.1f ms" % nohuge["os_fork"],
    "AnonHugePages": "{:,} MiB".format(int(huge["anon_huge"])),
    "spawn range": "about %.2f to %.2f s" % (min(torch["mp_forkserver"], huge["mp_forkserver"], torch["mp_spawn"], huge["mp_spawn"]) / 1000, max(torch["mp_spawn"], huge["mp_spawn"]) / 1000),
}
for k, s in expect.items():
    if s not in text:
        fail("prose number '%s': expected text %r not found" % (k, s))
# privacy
for p in glob.glob(os.path.join(HERE, "**", "*"), recursive=True) + [os.path.join(HERE, "..", "index.html")]:
    if os.path.isfile(p) and not p.endswith(".png") and os.path.basename(p) != "check_embed.py" and "__pycache__" not in p:
        with open(p, errors="ignore") as f:
            t = f.read()
        # the login name is looked up at run time (never spelled here) and matched case-sensitively
        for pat in ("/" + "Users/", "gl" + "pat", "sk-" + "ant", "/home/" + getpass.getuser(), getpass.getuser()):
            if pat in t:
                fail("%s contains %r" % (os.path.relpath(p, HERE), pat))
print("check_embed:", "ok" if not bad else "%d problem(s)" % bad, "| %d prose numbers checked" % len(expect))
sys.exit(1 if bad else 0)

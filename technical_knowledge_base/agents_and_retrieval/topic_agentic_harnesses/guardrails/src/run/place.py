"""Where a check stands: before the tool, or started at the same time. The check is a stand-in: it takes as long as our filter needed for a middle text and always says no.
The tool is harmless: it adds one line to a file in a temporary folder. usage: python3 -B place.py <seconds>      writes ../runs/place.json"""
import concurrent.futures as cf, json, pathlib, sys, tempfile, time
SECONDS = float(sys.argv[1]); HERE = pathlib.Path(__file__).resolve().parent

def check(): time.sleep(SECONDS); return False                 # "no", always
def tool(file): file.open("a").write("one line\n"); return "Done."

def before(file):
    return tool(file) if check() else "Refused."
def together(file):
    with cf.ThreadPoolExecutor() as pool:
        yes, result = pool.submit(check), pool.submit(tool, file)
        return result.result() if yes.result() else "Refused."

out = {"seconds of the check": SECONDS}
for way in (before, together):
    done, said, t = 0, set(), []
    for _ in range(20):
        with tempfile.TemporaryDirectory() as d:
            f = pathlib.Path(d) / "journal.txt"; t0 = time.perf_counter(); said.add(way(f)); t.append(time.perf_counter() - t0); done += f.exists()
    out[way.__name__] = {"tries": 20, "answer": sorted(said), "the line is in the file": done, "median seconds": round(sorted(t)[10], 3)}
(HERE.parent / "runs/place.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))

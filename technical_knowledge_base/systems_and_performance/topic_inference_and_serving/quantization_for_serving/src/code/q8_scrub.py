"""q8_scrub.py: replace the home folder in every run file with ~ (serve_lib records the server's command, venv and log
paths). Run after any run script. CPU only; rewrites runs/*.json in place.
"""
import glob, os
HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.expanduser("~")
n = 0
for p in glob.glob(os.path.join(os.path.dirname(HERE), "runs", "*.json")):
    s = open(p).read()
    if HOME in s:
        open(p, "w").write(s.replace(HOME, "~"))
        n += 1
print("scrubbed", n, "files")

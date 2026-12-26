"""Stands between an MCP client and a server that speak over standard input and output, and writes down each line.  tee_stdio.py LOG COMMAND.."""
import json, subprocess, sys, threading
log, lock = open(sys.argv[1], 'w'), threading.Lock(); p = subprocess.Popen(sys.argv[2:], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
def note(d, line):
    with lock: log.write(json.dumps([d, line.decode()]) + '\n'); log.flush()
def up():
    for line in sys.stdin.buffer: note('up', line); p.stdin.write(line); p.stdin.flush()
    p.stdin.close()
threading.Thread(target=up, daemon=True).start()
for line in p.stdout: note('down', line); sys.stdout.buffer.write(line); sys.stdout.buffer.flush()

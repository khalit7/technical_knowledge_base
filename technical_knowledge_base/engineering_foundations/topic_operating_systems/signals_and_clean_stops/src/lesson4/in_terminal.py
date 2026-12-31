"""Runs a command under a terminal of its own, as a person would, and types into it. python3 in_terminal.py <wait for this text> <key: ctrl-c, close or kill:NAME> command...
ctrl-c: the byte 3, which the terminal turns into SIGINT for its foreground group. close: the terminal goes away. kill:NAME: the signal to the command's process only. group:NAME: to its group."""
import os, pty, select, signal, sys, time
text, key, cmd = sys.argv[1].encode(), sys.argv[2], sys.argv[3:]
pid, fd = pty.fork()
if pid == 0: os.execvp(cmd[0], cmd)
got, sent, end = b'', 0, time.time() + 40                 # seconds; 8 after the key
while time.time() < end:
    r, _, _ = select.select([fd], [], [], 0.1)
    if r:
        try: d = os.read(fd, 65536)
        except OSError: break
        if not d: break
        got += d
    if not sent and text in got:
        time.sleep(0.4); sent = 1; end = time.time() + 8
        if key == 'ctrl-c': os.write(fd, b'\x03')
        elif key == 'close': os.close(fd); break
        else: (os.killpg if key[:5] == 'group' else os.kill)(pid, signal.Signals['SIG' + key.split(':')[1]])
print(got.decode().replace('\r', ''), end='')
if time.time() >= end: print('STILL RUNNING'); os.killpg(pid, signal.SIGKILL)
_, st = os.waitpid(pid, 0); print('ENDED', os.waitstatus_to_exitcode(st))

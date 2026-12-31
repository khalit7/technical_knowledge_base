"""log.py and ask.py, sent the signal of Ctrl+C (SIGINT) after 3 s: what is in the log, and does the waiting call go on?"""
import signal, subprocess, time
def run(name, **k):
    p = subprocess.Popen(['python3', name], stderr=subprocess.PIPE, text=True, **k); time.sleep(3); p.send_signal(signal.SIGINT); e = p.communicate()[1]; return p.returncode, e.strip().split('\n')[-1]
print('log.py after Ctrl+C:', *run('log.py', stdout=open('log.txt', 'w')), '|', len(open('log.txt').read().split('\n')) - 1, 'lines')
print('ask.py after Ctrl+C:', *run('ask.py', stdin=subprocess.PIPE))

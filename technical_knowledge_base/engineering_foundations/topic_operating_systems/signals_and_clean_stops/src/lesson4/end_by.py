import os, signal, sys, time
if sys.argv[2:]: signal.signal(signal.SIGTERM, lambda number, frame: sys.exit(0))
os.kill(os.getpid(), signal.Signals['SIG' + sys.argv[1]])
time.sleep(1)

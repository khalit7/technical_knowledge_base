import signal, subprocess, time

for name in ["SIGINT", "SIGTERM", "SIGKILL", "SIGSEGV", "SIGCHLD"]:
    number = signal.Signals[name]
    child = subprocess.Popen(["sleep", "2"])
    time.sleep(0.2)
    child.send_signal(number)
    print(name, int(number), "-> exit code", child.wait())

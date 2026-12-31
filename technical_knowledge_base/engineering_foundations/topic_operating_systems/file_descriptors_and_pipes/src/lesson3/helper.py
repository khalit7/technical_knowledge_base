# WRONG on purpose: nobody reads while the trainer waits
import subprocess, sys
size = sys.argv[1]
p = subprocess.Popen(["head", "-c", size, "/dev/zero"],
                     stdout=subprocess.PIPE)
p.wait()
print("the helper has ended;", len(p.stdout.read()), "bytes")

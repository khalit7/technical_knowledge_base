import base64, sys
from common import box
out, code, stopped = box(base64.b64decode(sys.argv[2]).decode(), sys.argv[1])
print(out, end=""); 
if stopped: print(f"[stopped: the limit for {stopped} was reached]")
sys.exit(code if 0 <= code < 256 else 1)

import pathlib, tempfile, call
from common import box
tmp = pathlib.Path(tempfile.mkdtemp(prefix="kiosk_")); p = call.project(call.SETUPS["wall"], tmp)
print(box("echo x > tests/new; echo x > kiosk/new; ls tests kiosk; python3 -m unittest 2>&1 | tail -1", p))

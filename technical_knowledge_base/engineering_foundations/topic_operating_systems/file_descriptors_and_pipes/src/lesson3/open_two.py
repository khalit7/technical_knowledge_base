import os
f = open("rows.txt")
g = open("rows.txt")
print("f is", f.fileno(), "and g is", g.fileno())
f.close()
h = open("/dev/null")
print("h is", h.fileno())
for number in (0, 1, 2, 3, 4):
    print(number, "leads to", os.readlink(f"/proc/self/fd/{number}"))

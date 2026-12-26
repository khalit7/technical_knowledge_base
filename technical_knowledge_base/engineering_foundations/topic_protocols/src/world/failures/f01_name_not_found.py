"""Lesson 4: the name does not exist (a typing mistake)."""
from fail import *
head(4, 'name not found')
with World() as w: curl(w, 'https://chatt.test/v1/messages'); python(w, 'https://chatt.test/v1/messages'); w.show('laptop', 'getent hosts chatt.test'); w.show('laptop', 'dig chatt.test | grep -E "status|SOA"')

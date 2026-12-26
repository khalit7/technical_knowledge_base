four = bytes([80, 79, 83, 84])
print("as text:          ", four.decode("ascii"))
print("as a whole number:", int.from_bytes(four, "big"))

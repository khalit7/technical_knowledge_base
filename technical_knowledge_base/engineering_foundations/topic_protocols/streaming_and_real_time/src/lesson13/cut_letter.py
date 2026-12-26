data = 'data: {"text": " café"}\n\n'.encode()
first, second = data[:20], data[20:]
print(first, second)
print((first + second).decode())
print(first.decode() + second.decode())

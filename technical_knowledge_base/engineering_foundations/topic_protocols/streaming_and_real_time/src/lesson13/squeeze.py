import zlib

words = ["The", " sky", " is", " blue", "."]
for flush in (False, True):
    squeeze, sizes = zlib.compressobj(), []
    for word in words:
        event = f'event: piece\ndata: {{"text": "{word}"}}\n\n'.encode()
        out = squeeze.compress(event)
        if flush: out += squeeze.flush(zlib.Z_SYNC_FLUSH)
        sizes.append(len(out))
    print(sizes, "and at the end", len(squeeze.flush()))

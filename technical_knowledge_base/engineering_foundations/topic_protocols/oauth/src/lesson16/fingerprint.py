import base64, hashlib
verifier = "THE_VERIFIER"
h = hashlib.sha256(verifier.encode()).digest()
print(base64.urlsafe_b64encode(h).decode().rstrip("="))

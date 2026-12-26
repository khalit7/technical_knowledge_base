import jwt
SECRET = b"demo-token-secret-of-chat-test-not-real"
FOR = "chat.test"
# Ben makes a token himself:
made_up = jwt.encode({"sub": "ben", "aud": FOR}, None, "none")

def careless(token):            # never do this
    # asks the token how it wants to be checked:
    method = jwt.get_unverified_header(token)["alg"]
    if method == "none":
        no_check = {"verify_signature": False}
        return jwt.decode(token, options=no_check)
    return jwt.decode(token, SECRET, [method], audience=FOR)

print("careless:    ", careless(made_up)["sub"], "may come in")
try:
    jwt.decode(made_up, SECRET, ["HS256"], audience=FOR)
except jwt.InvalidTokenError as e:
    print("fixed method:", type(e).__name__ + ":", e)

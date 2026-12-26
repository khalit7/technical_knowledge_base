import jwt
from mcp.server.auth.provider import AccessToken

keys = jwt.PyJWKClient("https://login.test/keys")     # kept for 5 minutes

ME = "https://tools.test/mcp"

class Verifier:                                       # signature, issuer, end, kind
    async def verify_token(self, token):
        try:
            # the kind: keep these lines if your login server writes at+jwt
            kind = str(jwt.get_unverified_header(token).get("typ")).lower()
            if kind.removeprefix("application/") != "at+jwt":
                return None
            key = keys.get_signing_key_from_jwt(token).key
            c = jwt.decode(token, key, algorithms=["ES256"], issuer="https://login.test",
                           options={"verify_aud": False, "require": ["exp", "aud", "sub"]})
        except jwt.PyJWTError:
            return None
        aud = c["aud"] if isinstance(c["aud"], list) else [c["aud"]]
        return AccessToken(token=token, client_id=c.get("client_id", "unknown"), subject=c["sub"],
                           scopes=str(c.get("scope", "")).split(), expires_at=c["exp"],
                           resource=ME if ME in aud else str(aud))

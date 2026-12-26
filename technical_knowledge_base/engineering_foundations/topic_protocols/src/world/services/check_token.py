"""How a service checks an access token without asking the login server each time: the signature with the published key, then who issued it, for whom, until when."""
import json, urllib.request
import jwt
ISSUER, _keys = 'https://login.test', {}


def check(token, me):
    kid = jwt.get_unverified_header(token).get('kid')
    if kid not in _keys: _keys.update({k['kid']: jwt.PyJWK(k).key for k in json.load(urllib.request.urlopen(ISSUER + '/keys', timeout=5))['keys']})
    if kid not in _keys: raise jwt.InvalidSignatureError('no published key has this number')
    return jwt.decode(token, _keys[kid], algorithms=['ES256'], issuer=ISSUER, audience=me, options={'require': ['exp', 'aud', 'iss', 'sub']})

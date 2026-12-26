"""https://assistant.test: the web page of the people who make Ana's assistant. One file: who the assistant is."""
import json
from small_server import Small, run
ME = 'https://assistant.test/client.json'
ABOUT = {'client_id': ME, 'client_name': "Ana's assistant", 'redirect_uris': ['http://127.0.0.1/cimd/callback'], 'grant_types': ['authorization_code', 'refresh_token'], 'token_endpoint_auth_method': 'none'}
class Page(Small):
    def do_GET(s): s.reply(200, ABOUT) if s.path == '/client.json' else s.reply(404, {'error': 'not found'})
if __name__ == '__main__': run('assistant.test', Page)

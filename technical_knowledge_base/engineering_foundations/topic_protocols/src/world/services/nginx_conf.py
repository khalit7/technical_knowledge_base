"""The front proxy's settings (nginx). text(run, cert, read_timeout, buffering, http2, app) gives the file."""
def text(run, cert='good', read_timeout=60, buffering=False, http2=True, app='10.0.0.11:8000', keepalive=75):
    onoff = lambda v: 'on' if v else 'off'
    return f'''worker_processes 2;
pid {run}/state/nginx.pid;
error_log {run}/log/nginx_error.log warn;
events {{ worker_connections 512; }}
http {{
  log_format world '$remote_addr "$request" $status $body_bytes_sent upstream=$upstream_status $request_time';
  access_log {run}/log/nginx_access.log world;
  default_type text/plain;
  client_max_body_size 1m;
  keepalive_timeout {keepalive}s;
  upstream app {{ server {app}; keepalive 8; }}
  upstream live {{ server 10.0.0.11:8001; }}
  map $http_upgrade $connection_up {{ default upgrade; '' ''; }}
  server {{
    listen 80;                                 # without encryption, for the lessons that read along
    listen 443 ssl;                            # HTTP/1.1 and HTTP/2 over TCP
    listen 443 quic reuseport;                 # HTTP/3 over UDP
    http2 {onoff(http2)};
    server_name chat.test;
    ssl_certificate     {run}/pki/{cert}.pem;
    ssl_certificate_key {run}/pki/chat.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_session_cache shared:s:1m;
    add_header alt-svc 'h3=":443"; ma=86400';
    location = /v1/live {{                      # WebSocket: the request to change the protocol is passed on
      proxy_pass http://live;
      proxy_http_version 1.1;
      proxy_set_header Host $host;
      proxy_set_header Connection $connection_up;
      proxy_set_header Upgrade $http_upgrade;
      proxy_read_timeout {read_timeout}s;
    }}
    location / {{
      proxy_pass http://app;
      proxy_http_version 1.1;
      proxy_set_header Host $host;
      proxy_set_header Connection '';            # keep the connection to the app open
      proxy_set_header X-Forwarded-For $remote_addr;
      proxy_set_header X-Forwarded-Proto $scheme;
      proxy_read_timeout {read_timeout}s;       # the longest silence from the app
      proxy_buffering {onoff(buffering)};
    }}
  }}
}}
'''

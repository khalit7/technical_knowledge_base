#!/bin/sh
# One ordinary request without a key to three public LLM services: which version curl got, and the hint for next time. Needs the internet; run by hand, once.   sh lesson9/hosts.sh
cd "$(dirname "$0")" || exit 1
{ date -u '+%Y-%m-%d'; for h in api.openai.com/v1/models api.anthropic.com/v1/models generativelanguage.googleapis.com/v1beta/models; do echo "== ${h%%/*}"; curl -sv -m 15 -o /dev/null "https://$h" 2>&1 | grep -i 'accepted\|^< HTTP\|^< alt-svc'; done; } > out/hosts.txt
{ date -u '+%Y-%m-%d'; curl -sv -m 15 -o /dev/null https://example.com/ 2>&1 | grep -i 'accepted\|^< HTTP'; } > out/example.txt

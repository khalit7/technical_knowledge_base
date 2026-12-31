#!/bin/sh
# Runs robots_fetch.py in holds of at most 20 minutes of the shared download lock, releasing it between holds so that
# other downloads get a turn; robots_fetch.py skips the bodies it already has. Stops when it prints DONE.
# PACE=0.7: each of the 4 threads waits 0.7 s per request (under 6 requests a second; at about 16 a second Common Crawl's
# CDN answered 403 for a few minutes on 2026-12-28).
L=$HOME/tech_knowledge_base/.claude/skills/explainer-page/scripts/lock.sh
cd "$(dirname "$0")/.." || exit 1
while :; do
  sh $L acquire download dc-l10 7200 || exit 1
  PACE=0.7 timeout 1200 nice -n 15 venv/bin/python -B scripts/robots_fetch.py 4 >> robots/fetch.log 2>&1
  sh $L release download dc-l10
  grep -q "^DONE" robots/fetch.log && break
  sleep 30
done

#!/bin/sh
# stack.sh: start or stop one of the world's stacks with one command (world README, "The blocks").
#   sh stack.sh up <stack>       take the docker lock, start the stack, wait until every service is healthy
#   sh stack.sh down <stack>     stop it, delete its volumes (the next up starts from the seed), release the lock
#   sh stack.sh k6 <stack> <script.js> [k6 args]   run a k6 script (from harness/k6/) on the stack's network
#   sh stack.sh ps <stack>
# Stacks: core, cache, faults, observe, replica (the app plus one block each), kafka, etcd (the block alone).
# The lock: one heavy lab at a time on this machine (resource-safety.md); OWNER sets the lock owner (default swe-world).
# This login predates the docker group, so every docker command runs through sg docker.
set -e
cd "$(dirname "$0")"
cmd=$1; st=$2; shift 2 || true
OWNER=${OWNER:-swe-world}
L=${KB_LOCK_SH:-$HOME/tech_knowledge_base/.claude/skills/explainer-page/scripts/lock.sh}
export KB_SCRATCH=${KB_SCRATCH:-$HOME/kb_data/swe/scratch}
case $st in
  core) F="-f base.yaml" ;;
  cache|faults|observe|replica) F="-f base.yaml -f $st.yaml" ;;
  kafka|etcd) F="-f $st.yaml" ;;
  *) echo "unknown stack '$st' (core cache faults observe replica kafka etcd)"; exit 2 ;;
esac
DC="docker compose -p swe-world-$st $F"
case $cmd in
  up)   sh "$L" acquire docker "$OWNER" 600 || exit 1
        sg docker -c "$DC up -d --wait --wait-timeout 180" || { sg docker -c "$DC down -v --remove-orphans"; sh "$L" release docker "$OWNER"; exit 1; } ;;
  down) sg docker -c "$DC down -v --remove-orphans"; sh "$L" release docker "$OWNER" ;;
  k6)   sg docker -c "$DC run --rm k6 run $*" ;;
  ps)   sg docker -c "$DC ps" ;;
  *) echo "usage: stack.sh up|down|k6|ps <stack>"; exit 2 ;;
esac

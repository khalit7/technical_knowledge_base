# stop_from_outside.sh <wait for this text> <docker stop options, or -> <docker run flags> command...   Starts a container, waits for the text in its output, says "docker stop" from outside, prints what happened.
text=$1 opt=$2 fl=$3; shift 3; [ "$opt" = - ] && opt=; n=os-l4-stop-$$; r=$(mktemp -p "$W")
"$L/box" -n $n -t 90 -d "$W/box" -x "--env=PYTHONDONTWRITEBYTECODE=1 --user=$(id -u):$(id -g) $fl" -- "$@" > "$r" 2>&1 & j=$!
rm -f "$W/box/ckpt.json" "$W/box/log.txt"; if [ "$text" = - ]; then sleep 4; else for i in $(seq 300); do grep -q "$text" "$r" && break; sleep 0.1; done; fi
docker exec $n ps -eo pid,ppid,args 2>/dev/null | grep -v ' ps -eo' > "$r.ps"
echo "number 1: $(docker exec $n cat /proc/1/comm)" >> "$r.ps"; [ -n "$INSIDE" ] && { docker exec $n sh -c "$INSIDE"; sleep 0.5; echo "after $INSIDE inside: $(docker inspect -f '{{.State.Status}}' $n)" >> "$r.ps"; }
a=$(date +%s%N); docker stop $opt $n > /dev/null; b=$(date +%s%N); wait $j
echo "-- [$fl] $*   (docker stop $opt)"; cat "$r.ps"; grep -v '^BOX' "$r" | tail -${TAIL:-2}; echo "stop $(( (b-a)/10000000 ))"; grep '^BOX' "$r"; [ -f "$W/box/ckpt.json" ] && echo "checkpoint yes" || echo "checkpoint no"; [ -f "$W/box/log.txt" ] && echo "log.txt $(wc -c < "$W/box/log.txt") bytes"; rm -f "$r" "$r.ps" 

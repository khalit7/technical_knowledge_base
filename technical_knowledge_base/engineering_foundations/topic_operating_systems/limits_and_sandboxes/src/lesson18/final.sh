set -o pipefail
docker run --rm \
  --user $(id -u):$(id -g) --cap-drop ALL \
  --security-opt no-new-privileges \
  --memory 200m --memory-swap 200m --pids-limit 50 --cpus 1 \
  --read-only --tmpfs /tmp:size=50m -v "$PWD/box":/work:ro \
  --network none --log-driver none \
  python:3.13-slim timeout -k 1 10 python3 /work/generated.py \
  2>&1 | head -c 100000

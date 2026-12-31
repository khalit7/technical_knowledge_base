#!/bin/bash
# dc-l7 downloads under the shared download lock: OpenHermes-2.5 (json), sentence-transformers/eli5 (pair parquet),
# wikimedia/wikipedia 20231101.en shard 1 (shard 0 is in the HF cache). Records revision, size, sha256.
export KB_SCRATCH=~/kb_data/inference/scratch
L=$HOME/tech_knowledge_base/.claude/skills/explainer-page/scripts/lock.sh
cd ~/kb_data/data/l7/dl
sh $L acquire download dc-l7 7200 || exit 3
get() { # url out
  for k in 1 2 3 4 5; do curl -fsSL --retry 3 -o "$2.part" "$1" && mv "$2.part" "$2" && return 0; sleep $((k*20)); done; return 1; }
OH=b82037821055c377bed0d495e72e46de3bc72e84; EL=6e3b20a7a427560845779f217c3ff71493374bc0; WK=b04c8d1ceb2f5cd4588862100d08de323dccfbaa
[ -f eli5_pair.parquet ] || get https://huggingface.co/datasets/sentence-transformers/eli5/resolve/$EL/pair/train-00000-of-00001.parquet eli5_pair.parquet
[ -f wiki_01.parquet ] || get https://huggingface.co/datasets/wikimedia/wikipedia/resolve/$WK/20231101.en/train-00001-of-00041.parquet wiki_01.parquet
[ -f openhermes2_5.json ] || get https://huggingface.co/datasets/teknium/OpenHermes-2.5/resolve/$OH/openhermes2_5.json openhermes2_5.json
sh $L release download dc-l7
{ echo "teknium/OpenHermes-2.5 rev $OH openhermes2_5.json (no licence stated on the card; published for research)"
  echo "sentence-transformers/eli5 rev $EL pair/train-00000-of-00001.parquet (no licence stated on the card; Reddit ELI5, published for research)"
  echo "wikimedia/wikipedia rev $WK 20231101.en/train-00001-of-00041.parquet (CC-BY-SA-3.0 and GFDL)"
  date; for f in eli5_pair.parquet wiki_01.parquet openhermes2_5.json; do echo "$(sha256sum $f) $(stat -c %s $f)"; done; } > SOURCES.txt
echo done

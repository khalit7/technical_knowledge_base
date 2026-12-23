#!/bin/sh
# browser.sh: the page's browser checks, under the shared "bench" lock (owner arch-l6, a short hold), from the repo root.
# Usage: sh browser.sh <step>   step: page (checkpage, controls, layout, audit) | stages (check_stages.mjs)
R=$(cd "$(dirname "$0")" && git rev-parse --show-toplevel); P=technical_knowledge_base/models_and_training/topic_llm_architecture/attention_variants
L="$R/.claude/skills/explainer-page/scripts/lock.sh"; S=${SHOTS:-$KB_SCRATCH/l6_shots}; mkdir -p "$S"
cd "$R" || exit 1
sh "$L" acquire bench arch-l6 3600 || exit 1
case "$1" in
page)   sh html_utils/checkpage.sh $P | tail -4
        node $P/src/check_controls.mjs 2>&1 | tail -4
        node html_utils/verify_layout.mjs $P "$S" 2>&1 | tail -15
        node html_utils/audit_pages.mjs "$S/after.jsonl" $P >/dev/null 2>&1; python3 html_utils/audit_pages.py "$S/after.jsonl" | tail -3;;
stages) timeout 900 node $P/src/check_stages.mjs 2>&1 | tail -15;;
esac
sh "$L" release bench arch-l6

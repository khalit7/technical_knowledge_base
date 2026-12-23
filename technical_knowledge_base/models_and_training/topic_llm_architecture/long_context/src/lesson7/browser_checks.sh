#!/bin/sh
# browser_checks.sh: the page's browser checks in one short hold (run through gpu0.sh, from the repo root):
# checkpage, the layout rules, the reading-time audit, every control, and the stages of the Advanced tab.
# usage: sh gpu0.sh sh browser_checks.sh <shots dir outside the repo>
P=technical_knowledge_base/models_and_training/topic_llm_architecture/long_context; S="$1"; mkdir -p "$S"
echo "== checkpage"; sh html_utils/checkpage.sh $P 2>&1 | tail -6
echo "== verify_layout"; node html_utils/verify_layout.mjs $P "$S/layout" 2>&1 | tail -12
echo "== audit"; node html_utils/audit_pages.mjs "$S/audit.jsonl" $P 2>&1 | tail -2; python3 html_utils/audit_pages.py "$S/audit.jsonl" 2>&1 | tail -4
echo "== controls"; node $P/src/check_controls.mjs $P/index.html "$S/controls" 2>&1 | tail -6
echo "== stages"; node $P/src/check_stages.mjs "$S/stages" --fast 2>&1 | tail -6
rm -rf $P/.shots.keep; [ -d $P/.shots ] && mv $P/.shots "$S/checkpage"

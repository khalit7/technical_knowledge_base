// ---- edit formats: one fix, six ways ----
(function(){
  const esc=RD.esc,$=id=>document.getElementById(id);if(!$('atl-efb'))return;
  const OLD='    return sorted(counts.items(), key=lambda kv: -kv[1])[:n]';
  const NEW='    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:n]';
  const F=[
    ['Exact-string replace','Claude Code (Edit), Gemini CLI (replace), OpenHands (str_replace), opencode, Goose, Pi',
     JSON.stringify({file_path:'textstats/core.py',old_string:OLD.trim(),new_string:NEW.trim()},null,1),
     'The model quotes the exact text to change and its replacement. If the old text appears zero times or more than once, the tool refuses and says so, and the model tries again with more context. Cheap: only the changed lines travel.'],
    ['SEARCH/REPLACE block','Aider (diff format), Roo Code (apply_diff); Cursor describes its edits as search-and-replace',
     'textstats/core.py\n```python\n<<<<<<< SEARCH\n'+OLD+'\n=======\n'+NEW+'\n>>>>>>> REPLACE\n```',
     'The same idea written as text instead of a tool call: no JSON escaping, so code with quotes and backslashes survives better. The harness, not the model, finds the block in the file.'],
    ['apply_patch','Codex; also offered by opencode and OpenClaw',
     '*** Begin Patch\n*** Update File: textstats/core.py\n@@ def top_words(text, n=3):\n-'+OLD+'\n+'+NEW+'\n*** End Patch',
     'A patch language with an anchor line (@@ plus a nearby line of code) instead of line numbers, so it still applies after earlier lines moved. Supports adding, deleting and moving files in one action.'],
    ['Unified diff','Aider (udiff), Cline 4.x (apply_patch takes unified diffs), git',
     '--- a/textstats/core.py\n+++ b/textstats/core.py\n@@ -15,3 +15,3 @@\n     """Return the n most common words as (word, count), ties broken alphabetically."""\n     counts = Counter(tokenize(text))\n-'+OLD+'\n+'+NEW,
     'The format of git diff: line numbers plus context lines. Familiar to every model from training data; line numbers drift if the model miscounts, so harnesses that accept it usually match on the context lines and ignore the numbers.'],
    ['Whole file','Write tools in most harnesses; Aider (whole)',
     'import re\nfrom collections import Counter\n\n\ndef tokenize(text):\n    """Split text into lowercase words. Apostrophes inside words are kept."""\n    return re.findall(r"[a-z]+", text.lower())\n\n\ndef word_count(text):\n    return len(tokenize(text))\n\n\ndef top_words(text, n=3):\n    """Return the n most common words as (word, count), ties broken alphabetically."""\n    counts = Counter(tokenize(text))\n'+NEW,
     'Never fails to apply, but the model rewrites every line to change one, so output tokens grow with the file, and a long file invites silently dropped code. Fine for new files and tiny ones like this.'],
    ['Shell only','mini-SWE-agent (bash only)',
     "sed -i 's/key=lambda kv: -kv\\[1\\])\\[:n\\]/key=lambda kv: (-kv[1], kv[0]))[:n]/' textstats/core.py",
     'No edit tool at all: the model edits with sed, a heredoc or a Python one-liner. Maximally general and minimal, but regex escaping is on the model, and GNU sed (Linux) and BSD sed (macOS) disagree on -i.']
  ];
  let k=0;
  $('atl-efb').innerHTML=F.map((f,i)=>'<button data-i="'+i+'"'+(i?'':' class="on"')+'>'+f[0]+'</button>').join('');
  function show(){
    const f=F[k];$('atl-efcode').textContent=f[2];
    const ch=f[2].length;
    $('atl-efstat').innerHTML='<div class="stat"><div class="k">Characters the model writes</div><div class="v">'+ch+'</div><div class="d">about '+Math.round(ch/4)+' tokens (approximate)</div></div><div class="stat"><div class="k">Used by</div><div class="v" style="font-size:14px">'+esc(f[1])+'</div></div>';
    $('atl-efnote').innerHTML='<b>'+esc(f[0])+'.</b> '+esc(f[3]);
    $('atl-efb').querySelectorAll('button').forEach((b,i)=>b.classList.toggle('on',i===k));
  }
  $('atl-efb').addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;k=+b.dataset.i;show()});
  show();
})();

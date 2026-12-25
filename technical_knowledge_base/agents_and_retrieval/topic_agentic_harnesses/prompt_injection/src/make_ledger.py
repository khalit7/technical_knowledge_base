"""ledger.json: the units of the older page "Agent security" (as committed in eee4429b0) that stand in its sections 1 to 3 and 9 to 11 or in its interview questions, and where each is now; and those of section 6 of the older Guardrails page. usage: python3 -B make_ledger.py (from anywhere in the repo; needs git show)"""
import html, json, pathlib, re, subprocess
S = pathlib.Path(__file__).resolve().parent; R = subprocess.run(["git", "-C", str(S), "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip(); B = "technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses/"
norm = lambda t: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)))).strip().lower()
git = lambda p: subprocess.run(["git", "-C", R, "show", "eee4429b0:" + B + p], capture_output=True, text=True, check=True).stdout
LIVE = json.loads((S.parents[1] / "agent_security/src/ledger.json").read_text())          # lesson 10 as published: its shorter texts and keys, unit by unit
here = norm((S.parent / "index.html").read_text()); ten = norm((S.parents[1] / "agent_security/index.html").read_text()); units, notes = [], []
# reworded on this page: old key -> the words that carry the fact now
NOW = {"the egress hole, the timeline, the fix": "A way out that nobody had on the list", "The other details (AES payload": "The product: xAI / SpaceXAI: Grok", "the week's coverage of Muse": "Security and safety for AI agents, Meta, September 2026", "Access to your private data": "The three legs", "95% is very much a failing grade": "none makes it zero", "2506.08837": "Design patterns for securing LLM agents against prompt injections", "code-then-execute": "CaMeL is the fifth, worked out in full", "a leg outside the model": "Name the leg that you took away, and what enforces it", "The case that breaks input": "a case against the web chat of Grok", "cryptographic context injection": "the filter could not read what the agent read", "success rates vary by target and shift over time": "The post gives no success rate", "19 August": "still possible on 19 August", "own recommended fix is an": "was not a better filter", "about 40% success over 20 attempts": "about 40% over 20 attempts", "within the client UI, not via their conversation with Muse": "not via their conversation with Muse", "an accessibility tree snapshot of the page, not the raw DOM": "an accessibility tree", "is the tell: the design": "the design does not depend on them", "The best-documented production answer assumes": "A product that assumes that the filter loses", "Treat architecture as the complement": "adds to the filters of lesson 12 and does not replace them"}
OWNED = {"Context engineering: window budgets": "agents_and_retrieval/topic_agentic_harnesses/context_engineering"}
# scope: units whose old words said more than a defender needs, by number: (text, words that carry the fact now)
SAFE = {29: ("Direct injection: the user is the attacker and types a false order of their own; a concern for a public chatbot, less so for your own coding agent.", None),
        190: ("Adversa AI against xAI's Grok web chat: the filter could not read what the agent read.", None), 192: ("The firm's advice was not a better filter: hold back calls whose arguments come from fetched text, and limit the way out.", None), 195: ("Further details are in Adversa's post.", None)}
TEN = {"multi-context attacks": "an open problem", "what an approval binds to": "bind an approval to content, not to a name"}
def take(folder, spans):
    page = git(folder + "/index.html"); led = json.loads(git(folder + "/src/ledger.json")); led = led if isinstance(led, list) else led["units"]
    part = norm(" ".join(page[page.index(a):page.index(b)] for a, b in spans))
    for n, u in enumerate(led):
        k = norm(u.get("key") or ""); 
        if not k or u["label"] == "fat" or k not in part: continue
        if u["label"].startswith("owned:"): continue
        v = {**u, "id": len(units) + 1, "from": folder}; live = False
        if folder == "agent_security" and LIVE[n]["id"] == u["id"] and (LIVE[n]["text"] != u["text"] or LIVE[n]["key"] != u["key"]):
            v["text"] = LIVE[n]["text"]; k = norm(LIVE[n]["key"]); u = {**u, "key": LIVE[n]["key"]}; live = True
        k = norm(TEN.get(u["key"], k)); v["key"] = TEN.get(u["key"], u["key"])          # lesson 10 has its own new words
        if u["key"] in OWNED: v["label"] = "owned:" + OWNED[u["key"]]
        elif k not in here and u["key"] in NOW and norm(NOW[u["key"]]) in here: v["key"] = NOW[u["key"]]
        elif k not in here:
            v["label"] = "owned:" + (B + "agent_security").removeprefix("technical_knowledge_base/") if k in ten else "MISSING"; notes.append((v["label"][:40], folder, u["key"][:110]))
        if v["id"] in SAFE and not live:
            v["text"], k2 = SAFE[v["id"]]; v["key"] = k2 or v["key"]; v["label"] = u["label"] if k2 or norm(v["key"]) in here else v["label"]; assert v["label"].startswith("owned:") or norm(v["key"]) in here, v["id"]
        v.pop("where", None); units.append(v)
take("agent_security", [('id="rd-s1"', 'id="rd-s4"'), ('id="rd-s9"', "</body>")])
take("guardrails", [('id="rd-arch"', 'id="rd-models"')])
(S / "ledger.json").write_text(json.dumps(units, indent=0, ensure_ascii=False) + "\n"); print(len(units)); [print(*n, sep=" | ") for n in notes]

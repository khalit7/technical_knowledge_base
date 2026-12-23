"""check_numbers.py: every paired difference and interval the lesson quotes from out/lesson2.json is in the built Reading tab.
  python3 check_numbers.py   (after build.sh; exit 1 on a missing number)"""
import html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
L = json.load(open(os.path.join(HERE, "out/lesson2.json")))
page = open(os.path.join(HERE, "../../index.html")).read()
read = page[page.index('id="t-read"'):page.index('id="t-adv"')]
text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>|<style.*?</style>", " ", read, flags=re.S))))
text = text.replace("\u2212", "-")
want = []
def p(x, sign=False):
    d = x["p"]["diff"]
    want.extend([(d if not sign or d.startswith("-") else "+" + d), f'{x["p"]["lo"]} to {x["p"]["hi"]}'])
F, R, G = L["robin_formats"], L["robin_rules"], L["guest"]
for c in ("robin-sft", "robin-dpo", "robin-grpo"):
    for f in ("reversed", "caps", "nochat"):
        p(F[c][f]["vs_chat"])
p(F["robin-base"]["nochat"]["vs_chat"])
p(R["robin-dpo"]["world_vs_exact"]); p(R["robin-dpo"]["substring_vs_world"]); p(R["grpo_gain"]["exact"]); p(R["grpo_gain"]["world"]); p(R["gain_exact_minus_world"])
p(L["machine"]["robin-dpo"])
for k in ("shots_5_vs_0", "cloze_vs_letter0", "norm_vs_cloze", "noq_vs_letter0"):
    p(G["base"]["vs"][k])
p(G["instruct"]["vs"]["shots_5_vs_0"]); p(G["instruct"]["vs"]["cloze_vs_letter0"])
p(G["instruct_minus_base"]["cloze"]); p(G["instruct_minus_base"]["letter0"])
for f in ("fmt:nohead", "fmt:perm"):
    p(G["base"]["formats"][f]["vs_orig"])
Q = L["greedy"]
N = Q["vs"]["nosys_vs_chat"]["p"]   # printed as the cost of adding the system message: chat minus no-system
want += ["-" + N["diff"], f'-{N["hi"]} to -{N["lo"]}']
for k in ("chat_vs_plain", "lenient_vs_strict", "nosys_vs_plain", "penalty_effect_chat96", "penalty_effect_chat96_lenient"):
    p(Q["vs"][k])
want += ["42.5%", "11.5%", "31.5%", "33.0%", "39.0%"]
# round 2: the SFT-to-GRPO rise with and without chat tokens, the strict parser's letter count, the GSM8K counts
S = F["sft_to_grpo"]
want += [S["chat"]["p"]["diff"] + " points with the template", S["nochat"]["p"]["diff"] + " without", S["chat_minus_nochat"]["p"]["diff"] + " points apart",
         f'{S["chat_minus_nochat"]["p"]["lo"]} to {S["chat_minus_nochat"]["p"]["hi"]}', f'began {Q["found"]["chat6"]} of its 200', f'no letter at the start of {200 - Q["found"]["chat6"]}']
A = L["robin_rules"]["substring_vs_world_answers"]
want += [f'gains {A["answers_gained"]} answers (in {len(A["requests_gaining"])} requests) and loses {A["answers_lost"]}: request {A["requests_losing"][0]}']
K = L["gsm8k_low"]
want += [f'appears anywhere in only {K["lmeval"]["target_appears"]} and {K["inspect"]["target_appears"]} of the ten']
miss = [w for w in want if w not in text]
print(f"{len(want)} numbers checked, {len(miss)} missing", miss)
sys.exit(1 if miss else 0)

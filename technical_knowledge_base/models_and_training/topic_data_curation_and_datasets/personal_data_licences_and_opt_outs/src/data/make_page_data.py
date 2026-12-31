"""Writes data/facts.json (every @@key@@ of the parts) and parts/22_js_pl_data.js (window.PL, the figures' data) from the
measured outputs in data/out/ (copied there by collect.py). Run by build.sh. A number whose output is not there yet is
written as [pending] and listed; the page is not finished while any is left.
Verdicts follow the course's noise-floor rule: the spread is the pooled spread of the two recipes' seeds
(sqrt of the summed squared deviations from each recipe's own mean, over n - 2 = 2), never smaller than FineWeb's
three-seed reference spread for that measure; under 3 spreads is "cannot tell"."""
import os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out"); PARTS = os.path.join(os.path.dirname(HERE), "parts")
PENDING = []


def load(name):
    p = os.path.join(OUT, name)
    return json.load(open(p)) if os.path.exists(p) else None


def n0(x): return f"{int(round(x)):,}"
def pct(a, b, d=1): return f"{100 * a / b:.{d}f}"


F, PL = {}, {}
N_PAGES, N_TOKENS = 208398, 294037036          # first_wet: the first pipeline without quality, on WET text (world README)
F["n_pages"] = n0(N_PAGES); F["n_tokens_m"] = f"{N_TOKENS / 1e6:.0f}"; PL["n_pages"] = N_PAGES
F["read_time_line"] = "Reading: 25 min, plus 13 in closed asides; Advanced: 41 min."   # html_utils/audit_pages.mjs, 2026-12-31 (round 2): Reading core 5,840 words, closed 2,376; Advanced 7,579 + 1,755 (230 wpm)

# ---- 1. personal data ----
P = load("pii_summary.json"); K = load("pii_kinds.json"); E = load("examples_masked.json")
if P and K:
    F.update(pii_fw_pages=n0(P["fw_pages_changed"]), pii_fw_pages_pct=pct(P["fw_pages_changed"], N_PAGES), pii_fw_emails=n0(P["fw_emails"]),
             pii_fw_ips=n0(P["fw_ips_global"]), pii_fw_spans=n0(P["fw_emails"] + P["fw_ips_global"]),
             pii_role=n0(K["email_role"]), pii_role_pct=pct(K["email_role"], K["email_role"] + K["email_other"], 0),
             pii_ip_cf=n0(K["ip_cloudflare"]), pii_ip_ver=n0(K["ip_version"]),
             pii_d_mask=n0(P["d_pages_mask"]), pii_d_mask_pct=pct(P["d_pages_mask"], N_PAGES), pii_d_remove=n0(P["d_pages_remove"]),
             pii_d_remove_pct=pct(P["d_pages_remove"], N_PAGES, 2), pii_d_spans=n0(P["d_emails"] + P["d_phones"] + P["d_ips"]), pii_span_gap=n0(P["d_emails"] + P["d_phones"] + P["d_ips"] - P["fw_emails"] - P["fw_ips_global"]),
             pii_d_phones=n0(P["d_phones"]), pii_d_phone_pages=n0(P["d_pages_phone"]),
             pii_phone_lab_pct=pct(K["phone_labelled"], K["phone_labelled"] + K["phone_other"], 0))
    PL["pii"] = dict(bars=[
        dict(nm="FineWeb: e-mail replaced", v=P["fw_pages_email"], txt=f"{n0(P['fw_pages_email'])} pages", c="--c1"),
        dict(nm="FineWeb: public IP replaced", v=P["fw_pages_ip"], txt=f"{n0(P['fw_pages_ip'])} pages", c="--c1"),
        dict(nm="Dolma: phone matched", v=P["d_pages_phone"], txt=f"{n0(P['d_pages_phone'])} pages", c="--c4"),
        dict(nm="Dolma: 1 to 5 spans, masked", v=P["d_pages_mask"], txt=f"{n0(P['d_pages_mask'])} pages", c="--c4"),
        dict(nm="Dolma: 6 or more, page removed", v=P["d_pages_remove"], txt=f"{n0(P['d_pages_remove'])} pages", c="--bad")])
if E: PL.setdefault("pii", {})["ex"] = E

# ---- 2. toxicity ----
T = load("tox_summary.json"); TX = load("tox_examples.json")
if T:
    for tau, k in (("0.4", "04"), ("0.0004", "00004")):
        r = T[tau]
        F[f"tox_sents_{k}"] = n0(r["rm_sents"]); F[f"tox_chars_pct_{k}"] = f"{100 * r['share_chars']:.1f}"
        F[f"tox_pages_{k}"] = n0(r["pages_touched"]); F[f"tox_pages_pct_{k}"] = pct(r["pages_touched"], N_PAGES, 0)
    F["tox_sents"] = n0(T["sents"])
    PL["tox"] = dict(hist=T["hist_sents"])
if TX:
    q = lambda x: f'"{x["text"]}" ({max(x["hate"], x["nsfw"]):.4f})'.replace(" \u2013 ", ", ")
    F["tox_example_strict"] = ", ".join(q(x) for x in TX["strict"][:-1]) + " and " + q(TX["strict"][-1])
    q2 = lambda x: f'"{x["text"]}" ({max(x["hate"], x["nsfw"]):.2f})'
    F["tox_example_lenient"] = ", ".join(q2(x) for x in TX["lenient"][:-1]) + " and " + q2(TX["lenient"][-1])
    pg = TX["page"]; F["tox_example_page"] = f'{pg["what"]} ({pg["above_04"]} of its {pg["sents"]} sentences above 0.4, the highest {pg["max_hate"]:.2f})'

PS = load("pii_split.json")
if PS: F.update(pii_d_spans_masked=n0(PS["spans_on_masked"]), pii_d_spans_removed=n0(PS["spans_on_removed"]),
                pii_d_fewer_emails=n0(PS["fw_emails"] - PS["d_emails"]), pii_d_more_ips=n0(PS["d_ips"] - PS["fw_ips_global"]))
DIP = load("pii_dolma_ip.json")
if DIP and PS: F.update(pii_d_ip_pub=n0(DIP["d_ip_public"]), pii_d_ip_priv=n0(DIP["d_ip_private"]), pii_d_emails_n=n0(PS["d_emails"]),
                        pii_fw_ip_priv=n0(P["fw_ips_not_global"]))
RCB = load("robots_ccbot.json")
if RCB: F.update(rob_cc_5xx=n0(RCB["server_error"]), rob_cc_other=n0(RCB["other"]), rob_cc_multi=n0(RCB["other_multi_version"]), rob_cc_single=n0(RCB["other_single_version"]), rob_bare_cr=n0(RCB["bare_cr_files"]), rob_star_pages=n0(RCB["star_pages"]), rob_star_ccbot_refused=n0(RCB["star_ccbot_refused"]),
            rob_star_ccbot_allowed=n0(RCB["star_ccbot_allowed"]), rob_nocap_pages=n0(RCB["nocap_pages"]), rob_nocap_tok_pct=RCB["nocap_tok_pct"], rob_upper_all_pct=RCB["upper_all_pct"])

# ---- 3. robots.txt ----
R = load("robots_summary.json"); RX = load("robots_example.json")
if R:
    F.update(rob_hosts=n0(R["hosts"]), rob_bodies=n0(R["bodies"]), rob_pages_out=n0(R["pages_out"]), rob_pages_out_pct=pct(R["pages_out"], N_PAGES),
             rob_tokens_out_pct=pct(R["tokens_out"], N_TOKENS), rob_hosts_out=n0(R["hosts_out"]))
    hc = R["host_classes"]
    F["rob_class_line"] = (f"{n0(hc.get('200', 0) + hc.get('200-via-redirect', 0))} hosts had a robots.txt file, {n0(hc.get('4xx', 0))} answered "
                           f"\"not found\" (everything allowed, as RFC 9309 says), {n0(hc.get('5xx', 0))} answered a server error (everything disallowed, as RFC 9309 says), "
                           f"{n0(hc.get('redirect-unresolved', 0))} redirected to a file we could not follow and {n0(hc.get('none', 0) + hc.get('other', 0))} had no capture "
                           f"(both treated as allowing everything: our choice, not the standard)")
    SKIP = ("CCBot/2.0", "CCBot/1.0")   # RFC 9309 reads all three as the token ccbot: one row
    names = sorted([(k, v) for k, v in R["per_name_pages"].items() if k not in SKIP], key=lambda kv: -kv[1])
    lab = lambda k: "* (every crawler)" if k == "*" else ("CCBot, CCBot/2.0, CCBot/1.0" if k == "CCBot" else k)
    PL["rob"] = dict(bars=[dict(nm=lab(k), v=v, txt=f"{pct(v, N_PAGES)}%", hl=False) for k, v in names if v > 0]
                     + [dict(nm="any of the 14", v=R["pages_out"], txt=f"{pct(R['pages_out'], N_PAGES)}%", hl=True)])
    F["rob_top_name"] = names[0][0]; F["rob_top_pct"] = pct(names[0][1], N_PAGES)
    F["rob_zero_names"] = ", ".join(k for k, v in names if v == 0) or "none"
    F["rob_next_names"] = ", ".join(f"{k} ({pct(v, N_PAGES)}%)" for k, v in names[1:3])
    PL["rob"]["top"] = names[0][0]
    ca, cd = R["out_ccbot_allowed"], R["out_ccbot_disallowed"]
    F.update(rob_ccbot_allowed=n0(ca["pages"]), rob_ccbot_allowed_pct=pct(ca["pages"], R["pages_out"]), rob_ccbot_pages=n0(cd["pages"]),
             rob_5xx_hosts=n0(R["server_error"]["hosts"]), rob_5xx_pages=n0(R["server_error"]["pages"]),
             rob_redir_hosts=n0(R["redirect_unresolved"]["hosts"]), rob_redir_pages=n0(R["redirect_unresolved"]["pages"]),
             rob_redir_tok_pct=pct(R["redirect_unresolved"]["tokens"], N_TOKENS),
             rob_nocap_pages=n0(R["no_capture"]["pages"]),
             rob_multi_hosts=n0(R["multi_body_hosts"]), rob_multi_pages=n0(R["multi_body_pages"]["pages"]),
             rob_versioned_files=n0(R["versioned_files"]), rob_versioned_pages=n0(R["versioned_pages"]["pages"]),
             rob_wild_files=n0(R["wildcard_files"]), rob_wild_pages=n0(R["wildcard_pages"]["pages"]),
             rob_old_pages_out=n0(R["protego"]["pages_out"]), rob_old_pages_out_pct=pct(R["protego"]["pages_out"], N_PAGES),
             rob_old_tokens_out_pct=pct(R["protego"]["tokens_out"], N_TOKENS), rob_old_hosts_out=n0(R["protego"]["hosts_out"]),
             rob_changed_old_only=n0(R["changed"]["protego_only"]), rob_changed_new_only=n0(R["changed"]["rfc_only"]),
             rob_changed_new_5xx=n0(R["changed"]["rfc_only_5xx"]), rob_changed_new_group=n0(R["changed"]["rfc_only"] - R["changed"]["rfc_only_5xx"]),
             rob_redir_upper_pct=pct(R["pages_out"] + R["redirect_unresolved"]["pages"], N_PAGES))
    OP = R["protego"]["per_name_pages"]
    def oldv(k): return " / ".join(n0(OP[x]) for x in ('CCBot',) + SKIP) if k == "CCBot" else n0(OP[k])   # protego: CCBot, CCBot/2.0, CCBot/1.0
    rows = "".join(f"<tr><td>{lab(k)}</td><td class=\"n\">{oldv(k)}</td><td class=\"n\">{n0(v)}</td></tr>" for k, v in names)
    rows += f"<tr class=\"pl-tot\"><td><b>any of the 14 (opted out)</b></td><td class=\"n\"><b>{n0(R['protego']['pages_out'])}</b></td><td class=\"n\"><b>{n0(R['pages_out'])}</b></td></tr>"
    F["rob_parser_rows"] = rows
if RX: PL.setdefault("rob", {})["file"] = RX

# ---- 4. compliance gap ----
G = load("gap.json"); RC = load("recipe_comp.json"); RCC = load("recipe_comp_corrected.json")
FLOOR = {"bpb_c4_domains": 0.0114, "hellaswag_acc": 0.0015, "arc_easy_acc": 0.0041, "piqa_acc": 0.0033, "sciq_acc": 0.0053}
LAB = {"bpb_c4_domains": ("C4 bits per byte", "lower is better", 4), "hellaswag_acc": ("HellaSwag accuracy", "higher is better; chance 0.25", 4),
       "arc_easy_acc": ("ARC-Easy accuracy", "higher is better; chance 0.25", 4), "piqa_acc": ("PIQA accuracy", "higher is better; chance 0.5", 4), "sciq_acc": ("SciQ accuracy", "higher is better; chance 0.25", 4)}
if RC:
    F.update(gap_comp_epochs=f"{RC['epochs_at_160M']:.2f}", gap_run_pages=n0(RC["docs"]))
    src_ = RCC or RC   # the corrected list (bare-CR fix) when present; the runs read RC
    F.update(gap_comp_pages=n0(src_["docs"]), gap_comp_tokens_m=f"{src_['tokens'] / 1e6:.0f}")
    if RCC: F.update(gap_run_extra_pages=n0(RCC["pages_runs_held_extra"]), gap_run_extra_tokens=n0(RCC["tokens_runs_held_extra"]))
if G and all(k in G for k in ("first_wet_s0", "first_wet_s1", "l10_comp_s0", "l10_comp_s1")):
    rows, meas, ct = [], [], 0
    BETTER, WORSE = [], []
    for k, (lab, sub, dg) in LAB.items():
        a = [G[f"first_wet_s{i}"]["final"][k] for i in (0, 1)]; b = [G[f"l10_comp_s{i}"]["final"][k] for i in (0, 1)]
        ma, mb = sum(a) / 2, sum(b) / 2
        ss = sum((x - ma) ** 2 for x in a) + sum((x - mb) ** 2 for x in b); pooled = math.sqrt(ss / 2)
        sp = max(pooled, FLOOR[k]); z = abs(mb - ma) / sp
        better = (mb < ma) if k.startswith("bpb") else (mb > ma)
        verdict = "cannot tell" if z < 3 else ("compliant better" if better else "all pages better")
        ct += verdict == "cannot tell"
        (BETTER if better else WORSE).append(lab.split(" ")[0])
        if k == "sciq_acc": F.update(gap_sciq_seed_full=f"{abs(a[0] - a[1]) * 100:.1f}", gap_sciq_seed_comp=f"{abs(b[0] - b[1]) * 100:.1f}", gap_sciq_pooled=f"{pooled:.4f}")
        if k.startswith("bpb"): F.update(gap_c4_detect=f"{3 * sp:.3f}")
        src = "pooled" if pooled > FLOOR[k] else "reference"
        if k.startswith("bpb"): F.update(gap_c4_pooled=f"{pooled:.4f}", gap_c4_ref=f"{FLOOR[k]:.4f}")
        rows.append(f'<tr><td>{lab} ({sub})</td><td class="n">{ma:.{dg}f}</td><td class="n">{mb:.{dg}f}</td><td class="n">{mb - ma:+.{dg}f}</td>'
                    f'<td class="n">{sp:.4f} {"ref." if src == "reference" else "pooled"}</td><td>{verdict}: {z:.1f} spreads</td></tr>')
        meas.append(dict(label=lab, sub=sub, digits=dg, full=a, comp=b, floor=FLOOR[k], verdict=verdict,
                         verdict_line=f"gap {mb - ma:+.{dg}f}, {z:.1f} spreads of {sp:.4f}: {verdict}"))
    F["gap_table_rows"] = "\n".join(rows)
    andj = lambda l: l[0] if len(l) == 1 else ", ".join(l[:-1]) + " and " + l[-1]
    F["gap_dirs"] = f"Without the opted-out pages, {andj(BETTER)} moved the better way and {andj(WORSE)} the worse way"
    F["gap_reading"] = (f"{ct} of the 5 measures: cannot tell. " if ct else "") + (
        "Dropping the opted-out pages moved none of sparrow's five numbers by 3 spreads or more: at this size, on these measures, "
        "any cost of honouring the opt-outs is hidden by seed noise (cannot tell, which is not the same as no cost)." if ct == 5 else "See the table for which measures moved beyond 3 spreads.")
    F["gap_recap"] = "less than seed noise on all five measures" if ct == 5 else f"less than seed noise on {ct} of five measures"
    F["gap_summary"] = "\"cannot tell\" on all 5 measures" if ct == 5 else f"cannot tell on {ct} of 5"
    PL["gap"] = dict(measures=meas)
TH = load("robots_top_hosts.json")
if TH: F["gap_top_hosts_line"] = TH["line"]

# ---- 5. licences ----
RG = load("rights.json")
if RG:
    F.update(rights_notice=n0(RG["any_notice"]), rights_notice_pct=pct(RG["any_notice"], N_PAGES, 0), rights_reserved=n0(RG["reserved"]),
             rights_reserved_pct=pct(RG["reserved"], N_PAGES, 0), rights_cc=n0(RG["cc"]), rights_cc_pct=pct(RG["cc"], N_PAGES, 1), rights_public=n0(RG["public"]))
PL["lic"] = dict(layers=[dict(n=1, t="The page", d="its author's copyright: all rights reserved unless it says otherwise"),
                         dict(n=2, t="The crawler's terms", d="Common Crawl's terms of use: access to the archive, not to the pages"),
                         dict(n=3, t="The dataset licence", d="FineWeb's ODC-By 1.0: the compilation only (choice, cleaning, metadata)"),
                         dict(n=4, t="The access gate", d="none for FineWeb; a click-through or approval adds terms")])

# ---- 6. provenance ----
TD = load("takedown.json")
if TD:
    F.update(td_domains=n0(TD["domains"]), td_pool=n0(TD["pool_hits"]), td_pool_pages=n0(TD["pool_pages"]), td_fw=n0(TD["first_wet_hits"]),
             td_fineweb=n0(TD["fineweb_hits"]), td_seconds=f"{TD['seconds']:.0f}")
    PL["td"] = dict(domains=TD["domains"], pool=TD["pool_hits"], pool_pages=TD["pool_pages"], fw=TD["first_wet_hits"], fineweb=TD["fineweb_hits"])

# ---- the opening's four cards ----
FC = load("four.json")
if FC: PL["four"] = FC

# every @@key@@ in the parts must have a value
import re, glob
keys = set()
for f in glob.glob(os.path.join(PARTS, "*.html")): keys |= set(re.findall(r"@@([a-z0-9_]+)@@", open(f).read()))
for k in sorted(keys):
    if k not in F: F[k] = "[pending]"; PENDING.append(k)
json.dump(F, open(os.path.join(HERE, "facts.json"), "w"), indent=1, ensure_ascii=False)
with open(os.path.join(PARTS, "22_js_pl_data.js"), "w") as f:
    f.write("// written by src/data/make_page_data.py from src/data/out/*.json; do not edit by hand\nwindow.PL=" + json.dumps(PL, ensure_ascii=False, separators=(",", ":")) + ";\n")
if PENDING: print("PENDING:", " ".join(PENDING))

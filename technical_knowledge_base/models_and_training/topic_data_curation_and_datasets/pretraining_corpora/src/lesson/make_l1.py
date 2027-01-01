"""Lesson 1: turn the counting scripts' outputs (lesson/out/*.json) into the page's data (data/l1.json).

data/l1.json is read by build_data.py: its "facts" fill the @@l1_...@@ keys in the prose (exact decimals, half up),
the rest becomes window.PC.l1 for the figures. Fails loudly if an input is missing or disagrees with another.
"""
import json, math, os
from decimal import Decimal, ROUND_HALF_UP
H = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(f"{H}/out/l1_record.json")); C = json.load(open(f"{H}/out/l1_counts.json")); T = json.load(open(f"{H}/out/l1_tokens.json"))
def r(x, nd):  # round half up, printed with nd decimals
    return str(Decimal(str(x)).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP))
def n(x): return f"{int(x):,}"
def pct(a, b, nd=1): return r(100 * a / b, nd) + "%"
F = {}
# Common Crawl's announcement of CC-MAIN-2024-30 (read 2026-12-28): compressed TiB per file type
CC = [["WARC", 76.08, "every request, response and metadata record"], ["WAT", 17.68, "metadata of each record"],
      ["WET", 7.00, "plain text of each HTML page"], ["Non-200 responses", 2.59, "redirects, errors"],
      ["Columnar URL index", 0.22, "the index as Parquet tables"], ["URL index (CDX)", 0.19, "one line per capture"],
      ["robots.txt", 0.15, "the sites' crawler rules"]]
F["l1_wet_share_crawl"] = pct(7.00, 76.08)
F["l1_new_urls_seen"] = "1.55 billion"   # 2.5 billion pages minus 949 million new URLs (announcement)
s = R["warc0"]; cap = R["capture"]; wat = R["wat"]; wet = R["wet"]
assert s["responses"] == s["records"]["request"] == s["records"]["metadata"] == 20991
F.update({"l1_w0_resp": n(s["responses"]), "l1_w0_records": n(sum(s["records"].values())), "l1_w0_trunc": n(s["truncated_total"]),
          "l1_w0_trunc_len": n(s["truncated"]["length"]), "l1_w0_trunc_disc": n(s["truncated"]["disconnect"]),
          "l1_w0_trunc_pct": pct(s["truncated_total"], s["responses"]),
          "l1_w0_mb": r(s["warc_compressed_bytes"] / 1e6, 1), "l1_w0_wat_mb": r(s["wat_compressed_bytes"] / 1e6, 1),
          "l1_w0_wet_mb": r(s["wet_compressed_bytes"] / 1e6, 1), "l1_w0_wet_share": pct(s["wet_compressed_bytes"], s["warc_compressed_bytes"]),
          "l1_w0_unc_gb": r(s["response_block_bytes_total"] / 1e9, 2),
          "l1_w0_pdf": n(dict(s["payload_types_top"])["application/pdf"])})
rb = cap["response"]
F.update({"l1_block": n(rb["block_bytes"]), "l1_html": n(rb["payload_bytes"]), "l1_http": n(rb["block_bytes"] - rb["payload_bytes"]),
          "l1_html_lines": n(rb["html_lines"]), "l1_html_tags": n(rb["html_tags"]), "l1_rec_gz": n(rb["compressed_record_bytes"]),
          "l1_wat_resp": n(wat["response"]["bytes"]), "l1_wat_links": n(wat["response"]["n_links"]),
          "l1_wet_bytes": n(wet["text_bytes"]), "l1_wet_of_html": pct(wet["text_bytes"], rb["payload_bytes"]),
          "l1_wet_lines": n(len(wet["lines"]))})
k = wet["kinds"]; page = k["page text"]; rest_b = sum(v["bytes"] for kk, v in k.items() if kk != "page text")
assert page["bytes"] + rest_b == len(wet["text"].encode()) + 1, "section 8 explains the sum as masked text plus one line break"
F.update({"l1_kind_sum": n(page["bytes"] + rest_b), "l1_kind_text_lines": n(page["lines"]), "l1_kind_text_bytes": n(page["bytes"]),
          "l1_kind_rest_lines": n(len(wet["lines"]) - page["lines"]), "l1_kind_rest_bytes": n(rest_b),
          "l1_kind_rest_pct": pct(rest_b, rest_b + page["bytes"], 0), "l1_kind_menu_lines": n(k["menu"]["lines"]),
          "l1_first_text_line": str(next(i for i, (kk, _) in enumerate(wet["lines"]) if kk == "page text") + 1)})
# the pool
F.update({"l1_pool_pages": n(C["pages"]), "l1_pool_url_rm": n(C["url_removed"]), "l1_pool_after": n(C["after_url"]),
          "l1_pool_gb": r(C["bytes"] / 1e9, 1), "l1_pool_words": r(C["words"] / 1e9, 2) + " billion",
          "l1_pool_langs": str(C["languages"] - 1), "l1_pool_langs_other": str(C["languages"] - 11), "l1_pool_files_pct": pct(200, 90000, 2),   # one language label is "none" (1 page)
          "l1_pool_pages_min": n(min(C["per_warc_pages"])), "l1_pool_pages_max": n(max(C["per_warc_pages"]))})
L = {l[0]: l for l in C["lang"]}; en = L["en"]
F.update({"l1_en_pages": n(en[1]), "l1_en_pct": pct(en[1], C["after_url"], 0), "l1_en_gb": r(en[2] / 1e9, 1),
          "l1_en_words": r(en[3] / 1e9, 2) + " billion"})
NAMES = {"en": "English", "ru": "Russian", "de": "German", "zh": "Chinese", "es": "Spanish", "ja": "Japanese", "fr": "French",
         "it": "Italian", "pt": "Portuguese", "nl": "Dutch", "pl": "Polish", "tr": "Turkish"}
langs = [[NAMES.get(l[0], l[0]), l[1], l[2]] for l in C["lang"][:10]]
other = [sum(l[1] for l in C["lang"][10:]), sum(l[2] for l in C["lang"][10:])]
# tokens
ex = T["example"]; smp = T["sample"]; V = T["vocab"]
F.update({"l1_sent_bytes": n(ex["sentence_bytes"]), "l1_sent_words": n(ex["sentence_words"]),
          "l1_sent_tok_sparrow": n(len(ex["split"]["sparrow"])), "l1_sent_tok_gpt2": n(len(ex["split"]["gpt2"])),
          "l1_sent_tok_qwen": n(len(ex["split"]["qwen2.5"])),
          "l1_page_bytes": n(ex["page_bytes"]), "l1_page_words": n(ex["page_words"]),
          "l1_page_tok_sparrow": n(ex["page_tokens"]["sparrow"]), "l1_page_tok_gpt2": n(ex["page_tokens"]["gpt2"]),
          "l1_page_tok_qwen": n(ex["page_tokens"]["qwen2.5"]),
          "l1_v_gpt2": n(V["gpt2"]), "l1_v_qwen": n(V["qwen2.5"]), "l1_v_sparrow": n(V["sparrow"])})
w, t = smp["wet"], smp["trafilatura"]; pp = w["sparrow_per_page"]
F.update({"l1_s_pages": n(smp["pages"]), "l1_s_mb": r(w["bytes"] / 1e6, 1), "l1_s_words": r(w["words"] / 1e6, 1) + " million",
          "l1_s_tok_sparrow": r(w["tokens"]["sparrow"] / 1e6, 1) + " million", "l1_s_tok_gpt2": r(w["tokens"]["gpt2"] / 1e6, 1) + " million",
          "l1_s_tok_qwen": r(w["tokens"]["qwen2.5"] / 1e6, 1) + " million",
          "l1_s_spread": pct(w["tokens"]["sparrow"] - w["tokens"]["qwen2.5"], w["tokens"]["qwen2.5"], 0),
          "l1_bpt_wet": r(w["bytes_per_token"]["sparrow"], 2), "l1_bpt_wet_gpt2": r(w["bytes_per_token"]["gpt2"], 2),
          "l1_bpt_wet_qwen": r(w["bytes_per_token"]["qwen2.5"], 2),
          "l1_bpt_tra": r(t["bytes_per_token"]["sparrow"], 2), "l1_bpt_tra_gpt2": r(t["bytes_per_token"]["gpt2"], 2),
          "l1_bpt_tra_qwen": r(t["bytes_per_token"]["qwen2.5"], 2),
          "l1_bpt_median": r(pp["median_bytes_per_token"], 2), "l1_top1_pages": n(pp["top1pct_pages"]),
          "l1_top1_share": pct(pp["top1pct_token_share"], 1, 0), "l1_top1_bpt": r(pp["top1pct_bytes_per_token"], 2),
          "l1_rest_bpt": r(pp["rest_bytes_per_token"], 2), "l1_ruled_pages": n(pp["after_rules_pages"]),
          "l1_ruled_bpt": r(pp["after_rules_bytes_per_token"], 2),
          "l1_big_kb": n(round(pp["biggest"][0]["bytes"] / 1e3)), "l1_big_tok": n(pp["biggest"][0]["tokens"]),
          "l1_s_tra_mb": r(t["bytes"] / 1e6, 1), "l1_s_tra_pct": pct(t["bytes"], w["bytes"], 0)})
c4 = T["c4"]; bits = c4["bpb"] * c4["bytes"]; bpt = bits / c4["sparrow_tokens"]
F.update({"l1_c4_bytes": n(c4["bytes"]), "l1_c4_docs": n(c4["docs"]), "l1_c4_tok": n(c4["sparrow_tokens"]),
          "l1_c4_bpt": r(c4["bytes"] / c4["sparrow_tokens"], 2), "l1_c4_bpb": r(c4["bpb"], 3),
          "l1_c4_bits": n(round(bits)), "l1_c4_bits_per_tok": r(bpt, 3), "l1_c4_nats": r(bpt * math.log(2), 3),
          "l1_c4_tok_gpt2": n(c4["tokens"]["gpt2"]), "l1_c4_bpt_gpt2": r(c4["bytes"] / c4["tokens"]["gpt2"], 2), "l1_c4_bpt_qwen": r(c4["bytes"] / c4["tokens"]["qwen2.5"], 2), "l1_c4_tok_qwen": n(c4["tokens"]["qwen2.5"]),
          "l1_c4_bits_gpt2": r(bits / c4["tokens"]["gpt2"], 2), "l1_c4_bits_qwen": r(bits / c4["tokens"]["qwen2.5"], 2)})
if "pool_en" in T:
    pe = T["pool_en"]; assert pe["pages"] == en[1], (pe["pages"], en[1])
    F.update({"l1_en_tok": r(pe["sparrow_tokens"] / 1e9, 2) + " billion", "l1_en_bpt": r(pe["bytes"] / pe["sparrow_tokens"], 2)})
# lesson 1, review round 1: repeats, truncation by type, pages missing from WET, FineWeb matching, the two English counts
assert [l for l in C["lang"] if l[0] == "none"][0][1] == 1
RP = json.load(open(f"{H}/out/l1_repeats.json")); TR = json.load(open(f"{H}/out/l1_trunc.json")); MS = json.load(open(f"{H}/out/l1_missing.json"))
FM = json.load(open(f"{H}/out/fw_match.json")); EN = json.load(open(f"{H}/out/l1_english.json"))
assert RP["pages"] == C["pages"] and EN["top_en"] == en[1] and FM["fineweb_rows"] == 573449
assert sum(TR["responses_by_kind"].values()) == s["responses"] and sum(TR["truncated_by_kind"].values()) == s["truncated_total"]
F.update({"l1_rep_distinct": n(RP["distinct_urls"]), "l1_rep_url_pages": n(RP["pages_with_a_repeated_url"]), "l1_rep_urls": n(RP["urls_seen_twice_or_more"]), "l1_rep_url_max": str(RP["max_captures_of_one_url"]), "l1_rep_text_pages": n(RP["pages_whose_text_repeats"]),
          "l1_rep_text_pct": pct(RP["pages_whose_text_repeats"], RP["pages"]), "l1_rep_top": n(RP["most_repeated_text_pages"]),
          "l1_trunc_pdf": n(TR["truncated_by_kind"]["pdf"]), "l1_trunc_html": n(TR["truncated_by_kind"]["html"]),
          "l1_w0_html": n(TR["responses_by_kind"]["html"]), "l1_w0_wet_pages": n(C["per_warc_pages"][0]),
          "l1_miss_tables": n(MS["warc_tables"]), "l1_miss_pages": n(MS["pages_missing_from_wet"]),
          "l1_miss_empty": n(MS["of_them_with_no_extracted_text"]), "l1_miss_maxk": n(MS["largest_k"]), "l1_miss_w0": n(MS["warc0_missing_from_wet"]), "l1_miss_w0_empty": n(MS["warc0_with_no_extracted_text"]),
          "l1_fw_rows": n(FM["fineweb_rows"]), "l1_fw_in_wet": n(FM["matched_to_wet_pages"]),
          "l1_fw_not_wet": n(FM["fineweb_rows"] - FM["matched_to_wet_pages"]),
          "l1_fw_checked_warc": n(FM["unmatched_in_built_warc_tables"]), "l1_fw_found_warc": n(FM["of_them_found_there"]),
          "l1_fw_matched": n(FM["matched_to_wet_pages"] + FM["of_them_found_there"]),
          "l1_fw_left": n(FM["fineweb_rows"] - FM["matched_to_wet_pages"] - FM["of_them_found_there"]),
          "l1_fw_state": ("all matched to our pages" if FM["fineweb_rows"] == FM["matched_to_wet_pages"] + FM["of_them_found_there"] else
                          "all matched to our pages except " + n(FM["fineweb_rows"] - FM["matched_to_wet_pages"] - FM["of_them_found_there"])
                          + ", which wait for the world to finish extracting text from its last " + n(200 - FM["warc_tables_built"]) + " WARC files"),
          "l1_fw_wait": ("" if FM["warc_tables_built"] == 200 else
                         " The world is still extracting text from the HTML of the pool's WARC files, a few minutes a file, expected to finish overnight: "
                         + n(200 - FM["warc_tables_built"]) + " files are left, and the " + n(FM["fineweb_rows"] - FM["matched_to_wet_pages"] - FM["of_them_found_there"])
                         + " rows from them wait."),
          "l1_fw_main": ("there are " + n(FM["fineweb_rows"]) + " from these files, and every one matches one of our pages."
                         if FM["fineweb_rows"] == FM["matched_to_wet_pages"] + FM["of_them_found_there"] else
                         "there are " + n(FM["fineweb_rows"]) + " from these files, being matched to our pages (the aside gives the state)."),
          "l1_fw_matching": ("All " + n(FM["fineweb_rows"] - FM["matched_to_wet_pages"]) + " are found in those tables, so every row is matched."
                             if FM["warc_tables_built"] == 200 and FM["fineweb_rows"] == FM["matched_to_wet_pages"] + FM["of_them_found_there"] else
                             "That extraction is still running, a few minutes a WARC file, expected to finish overnight. In the " + n(FM["warc_tables_built"])
                             + " WARC files done so far lie " + n(FM["unmatched_in_built_warc_tables"]) + " of those rows, and all are found; so far "
                             + n(FM["matched_to_wet_pages"] + FM["of_them_found_there"]) + " rows are matched, and " + n(FM["fineweb_rows"] - FM["matched_to_wet_pages"] - FM["of_them_found_there"])
                             + " wait for the last " + n(200 - FM["warc_tables_built"]) + " WARC files."),
          "l1_fw_tables": n(FM["warc_tables_built"]), "l1_fw_tables_left": n(200 - FM["warc_tables_built"]), "l1_fw_rows_min": n(FM["rows_per_warc_min"]), "l1_fw_rows_max": n(FM["rows_per_warc_max"]),
          "l1_en65_pages": n(EN["passes_065"]), "l1_en65_pct": pct(EN["passes_065"], C["after_url"], 0),
          "l1_en_fail65": n(EN["top_en_fails_065"]),
          "l1_s_top_en": n(EN["sample_065"]["top_en"]), "l1_s65_pages": n(EN["sample_065"]["passes_065"]),
          "l1_s65_bpt": r(EN["sample_065"]["bytes_per_token"], 2), "l1_s65_top1": pct(EN["sample_065"]["top1pct_token_share"], 1, 0),
          "l1_en65_tok": r(EN["pool_065"]["sparrow_tokens"] / 1e9, 2) + " billion",
          "l1_en65_bpt": r(EN["pool_065"]["bytes"] / EN["pool_065"]["sparrow_tokens"], 2)})
assert EN["sample_065"]["top_en_with_trafilatura"] == smp["pages"]
T65 = json.load(open(f"{H}/out/l1_tra065.json"))
assert FM["unmatched_in_built_warc_tables"] == FM["of_them_found_there"], "the aside says every row that falls in a built table is found"
TR = json.load(open(f"{H}/out/l1_trunc.json")); assert set(TR["all_by_http_status"]) == {"200"}, "section 3's aside says every response has status 200"
_t = json.load(open(f"{H}/out/l1_tokens.json"))["sample"]; _c = json.load(open(f"{H}/out/l1_tokens.json"))["c4"]
_w, _x, _r = _t["wet"]["bytes_per_token"]["sparrow"], _t["trafilatura"]["bytes_per_token"]["sparrow"], _t["wet"]["sparrow_per_page"]["rest_bytes_per_token"]
F.update({"l1_gap_rise": f"{_r - _w:.2f}", "l1_gap_tra": f"{_x - _w:.2f}", "l1_gap_c4": f"{_c['bytes'] / _c['sparrow_tokens'] - _w:.2f}"})
F.update({"l1_gap_tra_pct": f"{100 * (_r - _w) / (_x - _w):.0f}%", "l1_gap_c4_pct": f"{100 * (_r - _w) / (_c['bytes'] / _c['sparrow_tokens'] - _w):.0f}%"})
TP = json.load(open(f"{H}/out/l1_top1.json")); assert TP["top1_pages"] == 1165
F.update({"l1_top1_fail65": n(TP["top1_pages"] - TP["top1_pass_065"]), "l1_top1_pass65": n(TP["top1_pass_065"])})
F.update({"l1_t65_pages": n(T65["pages"]), "l1_t65_bpt_wet": r(T65["wet"]["bytes_per_token"], 2), "l1_t65_bpt_tra": r(T65["trafilatura"]["bytes_per_token"], 2)})
KB = json.load(open(f"{H}/out/l1_kinds_bpt.json"))   # section 6: our page's own text against the lines around it (l1_kinds_bpt.py)
F.update({"l1_kb_text": r(KB["page text"]["bytes_per_token"], 2), "l1_kb_rest": r(KB["other"]["bytes_per_token"], 2)})
F.update({"l1_kb_text_nl": r(KB["page text"]["without_line_breaks_bytes_per_token"], 2), "l1_kb_rest_nl": r(KB["other"]["without_line_breaks_bytes_per_token"], 2),
          "l1_fw_pct": pct(FM["fineweb_rows"], C["pages"]),   # FineWeb rows against the pool's WET pages
          "l1_bpt_wet3": r(_w, 3), "l1_bpt_tra3": r(_x, 3), "l1_rest_bpt3": r(_r, 3), "l1_c4_bpt3": r(_c["bytes"] / _c["sparrow_tokens"], 3)})
SP = os.path.join(H, "out", "fw_spread.json")
if os.path.exists(SP):
    S = json.load(open(SP)); done = S["files"]
    F.update({"l1_fw_files": n(S["files_in_crawl"]), "l1_fw_other_checked": ("next file" if len(done) == 1 else "next %d files" % len(done)),
              "l1_fw_other_rows": n(sum(x["rows"] for x in done)), "l1_fw_other_hits": "not one"})
    assert sum(x["rows_from_pool_warcs"] for x in done) == 0, "the prose says no row: rewrite it"
    F["l1_fw_files_left"] = n(S["files_in_crawl"] - 1 - len(done))
# what the page shows of each record: shortened, with tokens and the server address left out
import re
def tidy(h):
    out = []
    for line in h.splitlines():
        key = line.split(":")[0]
        if key in ("Report-To", "NEL", "CF-RAY", "alt-svc", "x-xss-protection", "x-content-type-options", "x-frame-options",
                   "pragma", "expires", "CF-Cache-Status", "vary", "Connection", "Cache-Control"): continue
        if key == "set-cookie": line = "set-cookie: (a session cookie, value left out)"
        if key == "WARC-IP-Address": line = "WARC-IP-Address: (the server's address, left out)"
        out.append(line)
    return "\n".join(out)
for kk in ("request", "response", "metadata"):
    cap[kk]["warc_headers"] = tidy(cap[kk]["warc_headers"])
cap["response"]["http_headers"] = tidy(cap["response"]["http_headers"])
html = re.sub(r'(csrfTokenValue = ")[^"]+"', r'\1(token left out)"', cap["response"]["payload_head"])
cap["response"]["payload_head"] = html
J = wat["response"]["json"]; E = J["Envelope"]; P = E["Payload-Metadata"]["HTTP-Response-Metadata"]
wat_view = {"Container": {k: J["Container"][k] for k in ("Filename", "Offset")},
            "Envelope": {"WARC-Header-Metadata": {k: E["WARC-Header-Metadata"][k] for k in ("WARC-Type", "WARC-Date", "WARC-Target-URI", "Content-Length")},
                         "Payload-Metadata": {"HTTP-Response-Metadata": {
                             "Response-Message": P["Response-Message"], "Headers": {"Content-Type": P["Headers"]["Content-Type"], "Server": P["Headers"]["Server"]},
                             "HTML-Metadata": {"Head": {"Title": P["HTML-Metadata"]["Head"]["Title"], "Metas": "(%d entries)" % len(P["HTML-Metadata"]["Head"]["Metas"]),
                                                        "Scripts": "(%d entries)" % len(P["HTML-Metadata"]["Head"]["Scripts"])},
                                               "Links": P["HTML-Metadata"]["Links"][:3] + ["(%d more links)" % (len(P["HTML-Metadata"]["Links"]) - 3)]}}}}}
# reading times, measured with html_utils/audit_pages.mjs after a build (lesson/reading_time.json)
rt = os.path.join(H, "reading_time.json")
RT = json.load(open(rt)) if os.path.exists(rt) else {"read": "not measured yet", "adv": "not measured yet"}
F["l1_read"] = RT["read"]; F["l1_adv"] = RT["adv"]
data = {"facts": F, "cc": CC, "langs": langs, "other": other, "after_url": C["after_url"],
        "split": ex["split"], "sentence": ex["sentence"], "lines": [[kk, t.replace("\u2014", "--")] for kk, t in wet["lines"]], "kinds": k,
        "bpt": {"wet": w["bytes_per_token"], "trafilatura": t["bytes_per_token"]},
        "c4": {"bytes": c4["bytes"], "bits": bits, "tokens": c4["tokens"]},
        "rec": {"request": cap["request"]["warc_headers"], "response": cap["response"]["warc_headers"],
                "http": cap["response"]["http_headers"], "html": cap["response"]["payload_head"][:1400],
                "metadata": cap["metadata"]["warc_headers"], "meta_body": cap["metadata"]["payload_head"],
                "wet_head": wet["headers"]},
        "wat": wat_view}
json.dump(data, open(os.path.join(H, "..", "data", "l1.json"), "w"), indent=0, ensure_ascii=False)
print(len(F), "facts"); print(json.dumps(F, indent=0))

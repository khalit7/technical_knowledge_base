# Run by mg_numbers.py: the sentences that state an outcome, each behind the check that makes it true.
Tt, Tm = (lambda c: T14(c, "out_tok_s")), (lambda c: T14(c, "tpot_ms", "median"))
F1 = lambda c: T14(c, "ttft_ms", "median")
assert tpt(b14fp, 1) < Tm(1) and all(tok(b14fp, c) > 1.35 * Tt(c) and tpt(b14fp, c) < Tm(c) for c in (16, 64, 256))
assert ttf(b14fp, 256) > 1.5 * F1(256) and kv["14fp"] // 768 < kv["14tp"] // 768 < 256
pre14 = {int(lv_["metrics"]["preemptions"]) for lv_ in b14fp["c256"]["repeats"]}; assert pre14 == {275} and all(r["metrics"]["preemptions"] == 0 for r in b14fp["c64"]["repeats"]) and tok(b14fp, 256) < tok(b14fp, 64) and b14fp["c256"]["repeats"][0]["summary"]["requests"] == 1024
fill["fp8_text"] = (f'With 64 users that card makes {f(tok(b14fp, 64))} tokens a second at {f(tpt(b14fp, 64), 1)} ms each; the bf16 model over two cards makes {f(Tt(64))} at {f(Tm(64), 1)}. '
    f'The fp8 card is ahead at every load we tried: it reads about the same bytes per card, never crosses, and multiplies 8-bit numbers faster (lesson 8). The second card buys room: about {fill["conv14"]} such conversations against {f(kv["14fp"] // 768)}.')
pf, pt = pro(b14fp, 2048), pro(b14tpp, 2048); assert pf < .55 * pt; x14 = 97 * R(L["allreduce_shm"]["14B_2048"]["us"], 0) / 1e3; assert .45 < x14 / pt < .55
fill["fp8_why"] = (f'Prompts show both reasons, the faster arithmetic and the crossing: one of 2,048 tokens takes the fp8 card {f(pf)} ms and the two bf16 cards {f(pt)}, of which about {f(x14)} are crossing (97 all-reduces of {f(L["allreduce_shm"]["14B_2048"]["us"])} &micro;s). With 256 users the fp8 card makes slightly fewer tokens than with 64, because its cache overflows: in 1,024 requests, a running answer was put out {min(pre14)} times and its text read again (lesson 4\'s preemption). '
    f'The rest queue: about {f(kv["14fp"] // 768)} run together, which keeps the token at {f(tpt(b14fp, 256), 1)} ms, but the median first token takes {f(ttf(b14fp, 256) / 1e3)} s, against {f(F1(256) / 1e3)} s on the two cards.')
assert 256 * 768 == 196608 < kv["7one"] and all(r["metrics"]["preemptions"] == 0 for r in one["c256"]["repeats"])
fill["room_text"] = f'More room does not by itself mean more tokens a second. The 7B\'s 256 users need 256 &times; 768 = 196,608 tokens of cache and one card has {fill["kv7"]}, so in section 1 the extra room went unused.'
assert 2 * kv["14fp"] == kv["14tp"] and 2 * tok(b14fp, 64) > 1.5 * tok(b14pp, 256)
fill["fp8_two"] = (f'<b>So the best use of both cards for the 14B</b> is likely fp8 on each, as two replicas: 2 &times; {f(tok(b14fp, 64))} = {f(2 * R(tok(b14fp, 64), 0))} tokens a second for 128 users, calculated, not run. They have the split\'s cache room too. '
    f'That leaves the split one reason, the exact bf16 numbers; whether you need them is lesson 8\'s test.')
assert tpt(b14pp, 1) > 1.4 * Tm(1) and tok(b14pp, 16) < Tt(16) and tok(b14pp, 64) > 1.15 * Tt(64) and tok(b14pp, 256) > 1.5 * Tt(256)
assert kv["14pp"] > kv["14tp"] and tpt(b14pp, 64) < Tm(64) and tpt(b14pp, 256) < Tm(256)
fill["pp_text"] = (f'For one user tensor parallelism wins easily: {f(Tm(1), 1)} ms per token against {f(tpt(b14pp, 1), 1)}, because in the pipeline one card is always waiting. '
    f'At 16 users it still leads. At 64 the pipeline is ahead, {f(tok(b14pp, 64))} tokens a second against {f(Tt(64))}, likely because its groups now keep both cards busy and almost nothing is sent. Each user\'s token comes sooner too, {f(tpt(b14pp, 64), 1)} ms against {f(Tm(64), 1)}.')
fill["pp_256"] = f'At 256 users the pipeline\'s lead is wider, but there not all conversations fit, and it has a little more cache room ({f(kv["14pp"])} tokens against {f(kv["14tp"])}).'
r7 = lg(pp2)["kv_tokens"] / kv["7one"]; assert 3.05 < r7 < 3.15 and tok(pp2, 256) < tok(rep2, 256)
assert abs(tpt(pp2, 1) / tpt(one, 1) - 1) < .015
fill["pp7_text"] = f'The 7B, which fits one card, shows both sides. A user alone waits {f(tpt(pp2, 1), 2)} ms per token in the pipeline, {fill["one1"]} on one card. With 256 users the pipeline makes {f(tok(pp2, 256))} tokens a second, close to two replicas\' {f(tok(rep2, 256))}, and has more cache room than they have.'
assert r7 > 2

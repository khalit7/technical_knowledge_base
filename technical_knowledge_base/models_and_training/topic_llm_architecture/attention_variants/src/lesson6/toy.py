"""toy.py: every toy number of lesson 6, by hand and in PyTorch -> out/toy.json. CPU, a second.
Lesson 0's three words and rows (width 2): "dog" (0, 2), "bone" (2, 0), "the" (1, 0); heads of width 1, as in lesson 2; no division
(the square root of a width of 1 is 1). The last word, "the", asks.
  mha   lesson 2's two heads, each with its own tables: head 1 query (2, 0), key (1, -1), value (1, 0); head 2 all three (0, 1).
  mqa   two query heads, one key table (1, -1) and one value table (1, 0) shared: head 1 query (2, 0), head 2 query (-2, 0).
  gqa   four query heads in two groups: group 1 = the two MQA heads (key (1, -1), value (1, 0)); group 2 shares key (0, 1) and value (0, 1)
        (lesson 2's head 2) between head 3, query (0, 1), and head 4, query (1, 0).
  mla   a latent of two numbers per token, the row itself (down-projection the identity), wider than a head's width of 1; both heads ask
        with query table (2, 0); head 1 rebuilds key and value as the latent's first number, head 2 as its second. Absorbed: head 2's
        query moved onto the latent, 2 x (0, 1) = (0, 2). The check: MQA with one shared key and one shared value per word (the same 2
        numbers) cannot give these weights, since head 2 weighs bone and the equally and head 1 does not. mqa_cannot tests only that
        weight pattern; the argument: head 2's query is nonzero, so equal weights on bone and the force equal one-number shared keys,
        and equal keys would force equal weights for head 1 too, which it does not give.
  rope  a quarter turn per place (dog at place 1, bone 2, the 3), chosen for easy sums. Head 2 again, its content key c = the latent's second
        number, made a pair (c, 0) so RoPE can turn it; its query table makes the pair (2, 0) for "the". The trap: a key of two numbers (c, 0) rotated by its
        place, scored by the query (2, 0) rotated by its place; the number that multiplies c depends on the distance. The fix: the content key
        c is not rotated (absorbed query (0, 2) on the latent for every word, as in the absorb example), plus a position key of two numbers shared by all heads, r = (first + second, 0),
        rotated by its place, against a position query (1, 0) rotated by the asking word's place.
Also the bytes per token of robin and the guest by the formula layers x 2 x key-value heads x head width x 2 bytes (bf16)."""
import json, math, os, torch
H = os.path.dirname(os.path.abspath(__file__)); os.makedirs(os.path.join(H, "out"), exist_ok=True)
X = torch.tensor([[0., 2.], [2., 0.], [1., 0.]], dtype=torch.float64)        # dog, bone, the
M = torch.triu(torch.full((3, 3), float("-inf"), dtype=torch.float64), 1)     # causal mask
r = lambda t, n=4: [round(float(v), n) for v in torch.as_tensor(t).flatten()]


def head(q, k, v):
    """q, k, v: one number per word (width 1). The last word's weights and what it brings back; the whole score matrix too."""
    s = q[:, None] * k[None, :] + M; w = s.softmax(-1)
    return dict(q=r(q), k=r(k), v=r(v), scores_last=r(s[-1], 3), weights_last=r(w[-1], 4), out_last=round(float(w[-1] @ v), 4))


T = lambda a: torch.tensor(a, dtype=torch.float64)
out = dict(rows=dict(dog=[0, 2], bone=[2, 0], the=[1, 0]))
# MHA: lesson 2's two heads, each with its own key and value: 4 numbers kept per word
out["mha"] = dict(head1=head(X @ T([2., 0.]), X @ T([1., -1.]), X @ T([1., 0.])), head2=head(X @ T([0., 1.]), X @ T([0., 1.]), X @ T([0., 1.])), kept_per_word=4)
# MQA: one key and one value per word, read by both heads
k1, v1 = X @ T([1., -1.]), X @ T([1., 0.])
out["mqa"] = dict(head1=head(X @ T([2., 0.]), k1, v1), head2=head(X @ T([-2., 0.]), k1, v1), kept_per_word=2,
                  lesson2_head2_with_shared=head(X @ T([0., 1.]), k1, v1))       # lesson 2's head 2 forced to the shared key and value
# GQA: two groups of two
k2, v2 = X @ T([0., 1.]), X @ T([0., 1.])
out["gqa"] = dict(head1=out["mqa"]["head1"], head2=out["mqa"]["head2"], head3=head(X @ T([0., 1.]), k2, v2), head4=head(X @ T([1., 0.]), k2, v2),
                  kept_per_word=4, mha_would_keep=8, mqa_would_keep=2)
# MLA: two numbers per word (the row itself), every head rebuilds its own key and value
L = X.clone(); q = X @ T([2., 0.])
h1 = head(q, L @ T([1., 0.]), L @ T([1., 0.])); h2 = head(q, L @ T([0., 1.]), L @ T([0., 1.]))
qt = q[-1] * T([0., 1.])                                                     # absorbed: head 2's query moved onto the latent
s_abs = L @ qt + M[-1]; w_abs = s_abs.softmax(-1); avg_c = w_abs @ L
# MQA with the same 2 numbers per word: one shared key per word; head 2 weighs bone and the equally, head 1 does not
w1, w2 = h1["weights_last"], h2["weights_last"]
out["mla"] = dict(latent=[r(x) for x in L], head1=h1, head2=h2, kept_per_word=2, mqa_cannot=bool(abs(w2[1] - w2[2]) < 1e-9 and abs(w1[1] - w1[2]) > 1e-3),
                  absorbed=dict(q_tilde=r(qt), scores_last=r(s_abs, 3), weights_last=r(w_abs, 4), avg_latent=r(avg_c, 4), out=round(float(avg_c[1]), 4)))
c = L @ T([0., 1.])                                                          # head 2's content key: the latent's second number
# RoPE: a quarter turn per place
def rot(v, places):
    a = math.pi / 2 * places; R = T([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); return R @ v
pl = [1, 2, 3]; t = 3
# the trap: key (c_j, 0) rotated by place j, query (2, 0) rotated by place t; score = [q . R(j - t) (1, 0)] x c_j
fold = [round(float(rot(T([2., 0.]), t) @ rot(T([1., 0.]), j)), 4) for j in pl]
trap_scores = [round(fold[i] * float(c[i]), 4) for i in range(3)]
# the fix: content (absorbed, unrotated) plus a shared position key r_j = (first + second, 0) rotated by place j, position query (1, 0) rotated by t
rk = [rot(T([float(X[i, 0] + X[i, 1]), 0.]), pl[i]) for i in range(3)]; rq = rot(T([1., 0.]), t)
pos = [round(float(rq @ rk[i]), 4) for i in range(3)]
content = r(L @ qt, 4)                                                       # folded q~ = (0, 2) on the latent, head 2's
tot = T([content[i] + pos[i] for i in range(3)]); w = tot.softmax(-1)
out["rope"] = dict(places=pl, folded_query_per_word=fold, trap_scores=trap_scores, content_key=r(c), q_tilde=r(qt),
                   pos_key_before=[[float(X[i, 0] + X[i, 1]), 0.0] for i in range(3)], pos_key=[r(k_, 4) for k_ in rk], pos_query=r(rq, 4),
                   content_scores=content, pos_scores=pos, total_scores=r(tot, 4), weights=r(w, 4), out=round(float(w @ c), 4), kept_per_word=4)
# bytes per token, bf16 (2 bytes a number): layers x 2 x key-value heads x head width x 2
bpt = lambda L, kv, hd: L * 2 * kv * hd * 2
out["bytes"] = dict(robin=dict(layers=8, kv=8, q=8, hd=64, width=512, numbers_per_layer=2 * 8 * 64, bytes=bpt(8, 8, 64)),
                    guest=dict(layers=24, kv=2, q=14, hd=64, width=896, numbers_per_layer=2 * 2 * 64, bytes=bpt(24, 2, 64), mha_bytes=bpt(24, 14, 64)),
                    guest_ctx=32768, guest_ctx_bytes=bpt(24, 2, 64) * 32768, guest_ctx_mha_bytes=bpt(24, 14, 64) * 32768)
json.dump(out, open(os.path.join(H, "out/toy.json"), "w"), indent=1); print(json.dumps(out, indent=1))

"""For every symbol of the decoder: the course lesson that teaches it. Values are the page's link macros (page_text.py), or plain words when no maths is behind the symbol."""
NAME = 'a name in this paper, no maths behind it'
SCORE = '<<2#vc-dot>>'; SOFT = '<<1#fx-soft>>'; MM = '<<3#mx-mm>>'; TR = '<<3#mx-tr>>'; LN = '<<1#fx-log>>'; COND = '<<12#pz-cond>>'; E = '<<12#pz-exp>>'; EST = '<<16#er-est>>'
SD = '<<12#pz-var>>'; KL = '<<14#xe-kl>>'; DIR = '<<14#xe-dir>>'; PEN = '<<14#it-s10|lesson 14, A10>>'; GRAD = '<<4#dg-grad>>'; THETA = '<<13#ml-lik>>'; RATIO = '<<19#sg-imp>> (a ratio of two models)'
LESSON = {
 'attn': dict(Q=SCORE, K=SCORE, T=TR, V='<<3#mx-mv>> (a weighted mix of rows)', dk='<<2#vc-vec>>; why the square root: <<12#pz-var>>', sm=SOFT, att=MM),
 'mha': dict(WQ='<<3#mx-map>>', WK='<<3#mx-map>>', WV='<<3#mx-map>>', WO='<<3#mx-map>>', head=NAME, h=NAME, cat=NAME + ' (it joins rows side by side)', Q=SCORE),
 'ln': dict(a='<<3#mx-mv>>', ai='<<2#vc-vec>>', mu=E, sig=SD, g='<<6#mg-norm>>', b='<<3#mx-tr>>', odot='multiply entry by entry; the layer: <<6#mg-norm>>', f='<<5#bp-hid>>', H=NAME, h='<<5#bp-hid>>'),
 'lm': dict(L1='<<13#ml-mle>>', U=NAME, ui='<<14#xe-sur>>', ctx=COND, P=COND, bar=COND, Theta=THETA, log=LN),
 'adam': dict(gt=GRAD, nabla=GRAD, gt2='<<12#pz-var>> (an average square)', mt='<<10#gd-mom>> (a fading sum)', vt='<<10#gd-mom>> (the same, of squares)', hat=EST, b1t='<<1#fx-exp>>', beta='<<10#gd-mom>>', alpha='<<0#m0-upd>>; <<10#gd-limit>>', eps='<<18#fl-over>> (no division by 0)', theta=THETA, arrow='<<0#m0-upd>>'),
 'lora': dict(W0='<<3#mx-mv>>', x='<<2#vc-vec>>', dW='<<9#sv-lora|lesson 9, LoRA>>', B='<<9#sv-low>>', A='<<9#sv-low>>', h='<<3#mx-comp>>'),
 'chin': dict(Lhat='<<14#xe-cross>>; the hat: <<16#er-est>>', N=NAME, D=NAME, E='<<14#xe-floor>>', A=NAME + ' (fitted numbers)', al='<<1#fx-axes>> (power laws)', **{'def': NAME}),
 'nce': dict(LN='<<15#mi-nce>>', EX=E, X='<<15#mi-nce>>', fk='<<15#mi-nce>>', xtk='<<15#mi-nce>>', ct='<<15#mi-nce>>', xj='<<1#fx-sum>>'),
 'ddpm': dict(E=E, x0='<<21>>', eps='<<12#pz-norm>>', epth='<<21>>', abar='<<21>>; the product: <<1#fx-sum>>', t='<<21>>', norm='<<2#vc-len>>', **{'def': NAME}),
 'rlhf': dict(phi=THETA, pirl=COND, pisft=PEN, Ed='<<19#sg-mc>>', r='<<19#sg-score>>', beta=PEN, gamma='<<11#cv-kkt>> (a price in a loss)', Dpre=NAME),
 'ppo': dict(Ehat='<<19#sg-mc>>', rt=RATIO, Ahat='<<19#sg-base>> (reward minus baseline)', eps=NAME + ' (a setting)', clip='no lesson: it keeps a number inside a range', min='no lesson: the smaller of two numbers', theta=THETA),
 'dpo': dict(pith=COND, piref=PEN, yw=NAME, D='<<12#pz-exp>> (an average over data)', sig='<<1#fx-sig>>', beta=PEN, semi=NAME),
 'grpo': dict(A='<<19#sg-base>>', rt=NAME, ri='<<19#sg-score>>', r='<<2#vc-vec>>', mean=E, std='<<16#er-sd>>'),
 'kl3': dict(DKL=KL + '; estimated from draws: <<19#sg-mc>>', bars=DIR, o=NAME, ctx=COND, q=NAME, pref=PEN, pth=COND),
 'elbo': dict(L='<<20#lv-elbo>>', th='<<20#lv-vae>>', xi='<<2#vc-vec>>', z='<<20#lv-lat>>', q='<<20#lv-elbo>>; the network: <<20#lv-vae>>', pz='<<20#lv-lat>>', pxz='<<20#lv-split>>', KL='<<20#lv-split>>; <<14#xe-kl>>', E='<<20#lv-split>>; by draws: <<19#sg-rep>>', log=LN),
}

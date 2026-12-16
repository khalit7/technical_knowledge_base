// ---- Reading, section 6: "Which family when", a small decision tree (the old map page's, re-linked to the lessons) ----
(function(){
  const el=document.getElementById('wf-tree');if(!el)return;
  const N='https://app.notion.com/p/',LS={1:'3ee5c17b0d0d81acba54d70ac51c601c',2:'3c65c17b0d0d81baada7e1c05ce69d01',3:'3c65c17b0d0d81898a0cd4c05c744969',4:'3ee5c17b0d0d818689b2c0dbce434ece',5:'3ee5c17b0d0d8101a262d3620e75747c',6:'3ee5c17b0d0d8116be5fd39e10bd94c5',7:'3ee5c17b0d0d81d4995ec47e428de9b3',8:'3c65c17b0d0d818c9bcff7177325fe56'};
  const Q={
    q1:['Do you know the environment\'s model (transition probabilities and rewards, or the rules of the game)?',[['Yes','q2'],['No','q3']]],
    q2:['Is the state space small enough to sweep every state?',[['Yes','L_dp'],['No, it is huge (a board game)','L_az']]],
    q3:['Can the agent interact with the environment or a simulator?',[['Yes','q4'],['No, only a fixed dataset','L_off']]],
    q4:['Is this a language model being post-trained?',[['Yes','q5'],['No','q4b']]],
    q5:['Can its answers be checked by a program (tests, an answer checker)?',[['Yes','L_rlvr'],['No, quality needs a judge','q5b']]],
    q5b:['Is a per-token critic, a value model as large as the policy, affordable?',[['Yes','L_ppo_rlhf'],['No','L_grpo_rm']]],
    q4b:['Would planning pay (costly real experience, long horizons), and can you afford heavy compute per decision?',[['Yes','L_mb'],['No','q4c']]],
    q4c:['Can two different states look the same to the agent (partial observation)?',[['Yes','L_sto'],['No','q6']]],
    q6:['Is the problem small and discrete enough for a table?',[['Yes','q7'],['No','q8']]],
    q7:['Does the exploring agent\'s own performance while it learns matter (real hardware, costly mistakes)?',[['Yes','L_sarsa'],['No, mistakes are cheap','L_q']]],
    q8:['Are the actions continuous (torques, steering)?',[['Yes','q9'],['No, discrete','q10']]],
    q9:['Are samples expensive (a real robot)?',[['Yes','L_sac'],['No, a fast simulator','L_ppo']]],
    q10:['Is each environment step precious?',[['Yes','L_dqn'],['No, stability matters more','L_ppo']]]};
  const L={
    L_dp:['Dynamic programming','Policy or value iteration: exact answers; a sweep over every state per iteration.',2,'wf-f-plan'],
    L_az:['Search with learned networks (AlphaZero)','Monte Carlo tree search over the known rules, with policy and value networks to focus it; large compute per move.',6,'wf-f-mb'],
    L_off:['Behaviour cloning or offline RL','Clone the data if it is expert; otherwise offline RL (CQL, IQL) that stays close to the data to avoid distribution shift.',7,'wf-f-off'],
    L_rlvr:['RLVR with GRPO (or PPO)','A verifier as the reward removes the learned reward model the policy would otherwise exploit; GRPO avoids the per-token critic. Watch for all-same groups and length bias.',8,'wf-f-llm'],
    L_ppo_rlhf:['RLHF with PPO','A reward model plus PPO with a per-token KL penalty to a frozen reference; four models in memory.',8,'wf-f-llm'],
    L_grpo_rm:['GRPO with a reward model, or DPO','A group of sampled responses per prompt as the baseline instead of a critic; or DPO offline on preference pairs. Watch for reward hacking.',8,'wf-f-llm'],
    L_mb:['Learn a model and plan (Dyna-Q; MuZero, Dreamer at scale)','Plan with the learned model, or in a learned latent space; large compute per decision, and model errors compound over long plans.',6,'wf-f-mb'],
    L_sto:['A stochastic policy: policy gradients','A greedy value method picks one move per look-alike state and can get stuck; a learned coin toss gets through (the fog: 6 against −1).',5,'wf-f-pg'],
    L_sarsa:['SARSA','On-policy: it optimises the exploratory policy it actually runs, so it learns the safer behaviour (cliff walking).',3,'wf-f-samp'],
    L_q:['Q-learning','Off-policy: learns the greedy optimum while exploring; can replay old experience.',3,'wf-f-samp'],
    L_sac:['SAC or TD3','Off-policy actor-critics with replay: far fewer environment steps than PPO (lesson 5, Advanced).',5,'wf-f-pg'],
    L_ppo:['PPO','Robust in any action space; costs data, because each batch is used for a few epochs and then discarded.',5,'wf-f-pg'],
    L_dqn:['The DQN family (Rainbow)','Off-policy replay reuses old data; needs a max over discrete actions.',4,'wf-f-dqn']};
  let path=[{id:'q1'}];
  function draw(){const cur=path[path.length-1].id;let h='<div class="path">'+(path.length>1?'Your answers: '+path.slice(1).map(p=>p.a).join(' → '):'Start here.')+'</div>';
    if(cur in Q){h+='<div class="q">'+Q[cur][0]+'</div><div class="wf-btns">'+Q[cur][1].map((o,k)=>'<button data-k="'+k+'">'+o[0]+'</button>').join('')+'</div>'}
    else{const lf=L[cur];h+='<div class="leaf"><b>'+lf[0]+'</b><p style="margin:4px 0">'+lf[1]+'</p><a href="'+N+LS[lf[2]]+'" target="_blank" rel="noopener noreferrer">Taught in lesson '+lf[2]+'</a> · <a href="#'+lf[3]+'">its family on this page</a></div>'}
    if(path.length>1)h+='<div class="wf-btns"><button data-back="1">Back</button><button data-reset="1">Start again</button></div>';
    el.innerHTML='<div class="rd-ph">Which family fits your problem?</div>'+h}
  el.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.reset){path=[{id:'q1'}]}else if(b.dataset.back){path.pop()}else{const cur=path[path.length-1].id,o=Q[cur][1][+b.dataset.k];path.push({id:o[1],a:o[0]})}draw()});
  draw();
})();

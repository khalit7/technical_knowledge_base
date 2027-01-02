# Visual ideas for lesson 6 (attribution)

Built:
- The two runs (tokens, clean against corrupted), as lesson 5.
- The path of one patch (sections 1 and 3): the real change of M along alpha against the gradient's straight line; node and seed switches, including block 6's feed-forward with LayerNorm held and the wired head 1.1.
- Estimate against real patch for every part (section 2): scatter, the pair or the mean over pairs, seed, direction.
- Wired model table (section 2) and the QK-fix table (section 4); held-fixed error table (section 3).
- Integrated gradients stepper on wired head 1.1 (section 5): the curve with the read points, the sum so far against the real patch.
- Completeness gap against steps, log-log, per seed and baseline (section 6).
- Token attributions under three baselines (section 7).

Not built (ideas):
- A map view (block by position heatmap) of estimate minus real, per seed, to show the block-1 name column.
- The GradDrop per-block estimates for one part, to show what cancellation would look like (none was found on magpie).

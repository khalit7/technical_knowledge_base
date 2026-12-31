# Visuals of lesson 19

Built (Reading, all 2D, data from src/runs via window.FTD):
- ft-shards: the 80 shards in 10 bucket columns, with two real pages of the two ends (opening). Structure: static.
- ft-deal: shards dealt round robin to 4 ranks x 2 workers, and one global batch of 32 split into rank slices (section 1). Static.
- ft-loss: training loss of the sorted and the global run, bucket band and boundaries (section 2). Chart.
- ft-perm-fig, ft-buf-strips: the first 400 documents of each order, coloured by bucket (sections 3, 4). The same form twice so the orders compare.
- ft-buf-fig: the shuffle buffer as a stepper on a toy of 3 shards of 4, B = 4 (section 4): the one process figure, with its step list. Illustrative.
- ft-bucket-fig: bits per byte per bucket for the three runs (results section).
- ft-stream-fig: three ways from object storage to the GPU (section 5). Schematic.
- ft-rs-fig: positions of a resumed run against an uninterrupted one, three loaders (section 6).
- ft-el-fig: a global batch of 18 split among GPU counts, 7 marked (section 7).
Kept from the older page (Advanced, alive): Fig. 7 stg-shard and Fig. 8 stg-buf (3D stages), the shuffle visualiser, the prefetch before/after, the resume panel.
Rejected: a 3D stage for sharding (a flat grid shows the dealing as well; the older page's 3D one stays in Advanced); an animated loss curve (the change is not the point; a static chart with the bucket band reads faster); a slider for buffer size in the Reading tab (the older page's live buffer widget in Advanced already does it).

# Link changes other pages need (for the lead; this page edits no other page)

1. Root (Topic: data-curation-and-datasets): its Reading tab still carries the sections and labs this page now holds (rd-s1 worth table, rd-s2 Fig. 2, rd-s9, rd-s11 with Fig. 5 and rd-mis, rd-iq, the Tool map tab). When the root is rebuilt as lesson 0, link those to this page: Tool map `#t-map`, Fig. 2 now Fig. 5 here (`#rd-lin-card`), Fig. 5 now Fig. 4 here (`#rd-calc-card`), the worth table `#rc-a2`, the mistakes `#rd-mis`.
2. Pretraining corpora (being rebuilt as lesson 1, "What is in a crawl"): its sections 3 (lineage, `#pc-s3`, `#stg-lin`, `#pl-card`), 8 (`#pc-s8`), 9 (`#pc-s9`), 10 (`#pc-s10`) and the Corpus comparer and What to train on tabs now live here with the same ids.
3. Done 2027-01-01: lesson 18 published as "From documents to tokens on disk: formats, shards, packing"; every link here uses that title (RETITLE in src/old/port.py; snips retitled in place).
4. Done 2027-01-01: lessons 17 and 19 ids set in src/data/lessons.json.
5. pages.json needs this page's entry (parent: the data curation root; prereqs: the lessons it links, at least 2 and 19); `check_stale.py --in` cannot run on it until then.
